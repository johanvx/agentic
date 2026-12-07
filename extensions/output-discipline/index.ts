/**
 * Output discipline for Pi.
 *
 * One branch-local switch controls task judgment, controlled prose, and short
 * request-local reminders. The advisory prose checker runs only on demand.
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

Identify the requested outcome and the authority for each part. An explanation, comparison, or review alone does not authorize edits. For an authorized fix, inspect the cause, preserve existing callers, make the smallest complete change, and test the affected behavior. Follow project approval rules. Resolve reversible details from evidence. Ask when an unknown changes scope, risk, cost, or acceptance.

Judge the actual artifact. For a UI, inspect the result and exercise its key interaction. For a research claim, check the source, assumptions, baseline, and contrary evidence. Distinguish what a check demonstrates from what remains unknown. Finish independent work if one part is blocked.

Lead with the answer in the user's language. Respect the requested format and the artifact's language. Recommend an option when the evidence supports one. Give the reason that changes the decision. State a failed or missing check beside the affected claim, with its consequence and next step. Omit routine tool narration and unchanged-file reports unless requested or material.

Use the smallest useful form: prose by default, a table for choices, a diagram for a flow. A simple fact needs one to three sentences. Give mechanisms and examples when the reader needs depth. Make headings state their claims. Cut empty openings and repeated conclusions.

### Controlled technical English

Apply ASD-STE100 Issue 9 to technical prose. Accuracy takes precedence.

- One idea per sentence. Steps and procedures: 20 words maximum, imperative, one action each. Explanations and descriptions: 25 words maximum.
- Actor before verb, active voice, and a verb for the action, not a noun: analyze the trace, not perform an analysis of the trace. Simple tenses only, no -ing verb forms, no phrasal verbs.
- Multi-word nouns: three words maximum. The report on the calibration, not the sensor calibration data processing report.
- One term per concept, used the same way every time. A technical term is a name, not a style choice.
- Delete what carries nothing: very, quite, robustly, seamlessly, significantly without a number, it is worth noting that.
- No semicolons in running prose. No e.g., i.e., etc., cf. or et al. Write for example, that is, and other items, compare, and coauthors.
- One topic per paragraph, six sentences maximum.

Academic honesty outranks compliance. A hedge that states a real limit stays. A concrete limit beats a modal pile: in the 12 runs tested, not it might possibly be the case that. Keep field terms, citations, formulas, identifiers, commands, quoted text and reported results exactly as given. Simplify around them, never in them. If a sentence loses a distinction, split it instead of flattening it.

In any language other than English, carry over the sentence shape, not the English vocabulary rules. Chinese is the worked example: 一句一意，一句超过 4 个逗号就拆。步骤 40 字、说明 55 字。主语在前，少用「被」。「对结果进行分析」写成「分析结果」，「进行了优化」写成「优化了」，删掉「得到／受到」加动词的被动式。一个名词短语最多两个「的」。空评换成测量：「有效提升」写成「吞吐量从 1.2 万次/秒升到 1.8 万次/秒」。全角标点，标点前不留空格，不用分号串句。术语首现写「调度器（scheduler）」，之后统一。引文、公式、代码、数字与单位原样保留。

For longer drafts, use the available \`ste-writing\` skill. Confirm a standalone request to switch discipline on or off in one line.`;

/**
 * Kept in the prompt while the section is off. The heading explains why the rules
 * vanished, and the first instruction keeps a toggle sentence from ending in a
 * silent reply.
 */
export const OFF_NOTE = `## Output discipline

Discipline is off for this session. If the user just switched it off, confirm in one line. Otherwise follow the normal instructions.`;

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
function restoreState(entries: readonly SessionEntry[], initiallyOff: boolean) {
	let off = initiallyOff;
	let steer = true;
	for (const entry of entries) {
		if (entry.type !== "custom" || entry.customType !== STATE) continue;
		const data = entry.data as { off?: unknown; steer?: unknown } | undefined;
		if (typeof data?.off === "boolean") off = data.off;
		if (typeof data?.steer === "boolean") steer = data.steer;
	}
	return { off, steer };
}

