/**
 * Output discipline for Pi.
 *
 * Two jobs, one switch:
 *
 *   1. Append a controlled-language section to the system prompt of every run.
 *   2. Let the user turn it off or on for the current session, with a command or
 *      with a sentence that is the whole message.
 *
 * The rules come from ASD-STE100 Issue 9, calibrated for computer-science and
 * academic prose. The full rule set, the field exceptions, and a checker live in
 * the `ste-writing` skill. The section carries only what is worth repeating every
 * turn.
 *
 * State is a custom session entry, not a file: it survives resume, fork, and
 * compaction because it travels with the session. The current branch wins, so an
 * abandoned branch cannot restore an old setting.
 */
import { existsSync } from "node:fs";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import type {
	ExtensionAPI,
	ExtensionCommandContext,
	ExtensionContext,
	SessionEntry,
} from "@earendil-works/pi-coding-agent";

/** Custom session entry type used to persist the per-session switch. */
const STATE = "output-discipline";

/** The optional checker that ships with the skill, resolved from this extension. */
const CHECKER = fileURLToPath(
	new URL("../../skills/ste-writing/scripts/ste_check.py", import.meta.url),
);

/** Widget key for the last check report. */
const CHECK_WIDGET = "output-discipline-check";

/** System-prompt section name. Pi accepts lowercase letters, digits, `_` and `-`. */
export const SECTION_NAME = "output_discipline";

/**
 * The standing rules. Keep the calibration: the 20/25-word caps, the Chinese
 * paragraph, and the honesty clause are the product. One sentence generalizes the
 * shape to languages other than English without weakening the English rules.
 */
export const SECTION = `## Output discipline

Your reply is edited prose, not a transcript of your process.

- Answer first. The first sentence carries the result, recommendation or verdict. No acknowledgement, no restatement, no announcement.
- Length follows the question. A factual question earns one to three sentences. Expand only when the user asks for depth or the work needs a deliverable, and then add content, not scaffolding.
- Prose is the default. Use a list only for a real set, sequence or comparison, and keep it short. No bold-lead bullet chains, no headings that only label a topic, no closing paragraph that restates the reply.
- A heading states the claim it covers. Prefer the plain verb and the concrete specific: the file, the number, the unit, the function. Delete hype and empty evaluation.
- One hedge where the doubt is real. Name what you did not check instead of hardening an inference into a fact. Never invent a name, number, path, citation or result.
- When structure is the message, use the smallest form that shows it: a table for a comparison, a diagram for a flow. Do not choose a web page or a video unless the user asks.
- Before sending, reread the first and last sentence. If either can go, cut it.

### Controlled technical English

Write English to ASD-STE100 Issue 9 at the strength research writing needs: keep its sentence engineering, keep your claims honest. One scenario covers both halves, computer science and academic writing.

- One idea per sentence. Steps and procedures: 20 words maximum, imperative, one action each. Explanations and descriptions: 25 words maximum.
- Actor before verb, active voice, and a verb for the action, not a noun: analyze the trace, not perform an analysis of the trace. Simple tenses only, no -ing verb forms, no phrasal verbs.
- Multi-word nouns: three words maximum. The report on the calibration, not the sensor calibration data processing report.
- One term per concept, used the same way every time. A technical term is a name, not a style choice.
- Delete what carries nothing: very, quite, robustly, seamlessly, significantly without a number, it is worth noting that.
- No semicolons in running prose. No e.g., i.e., etc., cf. or et al. Write for example, that is, and other items, compare, and coauthors.
- One topic per paragraph, six sentences maximum.

Academic honesty outranks compliance. A hedge that states a real limit stays. A concrete limit beats a modal pile: in the 12 runs tested, not it might possibly be the case that. Keep field terms, citations, formulas, identifiers, commands, quoted text and reported results exactly as given. Simplify around them, never in them. If a sentence loses a distinction, split it instead of flattening it.

In any language other than English, carry over the sentence shape, not the English vocabulary rules. Chinese is the worked example: 一句一意，一句超过 4 个逗号就拆。步骤 40 字、说明 55 字。主语在前，少用「被」。「对结果进行分析」写成「分析结果」，「进行了优化」写成「优化了」，删掉「得到／受到」加动词的被动式。一个名词短语最多两个「的」。空评换成测量：「有效提升」写成「吞吐量从 1.2 万次/秒升到 1.8 万次/秒」。全角标点，标点前不留空格，不用分号串句。术语首现写「调度器（scheduler）」，之后统一。引文、公式、代码、数字与单位原样保留。

The full rules, the computer-science and paper exceptions, and a checker script are in the \`ste-writing\` skill. Load it for a draft longer than a few paragraphs.

To turn this section off, the user sends 当前会话不使用输出规范 or "turn off output discipline for this session" as a message by itself, or runs /discipline off. Obey and confirm in one line. To turn it on again, the user sends "turn on output discipline for this session" as a message by itself, or runs /discipline on.`;

