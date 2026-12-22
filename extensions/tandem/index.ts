/**
 * Tandem pairing guardrails for Pi.
 *
 * Enforces the phases defined in `skills/tandem`: explore, header, code, off.
 * State travels in a session entry so branch switching and resume stay accurate.
 * Only `import type` comes from Pi here so `node --test` can load this file without
 * resolving host packages.
 */
import { homedir } from "node:os";
import { isAbsolute, relative, resolve } from "node:path";
import type { ExtensionAPI, ExtensionContext, SessionEntry } from "@earendil-works/pi-coding-agent";

export type TandemMode = "off" | "explore" | "header" | "code";
export interface TandemState {
	mode: TandemMode;
	maxLines: number;
	headerGlobs: string[];
}

const STATE = "tandem-state";
const DIFF_WIDGET = "tandem-diff";
const STATUS_KEY = "tandem";
export const DEFAULT_MAX_LINES = 250;
export const DEFAULT_HEADER_GLOBS = ["*.h", "*.hpp", "*.hh", "*.hxx"];
const READ_ONLY_TOOLS = new Set(["read", "grep", "find", "ls"]);

const DESTRUCTIVE_BASH =
	/\brm\s+[^|;&]*(?:-[a-zA-Z]*[rf]|--(?:recursive|force))\b|\bgit\s+(?:reset\s+--hard|clean\s+-[a-zA-Z]*f|checkout\s+--)(?=\s|$|[;&|])|\bdd\s|\bmkfs\b/i;
const WRITE_BASH = [
	/\btee\b/, /\bsed\s+[^|;&]*-i/, /\bperl\s+-[a-zA-Z]*i/, /\b(?:rm|rmdir|unlink|ln|chmod|touch|mkdir|mv|cp|truncate)\s+/,
	/\bgit\s+(?:apply|restore)\b/, /(?:^|[\s;&|])(?:\d+|&)?>>?\s*(?!&|\/dev\/null(?:[\s;&|]|$))\S/,
];

function countLines(text: unknown): number {
	if (typeof text !== "string" || text.length === 0) return 0;
	return text.replace(/\r?\n$/, "").split(/\r?\n/).length;
}

function globToRegExp(glob: string): RegExp {
	const normalized = glob.replace(/\\/g, "/").replace(/^(?:\.\/|\/)+/, "");
	// A bare pattern without `/` (e.g. `*.h`) matches basenames at any depth.
	let out = normalized.includes("/") ? "^" : "^(?:.*/)?";
	for (let i = 0; i < normalized.length; i++) {
		const ch = normalized[i];
		if (ch === "*") {
			if (normalized[i + 1] === "*") {
				out += normalized[i + 2] === "/" ? "(?:.*/)?" : ".*";
				i += normalized[i + 2] === "/" ? 2 : 1;
			} else out += "[^/]*";
		} else if (ch === "?") out += "[^/]";
		else out += ch.replace(/[.+^${}()|[\]\\]/g, "\\$&");
	}
	return new RegExp(`${out}$`);
}

function workspaceRelative(cwd: string, rawPath: unknown): string | undefined {
	if (typeof rawPath !== "string" || !rawPath.trim()) return undefined;
	let p = rawPath.trim().replace(/^@/, "");
	if (p === "~" || p.startsWith("~/")) p = homedir() + p.slice(1);
	const abs = resolve(cwd, p);
	const rel = relative(resolve(cwd), abs).replace(/\\/g, "/");
	if (!rel || rel === ".." || rel.startsWith("../") || isAbsolute(rel)) return undefined;
	return rel;
}

