#!/usr/bin/env bash
# ==============================================================================
# build_docx.sh — Compile ANE/PNE Markdown (outline.md / draft.md) into:
#   1. Editable DOCX with native Word OMML equations, three-line tables,
#      Elsevier citations, cross-references, and optional --line-numbers.
#   2. Optional Elsevier `elsarticle` LaTeX (.tex) via --elsarticle.
#
# Usage:
#   ./build_docx.sh paper/draft.md paper/build/draft_v1.docx
#   ./build_docx.sh paper/draft.md paper/build/draft_submit.docx --line-numbers
#   ./build_docx.sh paper/draft.md paper/build/manuscript.tex --elsarticle
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
ASSETS_DIR="${SKILL_DIR}/assets"

LINE_NUMBERS="false"
ELSARTICLE="false"
LITERAL_REFS="false"
BIB_FILE="paper/context/04_refs.bib"
CSL_FILE="${ASSETS_DIR}/elsevier-with-titles.csl"
TEMPLATE_DOCX="${ASSETS_DIR}/ane_style_template.docx"
CUSTOM_CSL="false"
CUSTOM_TEMPLATE="false"

usage() {
  cat <<'EOF'
Usage:
  build_docx.sh <input.md> <output.docx|output.tex> [options]

Options:
  --line-numbers       Enable continuous line numbers in compiled DOCX (default: OFF).
  --elsarticle         Export Elsevier elsarticle LaTeX (.tex) instead of DOCX.
  --bib <path>         Path to BibTeX file (default: paper/context/04_refs.bib).
  --csl <path>         Path to CSL file (default: <skill_dir>/assets/elsevier-with-titles.csl).
  --template <path>    Path to reference DOCX template.
  --literal-refs       Keep [@key], @fig:, @tbl:, @eq:, @sec: as literal text and skip
                       citeproc. Required for outline builds, whose targets do not exist.
  -h, --help           Show this help message.
EOF
}

if [[ $# -lt 2 ]]; then
  usage
  exit 1
fi

INPUT_MD=""
OUTPUT_FILE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --line-numbers)
      LINE_NUMBERS="true"
      shift
      ;;
    --elsarticle)
      ELSARTICLE="true"
      shift
      ;;
    --bib)
      BIB_FILE="$2"
      shift 2
      ;;
    --csl)
      CSL_FILE="$2"
      CUSTOM_CSL="true"
      shift 2
      ;;
    --template)
      TEMPLATE_DOCX="$2"
      CUSTOM_TEMPLATE="true"
      shift 2
      ;;
    --literal-refs)
      LITERAL_REFS="true"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      echo "[ERROR] Unknown option: $1" >&2
      usage
      exit 1
      ;;
    *)
      if [[ -z "${INPUT_MD}" ]]; then
        INPUT_MD="$1"
      elif [[ -z "${OUTPUT_FILE}" ]]; then
        OUTPUT_FILE="$1"
      else
        echo "[ERROR] Unexpected argument: $1" >&2
        exit 1
      fi
      shift
      ;;
  esac
done

if [[ ! -f "${INPUT_MD}" ]]; then
  echo "[ERROR] Input Markdown file not found: ${INPUT_MD}" >&2
  exit 1
fi

if ! command -v pandoc >/dev/null 2>&1; then
  echo "[ERROR] pandoc is not installed. Run: brew install pandoc pandoc-crossref" >&2
  exit 1
fi

mkdir -p "$(dirname "${OUTPUT_FILE}")"

# Auto-detect elsarticle export if output file ends with .tex
if [[ "${OUTPUT_FILE}" == *.tex ]]; then
  ELSARTICLE="true"
fi

# Build common Pandoc arguments. `raw_attribute` lets a script pass pre-coloured
# runs, which is how an outline keeps its red and blue marks without a character
# style. `-citations` keeps [@key] literal, so an outline never resolves a key
# against a bibliography it does not yet cite.
FROM_EXTS="markdown+tex_math_dollars+yaml_metadata_block+pipe_tables+table_captions+grid_tables+fenced_divs+raw_attribute"
if [[ "${LITERAL_REFS}" == "true" ]]; then
  FROM_EXTS+="-citations"
fi

PANDOC_ARGS=(
  "${INPUT_MD}"
  "--from=${FROM_EXTS}"
  "--resource-path=.:paper:results:paper/figures:$(dirname "${INPUT_MD}")"
)

if command -v pandoc-crossref >/dev/null 2>&1; then
  PANDOC_ARGS+=(
    "--filter=pandoc-crossref"
    "-M" "figPrefix=Fig."
    "-M" "tblPrefix=Table"
    "-M" "eqnPrefix=Eq."
    "-M" "secPrefix=Section"
    "-M" "autoEqnLabels=true"
    "-M" "linkReferences=true"
  )
else
  echo "[WARN] pandoc-crossref not found; @fig:/@tbl:/@eq: cross-references will not auto-number. Install via: brew install pandoc-crossref" >&2
fi

# ==============================================================================
# Mode C: Elsevier elsarticle LaTeX Export
# ==============================================================================
if [[ "${ELSARTICLE}" == "true" ]]; then
  TMP_HEADER="$(mktemp /tmp/elsarticle_header.XXXXXX.tex)"
  trap 'rm -f "${TMP_HEADER}"' EXIT

  cat > "${TMP_HEADER}" <<'EOF'