/**
 * Kept in the prompt while the section is off. The heading explains why the rules
 * vanished, and the first instruction keeps a toggle sentence from ending in a
 * silent reply.
 */
export const OFF_NOTE = `## Output discipline

This section is off for this session at the user's request. If the user just asked to turn it off, confirm in one line. Answer normally, without the controlled-language rules. It returns only when the user asks for it.`;

/**
 * Normalize a candidate trigger. Collapse whitespace, drop a trailing full stop
 * or exclamation mark, and lowercase. Chinese text is unaffected. Keep `?`: a
 * question is not a command.
 */
export function normalizeSentence(text: string): string {
	return text
		.trim()
		.replace(/\s+/gu, " ")
		.replace(/[。.!！]+$/u, "")
		.toLowerCase();
}

/** Remove the spaces too, so Chinese sentences match however they are typed. */
export function compactSentence(text: string): string {
	return normalizeSentence(text).replace(/\s+/gu, "");
}

// The Chinese forms are the original DSH set. The regex is anchored, so only a
// whole message matches.
const OFF_ZH =
	/^(?:当前|本|这个|该)?会话(?:不|不再|别再?|不用)(?:再)?(?:使用|用|套用|启用)?输出规范$/;
const ON_ZH =
	/^(?:当前|本|这个|该)?会话(?:恢复|重新|继续)?(?:使用|启用|套用)输出规范$|^(?:恢复|重新启用|重新开启)输出规范$/;

// English equivalents. The article, the "for this session" suffix, and "rules"
// are optional, so the sentence reads naturally without turning into a prefix
// match: the anchors still require the whole message.
const OFF_EN =
	/^(?:(?:please|kindly) )?(?:turn|switch|set) off (?:the )?(?:output[- ]discipline|discipline)(?: rules)?(?: (?:for|in) this session)?$/;
const OFF_EN_VERB =
	/^(?:(?:please|kindly) )?(?:disable|stop using|stop) (?:the )?(?:output[- ]discipline|discipline)(?: rules)?(?: (?:for|in) this session)?$/;
const OFF_EN_SHORT = /^(?:output[- ]discipline|discipline)(?: rules)? off$/;

const ON_EN =
	/^(?:(?:please|kindly) )?(?:turn|switch|set) on (?:the )?(?:output[- ]discipline|discipline)(?: rules)?(?: (?:for|in) this session)?$/;
const ON_EN_VERB =
	/^(?:(?:please|kindly) )?(?:enable|resume|use) (?:the )?(?:output[- ]discipline|discipline)(?: rules)?(?: (?:for|in) this session)?$/;
const ON_EN_SHORT = /^(?:output[- ]discipline|discipline)(?: rules)? on$/;

/** What a user message means for the switch. */
export type Decision = "off" | "on" | "none";

/**
 * Classify one user message. Only a whole message counts, so a longer message
 * that quotes or discusses a trigger cannot change the switch.
 */
export function decide(text: string): Decision {
	const normalized = normalizeSentence(text);
	const compact = compactSentence(text);
	if (
		OFF_ZH.test(compact) ||
		OFF_EN.test(normalized) ||
		OFF_EN_VERB.test(normalized) ||
		OFF_EN_SHORT.test(normalized)
	) {
		return "off";
	}
	if (
		ON_ZH.test(compact) ||
		ON_EN.test(normalized) ||
		ON_EN_VERB.test(normalized) ||
		ON_EN_SHORT.test(normalized)
	) {
		return "on";
	}
	return "none";
}