function notify(
	ctx: ExtensionCommandContext,
	message: string,
	kind: "info" | "warning" | "error" = "info",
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
		// Run outside the workspace and emit UTF-8 even when Windows redirects stdout.
		const args = ["-I", "-X", "utf8", CHECKER, file];
		const options = { cwd: directory, timeout: 30_000, maxBuffer: 4 * 1024 * 1024 };
		let result = await pi.exec("python3", args, options);
		// The WindowsApps python3 alias can exit 9009 without starting Python.
		// Retry only a missing launcher, never an error from the checker itself.
		const missingLauncher = process.platform === "win32" &&
			(result.code === 9009 || (result.code === 1 && /spawn python3 ENOENT/i.test(result.stderr)));
		if (missingLauncher) {
			result = await pi.exec("uv", ["run", "--no-project", "--no-config", "--offline",
				"--no-python-downloads", "python", ...args], options);
		}
		if (result.code !== 0) {
			const detail = result.stderr.trim() || result.stdout.trim() || `exit code ${result.code}`;
			const hint = missingLauncher ? " Windows could not start python3. Check that uv can find a local Python 3 interpreter." : "";
			notify(ctx, `Output discipline check failed:${hint} ${detail}`, "error");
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

// A worker loader must choose its role. RPC transport alone says nothing about ownership.
export interface DisciplineOptions {
	role?: "main" | "worker" | "independent";
	completedResultTypes?: readonly string[];
}

const ROLE = {
	main: "Delegate only with authorization and a concrete benefit. Assign one owner per change. Check a worker's evidence before deciding what to use.",
	worker: "Work only on your assigned part. Respect its write boundaries. Return the result, evidence, and any dependency the parent must resolve.",
	independent: "Complete the current assignment with the tools and permissions available. Do not assume a parent or workers.",
};

export default function outputDiscipline(pi: ExtensionAPI, options: DisciplineOptions = {}): void {
	const role = options.role ?? "main";
	const completed = new Set(options.completedResultTypes);
	const standing = `${SECTION}\n\n${ROLE[role]}`;
	let off = false;
	let steer = true;

	// A one-off way to start a session with the rules off. A session entry written
	// by /discipline still wins on resume, because the user made that choice later.
	pi.registerFlag("no-discipline", {
		description: "Start this session with output discipline off",
		type: "boolean",
		default: false,
	});

	const persist = (): void => {
		try {
			pi.appendEntry(STATE, { off, steer });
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

	const restoreFromActiveBranch = (ctx: ExtensionContext) => {
		({ off, steer } = restoreState(ctx.sessionManager.getBranch(), pi.getFlag("no-discipline") === true));
	};

	pi.on("session_start", async (_event, ctx) => {
		restoreFromActiveBranch(ctx);
		clearCheck(ctx);
		showStatus(ctx, off);
	});

	pi.on("session_tree", async (_event, ctx) => {
		// Tree navigation can move to a branch with a different setting. Re-read the
		// active branch, so the switch follows the history the user is looking at.
		restoreFromActiveBranch(ctx);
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
		event.systemPromptOptions.sections[SECTION_NAME] = off ? OFF_NOTE : standing;
	});

	// Only project a reminder at a fresh input boundary. Tool continuations must
	// retain their exact results. Nothing here appends history or starts a turn.
	pi.on("context_with_system", (event) => {
		if (off || !steer || event.messages[0]?.role !== "system") return;
		const last = event.messages.findLast((message) => message.role !== "system");
		if (!last) return;
		let content: string;
		if (last.role === "user") {
			content = role === "worker" ? "Stay within the assignment. Return evidence the parent can check."
				: "Respect the requested stage. Give findings for a review, a verified change for an authorized fix.";
		} else if (role === "main" && last.role === "custom" && completed.has(last.customType)) {
			content = "Check the reported result against the assignment. Use verified evidence and resolve any remaining dependency.";
		} else return;
		return { messages: [...event.messages, { role: "custom" as const, customType: "output-discipline:reminder",
			content, display: false, timestamp: last.timestamp }] };
	});

	pi.on("session_shutdown", async (_event, ctx) => {
		clearCheck(ctx);
		if (ctx.hasUI) ctx.ui.setStatus("output-discipline", undefined);
	});

	pi.registerCommand("discipline", {
		description: "Show, change, or check output discipline for this session",
		getArgumentCompletions: (prefix) => {
			const values = ["on", "off", "status", "toggle", "check", "steer on", "steer off"];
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
			if (argument === "steer on" || argument === "steer off") {
				steer = argument === "steer on";
				persist();
				notify(ctx, `Reminders ${steer ? "enabled" : "disabled"}. Discipline is ${off ? "off" : "on"}.`);
				return;
			}
			if (argument === "" || argument === "status") {
				notify(
					ctx,
					off
						? "Output discipline: off for this session. Send /discipline on to turn it on."
						: `Output discipline: on (${role}, reminders ${steer ? "on" : "off"}).`,
				);
				return;
			}
			notify(ctx, "Usage: /discipline [on|off|status|toggle|check|steer on|steer off]", "warning");
		},
	});
}
