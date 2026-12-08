import { spawnSync } from "node:child_process";
import * as fs from "node:fs";
import * as path from "node:path";
import { fileURLToPath } from "node:url";
import type { ExtensionAPI, ExtensionCommandContext, ExtensionToolContext, Theme } from "@earendil-works/pi-coding-agent";
import { discoverAgents, loadAgent, parseToolsCsv } from "./agents.ts";
import { killAllProcessChildren, runInProcess } from "./runner-process.ts";
import { getTmuxAttachCommand, killAllTmuxChildren, listActiveTmuxRuns, runInTmux } from "./runner-tmux.ts";
import {
	type BackendKind, createRunId, DEFAULT_INACTIVITY_TIMEOUT_SEC, DEFAULT_MAX_CONCURRENCY, emptyUsage,
	getSubagentsRootDir, type ResolvedTask, resolveSessionHandlePath, type SubagentDetails,
	type SubagentTaskInput, type TaskRunResult, truncateText,
} from "./types.ts";

const TASK_PROPS = {
	prompt: { type: "string", description: "Task prompt for the child Pi instance." },
	files: { type: "array", items: { type: "string" }, description: "Optional file paths passed as @file references." },
	agent: { type: "string", description: "Optional agent name from .pi/agents/<name>.md or ~/.pi/agent/agents/<name>.md." },
	model: { type: "string", description: "Model override; overrides agent frontmatter." },
	thinking: { type: "string", enum: ["off", "minimal", "low", "medium", "high", "xhigh", "max"], description: "Thinking level override." },
	tools: { type: "string", description: "Comma-separated tool allowlist (e.g. read,grep,find,ls); overrides frontmatter." },
	session: { type: "string", description: "Optional logical session name to persist and resume." },
	cwd: { type: "string", description: "Optional working directory." },
	backend: { type: "string", enum: ["process", "tmux"], description: 'Execution backend ("process" default, or "tmux").' },
	inactivityTimeoutSec: { type: "number", description: "Kill after N seconds of stdout inactivity (default 600)." },
	noExtensions: { type: "boolean", description: "Pass --no-extensions to isolate child from parent extensions." },
} as const;

const SUBAGENT_PARAMETERS = {
	type: "object",
	properties: {
		...TASK_PROPS,
		tasks: { type: "array", description: "Parallel task list (mutually exclusive with top-level prompt).", items: { type: "object", properties: TASK_PROPS, required: ["prompt"] } },
		maxConcurrency: { type: "number", description: "Max parallel tasks to run concurrently (default 4)." },
	},
} as const;

interface SubagentParams extends Partial<SubagentTaskInput> { tasks?: SubagentTaskInput[]; maxConcurrency?: number; }

const isFailed = (r: TaskRunResult) => r.status === "failed" || r.status === "aborted" || r.status === "timeout";
const fmtSec = (ms: number) => `${(ms / 1000).toFixed(1)}s`;
const fmtTok = (n: number) => (n < 1000 ? String(n) : n < 1e6 ? `${(n / 1000).toFixed(1)}k` : `${(n / 1e6).toFixed(1)}M`);
const fmtUsage = (r: TaskRunResult) =>
	[r.usage.turns ? `${r.usage.turns}t` : "", r.usage.input ? `in=${fmtTok(r.usage.input)}` : "", r.usage.output ? `out=${fmtTok(r.usage.output)}` : "", r.usage.cost ? `$${r.usage.cost.toFixed(4)}` : "", r.model ?? ""].filter(Boolean).join(" ");