/** The last state entry on the active branch wins. The branch excludes abandoned histories. */
function restoreOff(entries: readonly SessionEntry[], fallback: boolean): boolean {
	let off = fallback;
	for (const entry of entries) {
		if (entry.type !== "custom" || entry.customType !== STATE) continue;
		const data = entry.data as { off?: unknown } | undefined;
		if (typeof data?.off === "boolean") off = data.off;
	}
	return off;
}

function notify(
	ctx: ExtensionCommandContext,
	message: string,
	kind: "info" | "warning" = "info",
): void {
	if (ctx.hasUI) ctx.ui.notify(message, kind);
}

/** Show the exception, not the default: a clean footer means the rules are on. */
function showStatus(ctx: ExtensionContext, off: boolean): void {
	if (!ctx.hasUI) return;
	ctx.ui.setStatus("output-discipline", off ? "discipline: off" : undefined);
}

/** Join the text blocks of one message, ignoring tool calls and thinking blocks. */
function extractText(content: unknown): string {
	if (typeof content === "string") return content.trim();
	if (!Array.isArray(content)) return "";
	const parts: string[] = [];
	for (const block of content) {
		if (
			block &&
			typeof block === "object" &&
			(block as { type?: unknown }).type === "text" &&
			typeof (block as { text?: unknown }).text === "string"
		) {
			parts.push((block as { text: string }).text);
		}
	}
	return parts.join("\n\n").trim();
}

/** The last assistant text on the active branch, or null when there is none. */
function lastAssistantText(ctx: ExtensionContext): string | null {
	const branch = ctx.sessionManager.getBranch();
	for (let index = branch.length - 1; index >= 0; index--) {
		const entry = branch[index];
		if (entry.type !== "message" || entry.message.role !== "assistant") continue;
		const text = extractText(entry.message.content);
		if (text) return text;
	}
	return null;
}

function clearCheck(ctx: ExtensionContext): void {
	if (ctx.hasUI) ctx.ui.setWidget(CHECK_WIDGET, undefined);
}

/** Replace the temporary file path in checker output with a stable label. */
function formatCheckerLine(file: string, line: string): string {
	return line.startsWith(`${file}:`) ? `reply:${line.slice(file.length + 1)}` : line;
}

/**
 * Run the skill's advisory checker on the last assistant reply. The reply goes to
 * a private temporary file because pi.exec has no stdin option. The checker reads
 * Markdown, so the reply keeps its structure and the checker skips code and tables.
 */
async function checkLastReply(pi: ExtensionAPI, ctx: ExtensionCommandContext): Promise<void> {
	clearCheck(ctx);
	if (!ctx.isIdle()) {
		notify(ctx, "Output discipline check: wait for the current reply to finish.", "warning");
		return;
	}
	const text = lastAssistantText(ctx);
	if (!text) {
		notify(ctx, "Output discipline check: no assistant text in this branch yet.", "warning");
		return;
	}
	if (!existsSync(CHECKER)) {
		notify(
			ctx,
			"Output discipline check: the ste-writing checker is missing. Load the package's skill directory.",
			"error",
		);
		return;
	}

	let directory: string | undefined;
	try {
		directory = await mkdtemp(join(tmpdir(), "pi-output-discipline-"));
		const file = join(directory, "reply.md");
		await writeFile(file, text.endsWith("\n") ? text : `${text}\n`, {
			encoding: "utf8",
			mode: 0o600,
		});
		const result = await pi.exec("python3", [CHECKER, file], {
			cwd: ctx.cwd,
			timeout: 30_000,
			maxBuffer: 4 * 1024 * 1024,
		});
		if (result.code !== 0) {
			const detail =
				result.stderr.trim() || result.stdout.trim() || `exit code ${result.code}`;
			notify(ctx, `Output discipline check failed: ${detail}`, "error");
			return;
		}

		const lines = result.stdout
			.trim()
			.split("\n")
			.filter(Boolean)
			.map((line) => formatCheckerLine(file, line));
		const summary = result.stderr
			.trim()
			.split("\n")
			.filter(Boolean)
			.map((line) => line.replace(`${file}: `, ""))
			.join(" ")
			.trim();

		if (lines.length === 0) {
			notify(ctx, `Output discipline check: clean. ${summary || "No findings."}`, "info");
			return;
		}

		notify(ctx, `Output discipline check: ${summary || `${lines.length} findings`}`, "warning");
		if (ctx.hasUI) {
			const shown = lines.slice(0, 10);
			if (lines.length > shown.length) {
				shown.push(`... and ${lines.length - shown.length} more. Only the first 10 are shown.`);
			}
			ctx.ui.setWidget(CHECK_WIDGET, ["Output discipline check", ...shown]);
		}
	} catch (error) {
		const message = error instanceof Error ? error.message : String(error);
		notify(ctx, `Output discipline check failed: ${message}`, "error");
	} finally {
		if (directory) await rm(directory, { recursive: true, force: true });
	}
}

