import { createHash, randomBytes } from "node:crypto";
import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";

export type BackendKind = "process" | "tmux";
export type RunStatus = "pending" | "running" | "completed" | "failed" | "aborted" | "timeout";

export interface UsageStats {
	input: number; output: number; cacheRead: number; cacheWrite: number;
	cost: number; contextTokens: number; turns: number;
}

export interface AgentConfig {
	name: string; description: string; model?: string; thinking?: string;
	tools?: string[]; noExtensions?: boolean; systemPrompt: string;
	source: "user" | "project"; filePath: string;
}

export interface SubagentTaskInput {
	prompt: string; files?: string[]; agent?: string; model?: string; thinking?: string;
	tools?: string; session?: string; cwd?: string; backend?: BackendKind;
	inactivityTimeoutSec?: number; noExtensions?: boolean;
}

export interface ResolvedTask {
	runId: string; label: string; prompt: string; files: string[]; agent?: AgentConfig;
	model?: string; thinking?: string; tools?: string[]; sessionName?: string; sessionFile?: string;
	cwd: string; backend: BackendKind; inactivityTimeoutSec: number; noExtensions: boolean;
	runDir: string; transcriptPath: string; stderrPath: string; metaPath: string;
}

export interface TaskRunResult {
	runId: string; label: string; agent?: string; backend: BackendKind; status: RunStatus;
	exitCode: number | null; signal?: NodeJS.Signals; elapsedMs: number; usage: UsageStats;
	model?: string; stopReason?: string; error?: string; lastActivity?: string;
	finalResponse: string; logPath: string; stderrPath: string; sessionFile?: string; tmuxSession?: string;
}

export interface ActiveTmuxRun {
	runId: string; tmuxSession: string; label: string; cwd: string;
	startedAt: number; sessionFile: string; logPath: string;
}

export interface SubagentDetails { mode: "single" | "parallel"; results: TaskRunResult[]; isError: boolean; }
export interface RunnerContext { signal?: AbortSignal; onUpdate?: (result: TaskRunResult) => void; }
export interface ParseAccumulator {
	usage: UsageStats; model?: string; stopReason?: string;
	errorMessage?: string; finalResponse: string; lastActivity?: string;
}

export const DEFAULT_INACTIVITY_TIMEOUT_SEC = 600;
export const DEFAULT_MAX_CONCURRENCY = 4;

export const emptyUsage = (): UsageStats => ({
	input: 0, output: 0, cacheRead: 0, cacheWrite: 0, cost: 0, contextTokens: 0, turns: 0,
});

export function getAgentBaseDir(): string {
	const raw = process.env.PI_CODING_AGENT_DIR?.trim();
	if (!raw) return path.join(os.homedir(), ".pi", "agent");
	return raw.startsWith("~/") ? path.join(os.homedir(), raw.slice(2)) : path.resolve(raw);
}

export const getSubagentsRootDir = (): string => path.join(getAgentBaseDir(), "subagents");

export function createRunId(): string {
	return `${new Date().toISOString().replace(/[-:.TZ]/g, "").slice(0, 14)}-${randomBytes(4).toString("hex")}`;
}

export function resolveSessionHandlePath(name: string): string {
	const trimmed = name.trim();
	const safe = trimmed.replace(/[^a-zA-Z0-9._-]+/g, "_").replace(/^\.+/, "_") || "session";
	const hash = safe === trimmed && safe.length <= 64 ? "" : `-${createHash("sha256").update(trimmed).digest("hex").slice(0, 8)}`;
	return path.join(getSubagentsRootDir(), "sessions", `${safe.slice(0, 64)}${hash}.jsonl`);
}

export function getPiInvocation(args: string[]): { command: string; args: string[] } {
	const override = process.env.PI_SUBAGENT_BIN?.trim();
	if (override) return { command: override, args };
	const script = process.argv[1];
	const isBunFs = script !== undefined && (script.startsWith("/$bunfs/root/") || /^[A-Za-z]:[\\/]~BUN[\\/]root[\\/]/.test(script));
	if (script && !isBunFs && /(?:pi-coding-agent|[\\/]pi(?:\.js)?$)/.test(script) && fs.existsSync(script)) {
		return { command: process.execPath, args: [script, ...args] };
	}
	return /^(node|bun)(\.exe)?$/.test(path.basename(process.execPath).toLowerCase())
		? { command: "pi", args }
		: { command: process.execPath, args };
}

export function prepareRun(task: ResolvedTask): { command: string; args: string[] } {
	fs.mkdirSync(task.runDir, { recursive: true });
	if (task.sessionFile) fs.mkdirSync(path.dirname(task.sessionFile), { recursive: true });
	let promptFile: string | undefined;
	if (task.agent?.systemPrompt) {
		promptFile = path.join(task.runDir, "system-prompt.md");
		fs.writeFileSync(promptFile, task.agent.systemPrompt, { encoding: "utf8", mode: 0o600 });
	}
	const args: string[] = ["--mode", "json", "-p", ...(task.sessionFile ? ["--session", task.sessionFile] : ["--no-session"])];
	if (task.model) args.push("--model", task.model);
	if (task.thinking) args.push("--thinking", task.thinking);
	if (task.tools?.length) args.push("--tools", task.tools.join(","));
	if (task.noExtensions) args.push("--no-extensions");
	if (promptFile) args.push("--append-system-prompt", promptFile);
	args.push("--", ...task.files.map((f) => `@${f}`), task.prompt);
	return getPiInvocation(args);
}