export function restoreState(entries: readonly SessionEntry[]): TandemState | undefined {
	let state: TandemState | undefined;
	for (const entry of entries) {
		if (entry.type !== "custom" || entry.customType !== STATE) continue;
		const data = entry.data as Partial<TandemState> | undefined;
		if (data && (data.mode === "off" || data.mode === "explore" || data.mode === "header" || data.mode === "code")) {
			state = {
				mode: data.mode,
				maxLines: typeof data.maxLines === "number" && data.maxLines > 0 ? data.maxLines : DEFAULT_MAX_LINES,
				headerGlobs: Array.isArray(data.headerGlobs) && data.headerGlobs.length > 0 ? data.headerGlobs : DEFAULT_HEADER_GLOBS,
			};
		}
	}
	return state;
}

/** Parse `/tandem` arguments into the next state. */
export function parseCommand(args: string, current: TandemState): { state?: TandemState; error?: string } {
	const parts = args.trim().split(/\s+/).filter(Boolean);
	if (parts.length === 0 || parts[0] === "status") return { state: current };
	const verb = parts[0].toLowerCase();
	if (verb === "off") return { state: { ...current, mode: "off" } };
	if (verb === "explore") return { state: { ...current, mode: "explore" } };
	if (verb === "header") {
		const globs = parts.slice(1).flatMap((p) => p.split(",")).filter(Boolean);
		return { state: { ...current, mode: "header", headerGlobs: globs.length > 0 ? globs : DEFAULT_HEADER_GLOBS } };
	}
	if (verb === "code") {
		if (parts.length === 1) return { state: { ...current, mode: "code" } };
		const n = Number(parts[1]);
		if (parts.length !== 2 || !Number.isInteger(n) || n <= 0) return { error: "Usage: /tandem code [maxLines] (positive integer)" };
		return { state: { ...current, mode: "code", maxLines: n } };
	}
	return { error: "Usage: /tandem [explore | header [globs...] | code [maxLines] | off | status]" };
}

function modeSummary(state: TandemState): string {
	if (state.mode === "code") return `code (max ${state.maxLines} lines/slice)`;
	if (state.mode === "header") return `header (${state.headerGlobs.join(", ")})`;
	return state.mode;
}

function buildSection(state: TandemState): string {
	const rules = [
		"Pairing mode active. The user keeps mental ownership of contracts and diffs.",
		"Deliver one small unit per turn and end with 1–2 specific open decisions or checks.",
		"Markers in uncommitted changes use native comment prefixes (`// @???`, `# @???`, `% @???`): `@???` means answer only, never edit; `@!!!` means propose and verify first, edit and remove marker only after user confirmation.",
		"No silent compatibility/forwarding layers or retained legacy fields. State conflicts and ask first.",
		"Announce Navigator (user writes, you question/verify) or Driver (you write confirmed slice) when starting or switching roles.",
	];
	if (state.mode === "explore") rules.push("LOCK explore: read-only. Never write or edit. Tour key files, line ranges, call chains, and data ownership first; wait for user confirmation before switching to header or code.");
	if (state.mode === "header") rules.push(`LOCK header: only ${state.headerGlobs.join(", ")} inside the workspace may be edited. Freeze contracts/interfaces before implementation.`);
	if (state.mode === "code") rules.push(`LOCK code: micro-slices allowed; max ${state.maxLines} lines per run. Keep diffs minimal; stop at boundaries.`);
	return rules.join("\n");
}

