# Inspect and edit workbooks

Use this reference for cell-oriented reading, ordinary edits, and new workbook output. If the file includes formulas, also read [formulas and verification](formulas.md) before modifying it.

## Inspect a bounded region

`openpyxl.load_workbook(path, read_only=True)` avoids loading a large workbook into memory at once; close it when finished. In a task-specific script under `tmp/`, list sheet names, then print a few rows with each cell's coordinate and value. For example:

```python
import sys
from openpyxl import load_workbook

book = load_workbook(sys.argv[1], read_only=True, data_only=False)
for sheet in book:
    print(f"[{sheet.title}]")
    for row in sheet.iter_rows(min_row=1, max_row=6, max_col=8):
        print("  ".join(f"{cell.coordinate}: {cell.value!r}" for cell in row if cell.value is not None))
book.close()
```

Run `uv run --no-project --with openpyxl tmp/xlsx-inspect.py input.xlsx > tmp/xlsx-preview.txt`, then open the preview with the file-read tool while keeping these limits in mind:

- **Treat previews as samples:** Printing rows 1–6 and columns A–H does not mean data ends there. Inspect additional ranges named by the user, because reported used-range dimensions can be inflated by formatting or inaccurate in read-only mode.
- **Know `read_only=True` limits:** Read-only mode omits some workbook features (notably charts and images), so open the workbook normally for a structural audit when memory permits.
- **Inspect structural elements before editing:** Check hidden sheets, merged cells, tables, named ranges, charts, and input conventions when they matter. Always write only to the upper-left anchor cell of a merged range.

## Create a small editable workbook

Use `openpyxl` for workbooks that need cell formulas, layout, styles, or multiple sheets. Write an ad-hoc script using the file-write tool; for example:

```python
import sys
from openpyxl import Workbook

book = Workbook()
sheet = book.active
sheet.title = "Orders"
sheet.append(["Item", "Quantity", "Unit price", "Amount"])
sheet.append(["Notebook", 3, 12.50, "=B2*C2"])
sheet["C2"].number_format = "#,##0.00"
sheet["D2"].number_format = "#,##0.00"
sheet.freeze_panes = "A2"
book.save(sys.argv[1])
```

Run `uv run --no-project --with openpyxl tmp/xlsx-task.py orders.xlsx` outside a project with established Python tooling. The sample row is illustrative: use only the user's real figures in a deliverable. Explain units and any assumptions in the workbook, and follow the recipient's house style rather than adding arbitrary colors or fonts. For a large data-only export, consider streaming modes or a CSV/TSV file if the user agrees; they do not preserve an Excel model.

## Respect file types and data boundaries

Handle each spreadsheet format according to what the library can safely preserve:

- **Editing `.xlsx` with `openpyxl`:** Load normally with `data_only=False`, target explicit sheet names and cells, save to a *new* filename, and compare representative formulas and structure against the original. Never save a `read_only=True` or `data_only=True` view as an edited model.
- **Unsupported `.xlsx` features:** An `openpyxl` round trip can silently drop unsupported elements such as certain shapes, pivots, external connections, or embedded objects. Never claim a successful save preserved them; agree on a compatible editor or conversion route first.
- **Macro, template, and legacy formats:** For `.xlsm`, `keep_vba=True` can preserve VBA parts but cannot edit or run macros, so verify in Excel or LibreOffice before delivery. Match extensions and template flags for `.xltx` / `.xltm` instead of renaming extensions, and use a separate authorized conversion path for legacy `.xls`.
- **CSV/TSV exports:** Use the standard-library `csv` module with explicit encoding, delimiter, and newline handling, keeping identifiers with leading zeroes as text (CSV has no tabs, styles, or formulas). Because spreadsheet apps can evaluate untrusted cells starting with `=`, `+`, `-`, or `@` as formulas on import, decide how the recipient will open the file before escaping them, since escaping alters the stored text.

Public documentation: [openpyxl tutorial](https://openpyxl.readthedocs.io/en/stable/tutorial.html), [optimized modes](https://openpyxl.readthedocs.io/en/stable/optimized.html), and [Python's CSV module](https://docs.python.org/3/library/csv.html).
