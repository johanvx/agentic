import { spawnSync } from "node:child_process";
import * as fs from "node:fs";
import * as path from "node:path";
import {
	type ActiveTmuxRun, buildResult, classifyOutcome, createLineParser, prepareRun,
	type ResolvedTask, type RunnerContext, type TaskRunResult, writeRunMetadata,
} from "./types.ts";

const POLL_MS = 100;
const STDERR_TAIL = 4096;
const SKIP_ENV = new Set(["TMUX", "TMUX_PANE", "SHLVL", "_", "PWD", "OLDPWD"]);
const activeTmuxRuns = new Map<string, ActiveTmuxRun>();

const tmuxBaseArgs = () => (process.env.PI_SUBAGENT_TMUX_SOCKET?.trim() ? ["-L", process.env.PI_SUBAGENT_TMUX_SOCKET.trim()] : []);
const runTmux = (args: string[]) => spawnSync("tmux", [...tmuxBaseArgs(), ...args], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
const shQuote = (s: string) => `'${s.replace(/'/g, "'\\''")}'`;

export const isTmuxAvailable = (): boolean => runTmux(["-V"]).status === 0;

export function getTmuxAttachCommand(tmuxSession: string): { command: string; args: string[]; isSwitch: boolean } {
	const isSwitch = Boolean(process.env.TMUX);
	return { command: "tmux", args: [...tmuxBaseArgs(), isSwitch ? "switch-client" : "attach-session", "-t", tmuxSession], isSwitch };
}

export function listActiveTmuxRuns(): ActiveTmuxRun[] {
	const live: ActiveTmuxRun[] = [];
	for (const [id, run] of activeTmuxRuns) {
		if (runTmux(["has-session", "-t", run.tmuxSession]).status === 0) live.push(run);
		else activeTmuxRuns.delete(id);
	}
	return live;
}

function readRange(filePath: string, start: number, end: number): string {
	const fd = fs.openSync(filePath, "r");
	try { const buf = Buffer.alloc(end - start); fs.readSync(fd, buf, 0, buf.length, start); return buf.toString("utf8"); }
	finally { fs.closeSync(fd); }
}

function killTmuxRun(tmuxSession: string, pidPath: string): void {
	try {
		const pid = Number.parseInt(fs.readFileSync(pidPath, "utf8").trim(), 10);
		if (Number.isInteger(pid) && pid > 0) {
			try { process.kill(pid, "SIGTERM"); } catch { /* gone */ }
			setTimeout(() => { try { process.kill(pid, "SIGKILL"); } catch { /* gone */ } }, 1000).unref();
		}
	} catch { /* no pid */ }
	runTmux(["kill-session", "-t", tmuxSession]);
}

export function killAllTmuxChildren(): void {
	for (const [id, run] of activeTmuxRuns) {
		killTmuxRun(run.tmuxSession, path.join(path.dirname(run.logPath), "pid"));
		activeTmuxRuns.delete(id);
	}
}

export async function runInTmux(task: ResolvedTask, ctx: RunnerContext = {}): Promise<TaskRunResult> {
	const startedAt = Date.now();
	const sessionFile = task.sessionFile ?? path.join(task.runDir, "session.jsonl");
	const eff: ResolvedTask = { ...task, sessionFile };
	const tmuxSession = `pi-sub-${task.runId.replace(/[^a-zA-Z0-9_-]/g, "").slice(0, 18)}`;
	const parser = createLineParser(task.model);
	const failEarly = (status: TaskRunResult["status"], error: string) => {
		fs.mkdirSync(task.runDir, { recursive: true });
		const res = buildResult(eff, parser.acc, startedAt, { status, exitCode: null, error, tmuxSession });
		writeRunMetadata(eff, res);
		return res;
	};
	if (ctx.signal?.aborted) return failEarly("aborted", "Aborted before starting");
	if (!isTmuxAvailable()) return failEarly("failed", "tmux is not installed or not available on PATH");

	const invocation = prepareRun(eff);
	const pidPath = path.join(task.runDir, "pid");
	const exitPath = path.join(task.runDir, "exitcode");
	const scriptPath = path.join(task.runDir, "run.sh");
	const cmd = [invocation.command, ...invocation.args].map(shQuote).join(" ");
	fs.writeFileSync(scriptPath, [
		"#!/bin/sh", "export PI_SUBAGENT_CHILD=1",
		`: >> ${shQuote(task.transcriptPath)}; : >> ${shQuote(task.stderrPath)}`,
		`${cmd} >> ${shQuote(task.transcriptPath)} 2>> ${shQuote(task.stderrPath)} &`,
		`child=$!; printf '%s\\n' "$child" > ${shQuote(pidPath)}`,
		`tail -n +1 -f ${shQuote(task.transcriptPath)} & tailer=$!`,
		'trap \'kill -TERM "$child" 2>/dev/null || true; kill "$tailer" 2>/dev/null || true\' INT TERM HUP',
		'wait "$child"; code=$?; kill "$tailer" 2>/dev/null || true',
		`printf '%s\\n' "$code" > ${shQuote(`${exitPath}.tmp`)} && mv ${shQuote(`${exitPath}.tmp`)} ${shQuote(exitPath)}`,
		'exit "$code"',
	].join("\n") + "\n", { encoding: "utf8", mode: 0o700 });

	const envArgs = [
		...Object.entries(process.env).filter(([k, v]) => v && !SKIP_ENV.has(k) && !v.includes("\0")).flatMap(([k, v]) => ["-e", `${k}=${v}`]),
		"-e", "PI_SUBAGENT_CHILD=1",
	];
	const launch = runTmux(["new-session", "-d", "-s", tmuxSession, "-c", task.cwd, ...envArgs, "/bin/sh", scriptPath]);
	if (launch.status !== 0) return failEarly("failed", `Failed to start tmux session: ${(launch.stderr || launch.stdout).trim()}`);

	activeTmuxRuns.set(task.runId, { runId: task.runId, tmuxSession, label: task.label, cwd: task.cwd, startedAt, sessionFile, logPath: task.transcriptPath });
	let offset = 0, lastActivityAt = Date.now(), wasAborted = false, timedOut = false, sessionMissing = false, exitCode: number | null = null, ticks = 0;

	const drain = (): boolean => {
		try {
			const size = fs.statSync(task.transcriptPath).size;
			if (size <= offset) return false;
			const chunk = readRange(task.transcriptPath, offset, size);
			offset = size;
			lastActivityAt = Date.now();
			return parser.push(chunk);
		} catch { return false; }
	};
	const readExitCode = () => {
		const n = Number.parseInt(fs.readFileSync(exitPath, "utf8").trim(), 10);
		return Number.isNaN(n) ? 1 : n;
	};

	ctx.onUpdate?.(buildResult(eff, parser.acc, startedAt, { status: "running", exitCode: null, tmuxSession }));

	await new Promise<void>((resolve) => {
		let settled = false;
		let timer: ReturnType<typeof setTimeout> | undefined;
		const done = () => { if (!settled) { settled = true; if (timer) clearTimeout(timer); ctx.signal?.removeEventListener("abort", onAbort); resolve(); } };
		const onAbort = () => { wasAborted = true; killTmuxRun(tmuxSession, pidPath); done(); };
		if (ctx.signal) { if (ctx.signal.aborted) return onAbort(); ctx.signal.addEventListener("abort", onAbort, { once: true }); }
		const poll = () => {
			if (settled) return;
			if (drain()) ctx.onUpdate?.(buildResult(eff, parser.acc, startedAt, { status: "running", exitCode: null, tmuxSession }));
			if (fs.existsSync(exitPath)) { drain(); exitCode = readExitCode(); return done(); }
			if (Date.now() - lastActivityAt >= task.inactivityTimeoutSec * 1000) { timedOut = true; killTmuxRun(tmuxSession, pidPath); return done(); }
			if (++ticks % 5 === 0 && runTmux(["has-session", "-t", tmuxSession]).status !== 0) {
				drain();
				if (fs.existsSync(exitPath)) exitCode = readExitCode();
				else sessionMissing = true;
				return done();
			}
			timer = setTimeout(poll, POLL_MS);
		};
		timer = setTimeout(poll, POLL_MS);
	});

	activeTmuxRuns.delete(task.runId);
	drain();
	parser.flush();
	if (!parser.acc.finalResponse && fs.existsSync(sessionFile)) {
		try { for (const line of fs.readFileSync(sessionFile, "utf8").split("\n")) parser.consume(line); } catch { /* ignore */ }
	}
	let stderrTail = "";
	try { const sz = fs.statSync(task.stderrPath).size; if (sz > 0) stderrTail = readRange(task.stderrPath, Math.max(0, sz - STDERR_TAIL), sz); } catch { /* ignore */ }

	const { status, error } = classifyOutcome({
		timedOut, wasAborted, timeoutSec: task.inactivityTimeoutSec, code: exitCode,
		missingMsg: sessionMissing ? `tmux session ${tmuxSession} ended before reporting an exit code` : undefined,
		stderrTail, acc: parser.acc,
	});
	const result = buildResult(eff, parser.acc, startedAt, { status, exitCode, error, tmuxSession });
	writeRunMetadata(eff, result);
	return result;
}