function formatSummary(r: TaskRunResult, maxBytes: number, maxLines: number): string {
	const lines = [`[${r.runId}] ${r.label} | status=${r.status} | exit=${r.exitCode ?? "null"} | elapsed=${fmtSec(r.elapsedMs)} | backend=${r.backend}`];
	const usage = fmtUsage(r);
	if (usage) lines.push(`usage: ${usage}`);
	lines.push(`log: ${r.logPath}`);
	if (r.sessionFile) lines.push(`session: ${r.sessionFile}`);
	if (r.tmuxSession) lines.push(`tmux: ${r.tmuxSession}`);
	try { if (fs.existsSync(r.stderrPath) && fs.statSync(r.stderrPath).size > 0) lines.push(`stderr: ${r.stderrPath}`); } catch { /* ignore */ }
	if (r.error) lines.push(`error: ${r.error}`);
	if (r.finalResponse) {
		const cut = truncateText(r.finalResponse, maxBytes, maxLines);
		lines.push("", cut.text);
		if (cut.truncated) lines.push(`\n[truncated: ${cut.omittedBytes} bytes omitted; full transcript at ${r.logPath}]`);
	} else if (!r.error) lines.push("", "(no response)");
	return lines.join("\n");
}

async function mapWithConcurrency<T, R>(items: T[], limit: number, fn: (item: T, idx: number) => Promise<R>): Promise<R[]> {
	const out = new Array<R>(items.length);
	let next = 0;
	await Promise.all(Array.from({ length: Math.max(1, Math.min(limit, items.length)) }, async () => {
		while (next < items.length) { const idx = next++; out[idx] = await fn(items[idx], idx); }
	}));
	return out;
}

function clipAnsi(line: string, width: number): string {
	const clean = line.replace(/\r/g, "").replace(/\t/g, "  ");
	let vis = 0, out = "";
	for (let i = 0; i < clean.length; ) {
		if (clean[i] === "\x1b" && clean[i + 1] === "[") {
			const end = clean.indexOf("m", i + 2);
			if (end !== -1) { out += clean.slice(i, end + 1); i = end + 1; continue; }
		}
		if (vis >= width) return `${out}\x1b[0m`;
		out += clean[i++]; vis++;
	}
	return out;
}

const renderLines = (lines: string[]) => ({ render: (w: number) => lines.flatMap((l) => l.split("\n")).map((l) => clipAnsi(l, Math.max(1, w))), invalidate() {} });
const statusIcon = (s: TaskRunResult["status"], theme: Theme) =>
	s === "completed" ? theme.fg("success", "✓") : s === "running" || s === "pending" ? theme.fg("warning", "⏳") : theme.fg("error", "✗");
const makeStub = (label: string, backend: BackendKind, status: TaskRunResult["status"], error?: string): TaskRunResult =>
	({ runId: createRunId(), label, backend, status, exitCode: null, elapsedMs: 0, usage: emptyUsage(), error, finalResponse: "", logPath: "", stderrPath: "" });

function resolveTask(input: SubagentTaskInput, defaults: SubagentParams, idx: number, ctx: ExtensionToolContext): { task?: ResolvedTask; error?: string } {
	const cwd = path.resolve(ctx.cwd, input.cwd ?? defaults.cwd ?? ".");
	const agent = input.agent ? loadAgent(input.agent, cwd) ?? undefined : undefined;
	if (input.agent && !agent) return { error: `Unknown agent "${input.agent}" (available: ${discoverAgents(cwd).map((a) => a.name).join(", ") || "none"})` };
	const backend: BackendKind = input.backend ?? defaults.backend ?? "process";
	const timeoutSec = input.inactivityTimeoutSec ?? defaults.inactivityTimeoutSec ?? DEFAULT_INACTIVITY_TIMEOUT_SEC;
	if (!(timeoutSec > 0)) return { error: "inactivityTimeoutSec must be > 0" };

	const explicitModel = input.model?.trim() || undefined;
	const explicitThinking = input.thinking?.trim() || undefined;
	const sessionName = input.session?.trim() || undefined;
	const runId = createRunId();
	const runDir = path.join(getSubagentsRootDir(), runId);
	return {
		task: {
			runId, label: agent?.name ?? (sessionName ? `general:${sessionName}` : `task-${idx + 1}`),
			prompt: input.prompt, files: input.files ?? [], agent,
			model: explicitModel ?? agent?.model ?? (ctx.model ? `${ctx.model.provider}/${ctx.model.id}` : undefined),
			thinking: explicitThinking ?? agent?.thinking ?? (!explicitModel && !agent?.model ? ctx.thinkingLevel : undefined),
			tools: input.tools !== undefined ? parseToolsCsv(input.tools) : agent?.tools,
			noExtensions: input.noExtensions ?? defaults.noExtensions ?? agent?.noExtensions ?? false,
			sessionName, sessionFile: sessionName ? resolveSessionHandlePath(sessionName) : undefined,
			cwd, backend, inactivityTimeoutSec: timeoutSec, runDir,
			transcriptPath: path.join(runDir, "transcript.jsonl"), stderrPath: path.join(runDir, "stderr.log"), metaPath: path.join(runDir, "meta.json"),
		},
	};
}