export default function tandem(pi: ExtensionAPI): void {
	let state: TandemState = { mode: "off", maxLines: DEFAULT_MAX_LINES, headerGlobs: DEFAULT_HEADER_GLOBS };
	let sliceUsed = 0;
	// Serialize gate decisions so concurrent codemode nested calls never interleave
	// slice counters or stack confirm dialogs.
	let gateChain: Promise<unknown> = Promise.resolve();
	let diffSeq = 0;
	let diffTimer: ReturnType<typeof setTimeout> | undefined;

	function updateStatus(ctx: ExtensionContext): void {
		if (!ctx.hasUI) return;
		ctx.ui.setStatus(STATUS_KEY, state.mode === "off" ? undefined : state.mode === "code" ? `tandem:code(${state.maxLines})` : `tandem:${state.mode}`);
	}

	function applyState(next: TandemState, ctx: ExtensionContext): void {
		const prevMode = state.mode;
		state = next;
		if (next.mode !== prevMode) sliceUsed = 0;
		try { pi.appendEntry(STATE, { ...state }); } catch { /* ephemeral session */ }
		updateStatus(ctx);
		if (state.mode === "off" && ctx.hasUI) ctx.ui.setWidget(DIFF_WIDGET, undefined);
	}

	const enqueueGate = <T>(fn: () => Promise<T>): Promise<T> => {
		const run = gateChain.then(fn, fn);
		gateChain = run.catch(() => undefined);
		return run;
	};

	function isSubagentReadOnly(input: Record<string, unknown>): boolean {
		const checkTools = (csv: unknown): boolean =>
			typeof csv === "string" && csv.trim().length > 0 &&
			csv.split(",").map((t) => t.trim()).every((t) => t.length > 0 && !t.startsWith("+") && !t.startsWith("-") && READ_ONLY_TOOLS.has(t));
		if (typeof input.prompt === "string" && !checkTools(input.tools)) return false;
		if (Array.isArray(input.tasks)) {
			if (input.tasks.length === 0) return false;
			// subagent's resolveTask does not inherit top-level defaults.tools for tasks[].
			for (const item of input.tasks as Record<string, unknown>[]) {
				if (!checkTools(item?.tools)) return false;
			}
		}
		return typeof input.prompt === "string" || Array.isArray(input.tasks);
	}

	async function gateToolCall(event: { toolName: string; input: Record<string, unknown> }, ctx: ExtensionContext) {
		if (state.mode === "off") return undefined;
		const { toolName, input } = event;

		if (toolName === "subagent" && (state.mode === "explore" || state.mode === "header")) {
			if (isSubagentReadOnly(input)) return undefined;
			return { block: true, reason: `Tandem ${state.mode} lock: subagent children run in separate processes outside this gate. Pass explicit read-only tools ("read,grep,find,ls") on every task or run the swarm read-only reviewer.` };
		}

		if (toolName === "write" || toolName === "edit") {
			const rel = workspaceRelative(ctx.cwd, input.path);
			if (state.mode === "explore") {
				return { block: true, reason: "Tandem explore lock: edits are disabled. Report the guided tour (files, line ranges, call chains, data ownership) and wait for user confirmation or /tandem code." };
			}
			if (state.mode === "header") {
				if (!rel || !state.headerGlobs.some((g) => globToRegExp(g).test(rel))) {
					return { block: true, reason: `Tandem header lock: only workspace header contracts matching [${state.headerGlobs.join(", ")}] may be modified (got ${String(input.path)}).` };
				}
				return undefined;
			}
			// Fail closed if the call shape is unknown rather than counting 0 lines.
			if (toolName === "write" && typeof input.content !== "string") {
				return { block: true, reason: "Tandem code guard: write call has non-string content." };
			}
			if (toolName === "edit" && (!Array.isArray(input.edits) || input.edits.some((e) => typeof (e as { newText?: unknown })?.newText !== "string"))) {
				return { block: true, reason: "Tandem code guard: edit call is missing valid edits[].newText strings." };
			}
			const added = toolName === "write" ? countLines(input.content)
				: (input.edits as { newText: string }[]).reduce((sum, e) => sum + countLines(e.newText), 0);
			if (sliceUsed + added <= state.maxLines) {
				sliceUsed += added;
				return undefined;
			}
			const ok = ctx.hasUI && await ctx.ui.confirm(
				`Tandem slice limit: ${sliceUsed + added} > ${state.maxLines} lines`,
				`This edit writes ~${added} lines (${sliceUsed} already in this slice).\nAllow this single call, or cancel so the agent splits it?`,
			);
			if (!ok) return { block: true, reason: `Blocked by tandem code slice guard (${sliceUsed + added} lines exceeds maxLines=${state.maxLines}). Split into a smaller logical edit or ask the user to raise the limit with /tandem code <N>.` };
			sliceUsed += added;
			return undefined;
		}

		if (toolName === "bash") {
			const cmd = String(input.command ?? "");
			const writeHit = WRITE_BASH.some((re) => re.test(cmd)) || DESTRUCTIVE_BASH.test(cmd);
			const mustCheck = state.mode === "code" ? DESTRUCTIVE_BASH.test(cmd) : writeHit;
			if (!mustCheck) return undefined;
			const ok = ctx.hasUI && await ctx.ui.confirm(`Tandem ${state.mode}: bash write/destructive check`, `Allow this command?\n\n${cmd.slice(0, 600)}`);
			if (!ok) return { block: true, reason: `Tandem ${state.mode} lock: bash write/destructive command not approved. Use read-only inspection instead.` };
		}
		return undefined;
	}

	pi.on("tool_call", (event, ctx) => enqueueGate(() => gateToolCall(event, ctx as ExtensionContext)));

	async function refreshDiffWidget(ctx: ExtensionContext): Promise<void> {
		if (!ctx.hasUI || state.mode === "off") {
			if (ctx.hasUI) ctx.ui.setWidget(DIFF_WIDGET, undefined);
			return;
		}
		const seq = ++diffSeq;
		const [stat, status] = await Promise.all([
			pi.exec("git", ["diff", "--stat"], { cwd: ctx.cwd, timeout: 5000 }),
			pi.exec("git", ["status", "--porcelain"], { cwd: ctx.cwd, timeout: 5000 }),
		]);
		if (seq !== diffSeq || !ctx.hasUI || state.mode === "off") return;
		const untracked = status.code === 0 ? status.stdout.split("\n").filter((l) => l.startsWith("??")).length : 0;
		const statLines = stat.code === 0 ? stat.stdout.trim().split("\n").filter(Boolean) : [];
		if (statLines.length === 0 && untracked === 0) {
			ctx.ui.setWidget(DIFF_WIDGET, undefined);
			return;
		}
		const summary = statLines.at(-1)?.trim() ?? "only untracked files";
		const files = statLines.slice(0, -1).slice(0, 6).map((l) => `  ${l.trim()}`);
		const more = statLines.length - 1 > 6 ? [`  ... and ${statLines.length - 1 - 6} more files`] : [];
		ctx.ui.setWidget(DIFF_WIDGET, [
			`Tandem diff (${modeSummary(state)}) — review real hunks in Neovim before next step:`,
			...files, ...more, `  ${summary}${untracked ? ` · ${untracked} untracked` : ""}`,
		]);
	}

	const scheduleDiffRefresh = (ctx: ExtensionContext): void => {
		if (diffTimer) clearTimeout(diffTimer);
		diffTimer = setTimeout(() => { diffTimer = undefined; void refreshDiffWidget(ctx); }, 80);
		diffTimer.unref?.();
	};
	pi.on("agent_start", () => { sliceUsed = 0; });
	pi.on("agent_end", (_event, ctx) => scheduleDiffRefresh(ctx));
	pi.on("agent_settled", (_event, ctx) => scheduleDiffRefresh(ctx));

	pi.on("before_agent_start", (event) => {
		if (state.mode === "off") delete event.systemPromptOptions.sections.tandem;
		else event.systemPromptOptions.sections.tandem = buildSection(state);
	});

	pi.on("input", (event, ctx) => {
		if (event.source === "extension") return { action: "continue" as const };
		const m = /^tandem\s*:\s*([\s\S]*)$/i.exec(event.text.trim());
		if (!m) return { action: "continue" as const };
		const body = m[1].trim();
		const bare = /^(off|status|explore|header)$/i.exec(body);
		const codeBare = /^code(?:\s+(\d+))?$/i.exec(body);
		if (body === "") {
			applyState({ ...state, mode: "explore" }, ctx);
			if (ctx.hasUI) ctx.ui.notify("Tandem explore lock active.");
			return { action: "handled" as const };
		}
		if (bare?.[1].toLowerCase() === "status") {
			if (ctx.hasUI) ctx.ui.notify(`Tandem: ${modeSummary(state)}`);
			return { action: "handled" as const };
		}
		if (/^code\s+(?:-|0+(?:\.0+)?$)/i.test(body)) {
			if (ctx.hasUI) ctx.ui.notify("Tandem code maxLines must be a positive integer.", "warning");
			return { action: "handled" as const };
		}
		if (bare || codeBare) {
			const args = bare ? bare[1].toLowerCase() : `code ${codeBare[1] ?? state.maxLines}`;
			const { state: next, error } = parseCommand(args, state);
			if (error || !next) {
				if (ctx.hasUI) ctx.ui.notify(error ?? "Invalid tandem command", "warning");
				return { action: "handled" as const };
			}
			applyState(next, ctx);
			if (ctx.hasUI) ctx.ui.notify(`Tandem: ${modeSummary(state)}`);
			return { action: "handled" as const };
		}
		const withTask = /^(off|explore|header|code)\s+([\s\S]+)$/i.exec(body);
		const mode: TandemMode = withTask ? (withTask[1].toLowerCase() as TandemMode) : "explore";
		const task = (withTask ? withTask[2] : body).trim();
		applyState({ ...state, mode }, ctx);
		if (ctx.hasUI) ctx.ui.notify(`Tandem ${modeSummary(state)} active for this task.`);
		return { action: "transform" as const, text: task };
	});

	pi.registerCommand("tandem", {
		description: "Tandem guardrails: explore, header [globs...], code [maxLines], off, status",
		getArgumentCompletions: (prefix) => {
			const values = ["explore", "header", "code", "code 250", "off", "status"];
			const matches = values.filter((v) => v.startsWith(prefix.trim().toLowerCase()));
			return matches.length > 0 ? matches.map((v) => ({ value: v, label: v })) : null;
		},
		handler: async (args, ctx) => {
			if (!args.trim() || args.trim() === "status") {
				if (ctx.hasUI) ctx.ui.notify(`Tandem: ${modeSummary(state)} (slice ${sliceUsed}/${state.maxLines}). Modes: explore, header, code, off.`);
				return;
			}
			const { state: next, error } = parseCommand(args, state);
			if (error || !next) {
				if (ctx.hasUI) ctx.ui.notify(error ?? "Invalid /tandem arguments", "warning");
				return;
			}
			applyState(next, ctx);
			if (state.mode !== "off") scheduleDiffRefresh(ctx);
			if (ctx.hasUI) ctx.ui.notify(`Tandem: ${modeSummary(state)}`);
		},
	});

	const restore = (ctx: ExtensionContext): void => {
		state = restoreState(ctx.sessionManager.getBranch()) ?? { mode: "off", maxLines: DEFAULT_MAX_LINES, headerGlobs: DEFAULT_HEADER_GLOBS };
		sliceUsed = 0;
		diffSeq++;
		updateStatus(ctx);
		if (state.mode === "off") {
			if (diffTimer) clearTimeout(diffTimer);
			if (ctx.hasUI) ctx.ui.setWidget(DIFF_WIDGET, undefined);
		}
	};
	pi.on("session_start", (_event, ctx) => restore(ctx));
	pi.on("session_tree", (_event, ctx) => restore(ctx));

	pi.on("session_shutdown", (_event, ctx) => {
		diffSeq++;
		if (diffTimer) clearTimeout(diffTimer);
		if (ctx.hasUI) {
			ctx.ui.setWidget(DIFF_WIDGET, undefined);
			ctx.ui.setStatus(STATUS_KEY, undefined);
		}
	});
}