export function createLineParser(model?: string) {
	const acc: ParseAccumulator = { usage: emptyUsage(), model, finalResponse: "" };
	let buf = "";
	const consume = (line: string): boolean => {
		if (!line.trim()) return false;
		let rec: Record<string, any>;
		try { rec = JSON.parse(line); } catch { return false; }
		if (rec.type === "tool_execution_start" && typeof rec.toolName === "string") {
			acc.lastActivity = `tool:${rec.toolName}`;
			return true;
		}
		const msg = (rec.type === "message_end" || rec.type === "message") && rec.message?.role === "assistant" ? rec.message : null;
		if (!msg) return false;
		acc.usage.turns++;
		const u = msg.usage;
		if (u && typeof u === "object") {
			acc.usage.input += Number(u.input) || 0;
			acc.usage.output += Number(u.output) || 0;
			acc.usage.cacheRead += Number(u.cacheRead) || 0;
			acc.usage.cacheWrite += Number(u.cacheWrite) || 0;
			acc.usage.cost += Number(u.cost?.total) || 0;
			if (typeof u.totalTokens === "number") acc.usage.contextTokens = u.totalTokens;
		}
		if (typeof msg.model === "string" && msg.model) acc.model = msg.model;
		if (typeof msg.stopReason === "string") acc.stopReason = msg.stopReason;
		if (typeof msg.errorMessage === "string" && msg.errorMessage) acc.errorMessage = msg.errorMessage;
		const text = typeof msg.content === "string"
			? msg.content.trim()
			: Array.isArray(msg.content)
				? msg.content.filter((b: any) => b?.type === "text" && typeof b.text === "string").map((b: any) => b.text).join("\n").trim()
				: "";
		if (text) acc.finalResponse = text;
		acc.lastActivity = `turn ${acc.usage.turns}`;
		return true;
	};
	return {
		acc, consume,
		push(chunk: string): boolean {
			const parts = chunk.split("\n");
			parts[0] = buf + parts[0];
			buf = parts.pop() ?? "";
			let changed = false;
			for (const line of parts) if (consume(line)) changed = true;
			return changed;
		},
		flush(): void { if (buf.trim()) consume(buf); buf = ""; },
	};
}

export function buildResult(
	task: ResolvedTask, acc: ParseAccumulator, startedAt: number,
	patch: Pick<TaskRunResult, "status" | "exitCode"> & { error?: string; signal?: NodeJS.Signals; tmuxSession?: string },
): TaskRunResult {
	return {
		runId: task.runId, label: task.label, agent: task.agent?.name, backend: task.backend,
		status: patch.status, exitCode: patch.exitCode, signal: patch.signal, elapsedMs: Date.now() - startedAt,
		usage: { ...acc.usage }, model: acc.model, stopReason: acc.stopReason, error: patch.error,
		lastActivity: acc.lastActivity, finalResponse: acc.finalResponse,
		logPath: task.transcriptPath, stderrPath: task.stderrPath,
		sessionFile: task.sessionFile, tmuxSession: patch.tmuxSession,
	};
}

export function classifyOutcome(o: {
	timedOut: boolean; wasAborted: boolean; timeoutSec: number; code: number | null;
	signal?: NodeJS.Signals | null; spawnError?: Error; missingMsg?: string;
	stderrTail: string; acc: ParseAccumulator;
}): { status: RunStatus; error?: string } {
	if (o.timedOut) return { status: "timeout", error: `Timed out after ${o.timeoutSec}s of stdout inactivity` };
	if (o.wasAborted) return { status: "aborted", error: "Aborted by parent signal" };
	if (o.spawnError) return { status: "failed", error: `Failed to spawn pi: ${o.spawnError.message}` };
	if (o.missingMsg) return { status: "aborted", error: o.missingMsg };
	if (o.signal) return { status: "failed", error: `Terminated by signal ${o.signal}` };
	if (o.code !== 0) return { status: "failed", error: o.acc.errorMessage || o.stderrTail.trim() || `Exited with code ${o.code}` };
	if (o.acc.stopReason === "aborted") return { status: "aborted", error: o.acc.errorMessage || "Subagent stopped (aborted)" };
	if (o.acc.stopReason === "error") return { status: "failed", error: o.acc.errorMessage || o.stderrTail.trim() || "Subagent reported an error" };
	return { status: "completed" };
}

export function truncateText(text: string, maxBytes: number, maxLines: number) {
	const totalBytes = Buffer.byteLength(text, "utf8");
	const lines = text.split("\n");
	if (totalBytes <= maxBytes && lines.length <= maxLines) return { text, truncated: false, omittedBytes: 0 };
	const kept: string[] = [];
	let bytes = 0;
	for (let i = 0; i < Math.min(lines.length, maxLines); i++) {
		const sep = i > 0 ? 1 : 0;
		const lb = Buffer.byteLength(lines[i], "utf8");
		if (bytes + sep + lb > maxBytes) {
			if (!kept.length) {
				let cut = lines[i].slice(0, maxBytes);
				while (Buffer.byteLength(cut, "utf8") > maxBytes) cut = cut.slice(0, -1);
				kept.push(cut);
				bytes = Buffer.byteLength(cut, "utf8");
			}
			break;
		}
		kept.push(lines[i]);
		bytes += sep + lb;
	}
	return { text: kept.join("\n"), truncated: true, omittedBytes: Math.max(0, totalBytes - bytes) };
}

export function writeRunMetadata(task: ResolvedTask, result: TaskRunResult): void {
	try {
		const { finalResponse: _, ...summary } = result;
		fs.writeFileSync(task.metaPath, `${JSON.stringify({ ...summary, cwd: task.cwd, thinking: task.thinking, tools: task.tools, sessionName: task.sessionName }, null, 2)}\n`, "utf8");
	} catch { /* best effort */ }
}