export default function outputDiscipline(pi: ExtensionAPI): void {
	let off = false;

	// A one-off way to start a session with the rules off. A session entry written
	// by /discipline still wins on resume, because the user made that choice later.
	pi.registerFlag("no-discipline", {
		description: "Start this session with output discipline off",
		type: "boolean",
		default: false,
	});

	const persist = (): void => {
		try {
			pi.appendEntry(STATE, { off });
		} catch {
			// An ephemeral session has no log. The in-memory switch still works.
		}
	};

	const setOff = (value: boolean, ctx: ExtensionContext): void => {
		off = value;
		persist();
		clearCheck(ctx);
		showStatus(ctx, off);
	};

	const restoreFromActiveBranch = (ctx: ExtensionContext): boolean => {
		const branch = ctx.sessionManager.getBranch();
		// A resumed session has its branch already. The fallback covers the moment
		// before the first run, when a session may not expose one yet.
		const entries = branch.length > 0 ? branch : ctx.sessionManager.getEntries();
		return restoreOff(entries, pi.getFlag("no-discipline") === true);
	};

	pi.on("session_start", async (_event, ctx) => {
		off = restoreFromActiveBranch(ctx);
		clearCheck(ctx);
		showStatus(ctx, off);
	});

	pi.on("session_tree", async (_event, ctx) => {
		// Tree navigation can move to a branch with a different setting. Re-read the
		// active branch, so the switch follows the history the user is looking at.
		off = restoreFromActiveBranch(ctx);
		clearCheck(ctx);
		showStatus(ctx, off);
	});

	pi.on("input", async (event, ctx) => {
		// A plugin that echoes a trigger must not switch the rules off by accident.
		if (event.source === "extension") return { action: "continue" as const };
		const decision = decide(event.text);
		if (decision === "none") return { action: "continue" as const };
		// The input handler runs before before_agent_start, so this run already sees
		// the new state.
		setOff(decision === "off", ctx);
		return { action: "continue" as const };
	});

	pi.on("before_agent_start", async (event) => {
		// Mutating the named sections is cheaper than replacing the whole system
		// prompt: Pi patches only this section when the switch changes, and the rest
		// of the cached prefix stays stable. Setting the same key every run makes
		// duplicate registration harmless.
		event.systemPromptOptions.sections[SECTION_NAME] = off ? OFF_NOTE : SECTION;
	});

	pi.on("session_shutdown", async (_event, ctx) => {
		clearCheck(ctx);
		if (ctx.hasUI) ctx.ui.setStatus("output-discipline", undefined);
	});

	pi.registerCommand("discipline", {
		description: "Show, change, or check output discipline for this session",
		getArgumentCompletions: (prefix) => {
			const values = ["on", "off", "status", "toggle", "check"];
			const matches = values.filter((value) => value.startsWith(prefix.trim().toLowerCase()));
			return matches.length > 0
				? matches.map((value) => ({ value, label: value }))
				: null;
		},
		handler: async (args, ctx) => {
			const argument = args.trim().toLowerCase();
			if (argument === "check") {
				await checkLastReply(pi, ctx);
				return;
			}
			if (argument === "off" || argument === "on" || argument === "toggle") {
				const next = argument === "toggle" ? !off : argument === "off";
				setOff(next, ctx);
				notify(ctx, `Output discipline is ${off ? "off" : "on"} for this session.`);
				return;
			}
			if (argument === "" || argument === "status") {
				notify(
					ctx,
					off
						? "Output discipline: off for this session. Send /discipline on to turn it on."
						: "Output discipline: on for this session (default). Send /discipline off to turn it off.",
				);
				return;
			}
			notify(ctx, "Usage: /discipline [on|off|status|toggle|check]", "warning");
		},
	});
}