async function handleSubagentCommand(args: string, ctx: ExtensionCommandContext): Promise<void> {
	const notify = (msg: string, kind: "info" | "warning" | "error" = "info") => { if (ctx.hasUI) ctx.ui.notify(msg, kind); };
	const runs = listActiveTmuxRuns();
	if (!runs.length) return notify("No active tmux subagent sessions.");
	const q = args.trim();
	let selected = q ? runs.find((r) => r.tmuxSession === q || r.runId.startsWith(q) || r.label === q) : undefined;
	if (!selected) {
		if (!ctx.hasUI) return notify(runs.map((r) => `${r.tmuxSession} (${r.label})`).join("\n"));
		const options = runs.map((r) => `${r.tmuxSession} — ${r.label} (${fmtSec(Date.now() - r.startedAt)})`);
		const choice = await ctx.ui.select("Attach to active tmux subagent", options);
		if (!choice) return;
		selected = runs[options.indexOf(choice)];
	}
	if (!selected) return notify(`No active tmux subagent matching "${q}".`, "warning");

	const attach = getTmuxAttachCommand(selected.tmuxSession);
	if (attach.isSwitch) {
		const res = spawnSync(attach.command, attach.args, { encoding: "utf8" });
		if (res.status !== 0) notify(`tmux switch-client failed: ${(res.stderr || res.stdout).trim()}`, "error");
		return;
	}
	if (ctx.mode !== "tui") return notify(`Run: ${attach.command} ${attach.args.join(" ")}`);
	await ctx.ui.custom<void>((tui, _theme, _kb, done) => {
		tui.stop(); process.stdout.write("\x1b[2J\x1b[H");
		spawnSync(attach.command, attach.args, { stdio: "inherit", env: process.env });
		tui.start(); tui.requestRender(true); done();
		return { render: () => [], invalidate: () => {} };
	});
}

const SKILL_PATH = path.join(path.dirname(fileURLToPath(import.meta.url)), "skills", "subagent", "SKILL.md");

function capList(items: string[], max: number): string {
	return items.length <= max ? items.join(", ") : `${items.slice(0, max).join(", ")} (+${items.length - max} more)`;
}

function formatSubagentModelsSection(ctx: ExtensionToolContext): string | undefined {
	const current = ctx.model ? `${ctx.model.provider}/${ctx.model.id}${ctx.thinkingLevel ? ` (thinking: ${ctx.thinkingLevel})` : ""}` : undefined;
	const scopedEntries = ctx.scopedModels ?? [];
	const scopedIds = new Set(scopedEntries.map((s) => `${s.model.provider}/${s.model.id}`));
	const scoped = scopedEntries.map((s) => `${s.model.provider}/${s.model.id}${s.thinkingLevel ? `:${s.thinkingLevel}` : ""}`);
	const avail = Array.from(new Set((ctx.modelRegistry?.getAvailable?.() ?? []).map((m) => `${m.provider}/${m.id}`)))
		.filter((id) => !scopedIds.has(id));
	if (!current && !scoped.length && !avail.length) return undefined;
	const lines = [
		"## Subagent models",
		"When invoking `subagent`, omit `model` to inherit the current model (or agent frontmatter). If selecting an override yourself, choose only from the models below (prefer scoped models; never guess unlisted IDs):",
	];
	if (current) lines.push(`- Current (default): ${current}`);
	if (scoped.length) lines.push(`- Scoped models: ${capList(scoped, 20)}`);
	if (avail.length) lines.push(`- ${scoped.length ? "Other authenticated models" : "Authenticated models"}: ${capList(avail, 15)}`);
	return lines.join("\n");
}

