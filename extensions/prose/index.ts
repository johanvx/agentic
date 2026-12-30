/**
 * Lightweight prose discipline for Pi.
 *
 * Injects one named system-prompt section so every model follows the same
 * structure, list, parenthetical, hierarchy, and certainty rules. State
 * travels in a session entry so branch switching and resume stay accurate.
 * Only `import type` comes from Pi here so `node --test` can load this file
 * without resolving host packages.
 */
import type { ExtensionAPI, ExtensionContext, SessionEntry } from "@earendil-works/pi-coding-agent";

const STATE = "prose-state";
const STATUS_KEY = "prose";
const FLAG_NAME = "no-prose";

export const PROSE_SECTION = [
	"Prose discipline (context-sensitive defaults for English and Chinese explanations, reviews, and docs — domain-specific guidance overrides these defaults when justified):",
	"- Structure: by default, open sections and paragraphs with scope or claim, unpack details below, and close with the takeaway when helpful; allow brief bridges, enumerations, or deliberate topic shifts when warranted.",
	"- Cohesion: move from familiar context to new information, and pair ambiguous bare `this`/`these` with an accurate noun without forcing awkward shell nouns.",
	"- Lists and parentheticals: prefer bullet lists (`-`) for 3+ parallel items and numbered lists (`1.`, `2.`) for ordered steps over inline semicolon chains, and keep parentheticals brief (at most one `(...)` per sentence, without internal semicolons).",
	"- Hierarchy: keep heading depth (`#` to `###`) and list nesting at 3 levels or fewer (preferring 1–2 list levels) unless a venue template requires otherwise.",
	"- Main clauses and connectors: foreground the core claim or root cause (allowing `that`-complements and chronological `and` where natural), and match connectors to verified relations (`because` for verified cause, `to ...` for intent, `although`/`whereas` for trade-offs).",
	"- Non-obvious rules: when introducing an unfamiliar invariant, workaround, or non-obvious rule, state why it is needed and where it breaks.",
	"- Epistemic restraint: preserve claim strength across headings, summaries, and details, do not infer unperformed work from unreported information, and cut filler or decorative AI chrome without degrading precision.",
	"- Boundaries: active domain skills (`paper`, `scientific-writing`, `prose-review`, `commit-writing`, `pr-writing`, `scientific-poster`, `scientific-presentation`) and justified venue or disciplinary conventions override these defaults; never rewrite code, data, verbatim quotes, or already effective prose unnecessarily.",
].join("\n");

export type ParseResult =
	| { status: true }
	| { off: boolean }
	| { error: string };

/** Restore the latest switch on the active branch; fall back to `defaultOff`. */
export function restoreState(entries: readonly SessionEntry[], defaultOff = false): boolean {
	let off: boolean | undefined;
	for (const entry of entries) {
		if (entry.type !== "custom" || entry.customType !== STATE) continue;
		const data = entry.data as { off?: unknown } | undefined;
		if (typeof data?.off === "boolean") off = data.off;
	}
	return off ?? defaultOff;
}

/** Parse `/prose` arguments into the next switch state. */
export function parseCommand(args: string, currentOff: boolean): ParseResult {
	const parts = args.trim().split(/\s+/).filter(Boolean);
	if (parts.length === 0 || parts[0].toLowerCase() === "status") return { status: true };
	if (parts.length > 1) return { error: "Usage: /prose [on | off | toggle | status]" };
	const verb = parts[0].toLowerCase();
	if (verb === "on") return { off: false };
	if (verb === "off") return { off: true };
	if (verb === "toggle") return { off: !currentOff };
	return { error: "Usage: /prose [on | off | toggle | status]" };
}

export default function prose(pi: ExtensionAPI): void {
	let off = false;

	// A one-off flag for starting a session with prose discipline off. A saved
	// branch entry still wins on resume because the user changed it later.
	pi.registerFlag(FLAG_NAME, {
		description: "Start this session with prose discipline off",
		type: "boolean",
		default: false,
	});

	function updateStatus(ctx: ExtensionContext): void {
		if (!ctx.hasUI) return;
		ctx.ui.setStatus(STATUS_KEY, off ? "prose:off" : undefined);
	}

	function applyOff(nextOff: boolean, ctx: ExtensionContext): void {
		off = nextOff;
		try {
			pi.appendEntry(STATE, { off });
		} catch {
			// Ephemeral sessions cannot persist custom entries.
		}
		updateStatus(ctx);
	}

	function restore(ctx: ExtensionContext): void {
		const defaultOff = pi.getFlag(FLAG_NAME) === true;
		off = restoreState(ctx.sessionManager.getBranch(), defaultOff);
		updateStatus(ctx);
	}

	pi.on("session_start", (_event, ctx) => restore(ctx));
	pi.on("session_tree", (_event, ctx) => restore(ctx));

	pi.on("before_agent_start", (event) => {
		// Mutating one named section keeps the rest of the cached system-prompt
		// prefix intact and makes duplicate registration harmless.
		if (off) delete event.systemPromptOptions.sections.prose;
		else event.systemPromptOptions.sections.prose = PROSE_SECTION;
	});

	pi.registerCommand("prose", {
		description: "Prose discipline: on, off, toggle, status (default: on)",
		getArgumentCompletions: (prefix) => {
			const values = ["on", "off", "toggle", "status"];
			const matches = values.filter((v) => v.startsWith(prefix.trim().toLowerCase()));
			return matches.length > 0 ? matches.map((v) => ({ value: v, label: v })) : null;
		},
		handler: async (args, ctx) => {
			const parsed = parseCommand(args, off);
			if ("error" in parsed) {
				if (ctx.hasUI) ctx.ui.notify(parsed.error, "warning");
				return;
			}
			if ("status" in parsed) {
				if (ctx.hasUI) ctx.ui.notify(`Prose discipline: ${off ? "off" : "on"}`);
				return;
			}
			applyOff(parsed.off, ctx);
			if (ctx.hasUI) ctx.ui.notify(`Prose discipline: ${off ? "off" : "on"}`);
		},
	});

	pi.on("session_shutdown", (_event, ctx) => {
		if (ctx.hasUI) ctx.ui.setStatus(STATUS_KEY, undefined);
	});
}