\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{lineno}
\bibliographystyle{elsarticle-num}
EOF

  TEX_ARGS=(
    "${PANDOC_ARGS[@]}"
    "--standalone"
    "--to=latex"
    "--natbib"
    "-V" "documentclass=elsarticle"
    "-V" "classoption=preprint,12pt"
    "--include-in-header=${TMP_HEADER}"
    "-o" "${OUTPUT_FILE}"
  )

  if [[ -f "${BIB_FILE}" ]]; then
    TEX_ARGS+=("--bibliography=${BIB_FILE}")
  else
    printf '[WARN] BibTeX file not found at %s; exporting without \\bibliography.\n' "${BIB_FILE}" >&2
  fi

  pandoc "${TEX_ARGS[@]}"
  echo "[OK] Exported Elsevier elsarticle LaTeX -> ${OUTPUT_FILE}"
  echo "[INFO] Tip: Copy ${BIB_FILE} and figures alongside ${OUTPUT_FILE} before running pdflatex + bibtex."
  exit 0
fi

# ==============================================================================
# Mode A: ANE/PNE Editable DOCX Build
# ==============================================================================
# Resolve a writable asset cache directory when default skill assets are missing
# (falls back into the workspace output directory under read-only/sandboxed hosts).
FALLBACK_ASSETS_DIR="$(dirname "${OUTPUT_FILE}")/.paper-assets"

ensure_writable_asset_path() {
  local target_path="$1"
  local fallback_name="$2"
  local target_dir
  target_dir="$(dirname "${target_path}")"
  if mkdir -p "${target_dir}" 2>/dev/null && [[ -w "${target_dir}" ]]; then
    printf '%s\n' "${target_path}"
  else
    mkdir -p "${FALLBACK_ASSETS_DIR}"
    printf '%s/%s\n' "${FALLBACK_ASSETS_DIR}" "${fallback_name}"
  fi
}

if [[ ! -f "${TEMPLATE_DOCX}" ]]; then
  if [[ "${CUSTOM_TEMPLATE}" == "false" ]]; then
    TEMPLATE_DOCX="$(ensure_writable_asset_path "${TEMPLATE_DOCX}" "ane_style_template.docx")"
  fi
  if [[ ! -f "${TEMPLATE_DOCX}" ]]; then
    echo "[INFO] Reference template not found; generating ${TEMPLATE_DOCX} ..."
    python3 "${SCRIPT_DIR}/make_ane_template.py" --generate "${TEMPLATE_DOCX}"
  fi
fi

if [[ ! -f "${CSL_FILE}" ]]; then
  if [[ "${CUSTOM_CSL}" == "false" ]]; then
    CSL_FILE="$(ensure_writable_asset_path "${CSL_FILE}" "elsevier-with-titles.csl")"
  fi
  if [[ ! -f "${CSL_FILE}" ]]; then
    echo "[INFO] Attempting one-time download of official elsevier-with-titles.csl ..."
    if command -v curl >/dev/null 2>&1; then
      curl -fsSL --max-time 10 \
        "https://raw.githubusercontent.com/citation-style-language/styles/master/elsevier-with-titles.csl" \
        -o "${CSL_FILE}" 2>/dev/null || rm -f "${CSL_FILE}"
    fi
  fi
fi

DOCX_ARGS=(
  "${PANDOC_ARGS[@]}"
  "--to=docx"
  "--reference-doc=${TEMPLATE_DOCX}"
  "-o" "${OUTPUT_FILE}"
)

if [[ "${LITERAL_REFS}" == "true" ]]; then
  echo "[INFO] Literal references: citations stay as written and citeproc is skipped." >&2
elif [[ -f "${BIB_FILE}" ]]; then
  DOCX_ARGS+=("--citeproc" "--bibliography=${BIB_FILE}")
  if [[ -f "${CSL_FILE}" ]]; then
    DOCX_ARGS+=("--csl=${CSL_FILE}")
  else
    echo "[WARN] Elsevier CSL unavailable offline; using Pandoc default citation style." >&2
  fi
else
  echo "[WARN] BibTeX file not found at ${BIB_FILE}; compiling DOCX without bibliography processing." >&2
fi

pandoc "${DOCX_ARGS[@]}"

# Post-process: enforce three-line tables and optional continuous line numbers
POST_ARGS=("--postprocess" "${OUTPUT_FILE}" "--three-line-tables")
if [[ "${LINE_NUMBERS}" == "true" ]]; then
  POST_ARGS+=("--line-numbers")
else
  POST_ARGS+=("--no-line-numbers")
fi

python3 "${SCRIPT_DIR}/make_ane_template.py" "${POST_ARGS[@]}"

echo "[OK] Compiled DOCX -> ${OUTPUT_FILE} (line_numbers=${LINE_NUMBERS})"
if [[ "${LINE_NUMBERS}" == "true" ]]; then
  echo "[INFO] Reminder: Check Elsevier Editorial Manager preview PDF to verify no double line numbers appear."
fi