export default function subagentExtension(pi: ExtensionAPI): void {
	if (process.env.PI_SUBAGENT_CHILD === "1") return;

	pi.on("resources_discover", () => (fs.existsSync(SKILL_PATH) ? { skillPaths: [SKILL_PATH] } : undefined));
	pi.on("before_agent_start", (event, ctx) => {
		if (!event.systemPromptOptions.selectedTools.includes("subagent")) return;
		const section = formatSubagentModelsSection(ctx as ExtensionToolContext);
		if (section) event.systemPromptOptions.sections.subagent_models = section;
	});
	pi.on("tool_result", (event) => {
		if (event.toolName === "subagent" && (event.details as SubagentDetails | undefined)?.isError) return { isError: true };
	});
	pi.on("session_shutdown", () => { killAllProcessChildren(); killAllTmuxChildren(); });

	pi.registerTool({
		name: "subagent",
		label: "Subagent",
		promptSnippet: "Delegate one task or parallel tasks to isolated child Pi processes (process or tmux backend).",
		promptGuidelines: [
			"Use `subagent` for parallel independent investigations (`tasks`), fresh-context reviews, or verbose build/test runs that would crowd the main context; skip it for trivial single-file lookups.",
			"Make every subagent `prompt` self-contained (pass relevant paths in `files`), use `tools: \"read,grep,find,ls\"` for read-only work, and never let concurrent tasks edit the same files.",
			"Load the `subagent` skill when planning multi-task delegation, named sessions, or `tmux` runs.",
		],
		description: "Run one subagent task (prompt) or parallel tasks (tasks array, default maxConcurrency=4) in isolated child Pi instances with optional agent profiles, explicit overrides, named sessions, and process/tmux backends.",
		parameters: SUBAGENT_PARAMETERS as any,

		async execute(_toolCallId, rawParams, signal, onUpdate, ctx) {
			const params = rawParams as SubagentParams;
			const hasTasks = Array.isArray(params.tasks) && params.tasks.length > 0;
			const hasSingle = typeof params.prompt === "string" && params.prompt.trim().length > 0;
			if (hasTasks === hasSingle) {
				const err = hasTasks ? "Provide either top-level prompt or tasks array, not both." : "Provide a prompt or a non-empty tasks array.";
				return { content: [{ type: "text", text: err }], details: { mode: "single", results: [makeStub("subagent", params.backend ?? "process", "failed", err)], isError: true } };
			}

			const mode: SubagentDetails["mode"] = hasTasks ? "parallel" : "single";
			const inputs: SubagentTaskInput[] = hasTasks ? params.tasks! : [params as SubagentTaskInput];
			const startedAt = Date.now();
			const results = inputs.map((t, i) => makeStub(t.agent || t.session || `task-${i + 1}`, t.backend ?? params.backend ?? "process", "pending"));
			const emit = () => {
				if (!onUpdate) return;
				const done = results.filter((r) => r.status !== "pending" && r.status !== "running").length;
				const running = results.filter((r) => r.status === "running").length;
				onUpdate({ content: [{ type: "text", text: `${done}/${results.length} done, ${running} running` }], details: { mode, results: results.map((r) => ({ ...r })), isError: false } });
			};

			await mapWithConcurrency(inputs, Math.max(1, Math.floor(params.maxConcurrency ?? DEFAULT_MAX_CONCURRENCY)), async (input, idx) => {
				const resolved = resolveTask(input, params, idx, ctx);
				if (!resolved.task) { results[idx] = makeStub(input.agent || `task-${idx + 1}`, input.backend ?? params.backend ?? "process", "failed", resolved.error); return emit(); }
				const runner = resolved.task.backend === "tmux" ? runInTmux : runInProcess;
				results[idx] = await runner(resolved.task, { signal, onUpdate: (p) => { results[idx] = p; emit(); } });
				emit();
			});

			const text = mode === "single"
				? formatSummary(results[0], 8192, 120)
				: [`Parallel subagent run: ${results.filter((r) => r.status === "completed").length}/${results.length} completed, elapsed ${fmtSec(Date.now() - startedAt)}`,
					...results.map((r) => formatSummary(r, 4096, 60))].join("\n\n---\n\n");
			return { content: [{ type: "text", text }], details: { mode, results, isError: results.some(isFailed) } satisfies SubagentDetails };
		},

		renderCall(rawArgs, theme) {
			const args = rawArgs as SubagentParams;
			if (args.tasks?.length) {
				const lines = [`${theme.fg("toolTitle", theme.bold("subagent "))}${theme.fg("accent", `parallel (${args.tasks.length} tasks)`)}`];
				for (const t of args.tasks.slice(0, 3)) lines.push(`  ${theme.fg("accent", t.agent || "general")} ${theme.fg("dim", t.prompt.length > 50 ? `${t.prompt.slice(0, 50)}…` : t.prompt)}`);
				if (args.tasks.length > 3) lines.push(`  ${theme.fg("muted", `+${args.tasks.length - 3} more`)}`);
				return renderLines(lines);
			}
			const backend = args.backend && args.backend !== "process" ? ` [${args.backend}]` : "";
			const prompt = args.prompt ? (args.prompt.length > 60 ? `${args.prompt.slice(0, 60)}…` : args.prompt) : "";
			return renderLines([`${theme.fg("toolTitle", theme.bold("subagent "))}${theme.fg("accent", args.agent || "general")}${theme.fg("muted", backend)} ${theme.fg("dim", prompt)}`]);
		},

		renderResult(result, { expanded }, theme) {
			const details = result.details as SubagentDetails | undefined;
			if (!details?.results.length) return renderLines([result.content[0]?.type === "text" ? result.content[0].text : "(no output)"]);
			const lines: string[] = [];
			if (details.mode === "parallel") {
				const ok = details.results.filter((r) => r.status === "completed").length;
				const active = details.results.some((r) => r.status === "running" || r.status === "pending");
				const icon = active ? theme.fg("warning", "⏳") : ok === details.results.length ? theme.fg("success", "✓") : theme.fg("error", "✗");
				lines.push(`${icon} ${theme.fg("toolTitle", theme.bold("subagent "))}${theme.fg("accent", `${ok}/${details.results.length} completed`)}`);
			}
			for (const r of details.results) {
				const meta = [r.backend === "tmux" ? "tmux" : "", fmtSec(r.elapsedMs), fmtUsage(r), r.status === "running" ? r.lastActivity ?? "" : ""].filter(Boolean).join(" · ");
				lines.push(`${statusIcon(r.status, theme)} ${theme.fg("accent", r.label)} ${theme.fg("dim", meta)}`);
				if (r.error) lines.push(`  ${theme.fg("error", r.error)}`);
				else if (r.finalResponse) {
					const respLines = r.finalResponse.split("\n"), limit = expanded ? 20 : 3;
					for (const p of respLines.slice(0, limit)) lines.push(`  ${theme.fg("toolOutput", p)}`);
					if (respLines.length > limit) lines.push(`  ${theme.fg("muted", "(Ctrl+O to expand)")}`);
				}
				if (r.logPath) lines.push(`  ${theme.fg("muted", `log: ${r.logPath}`)}`);
			}
			return renderLines(lines);
		},
	});

	pi.registerCommand("subagent", { description: "List active tmux-backed subagent runs and attach to one", handler: handleSubagentCommand });
}
