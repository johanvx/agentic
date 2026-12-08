import { spawn } from "node:child_process";
import * as fs from "node:fs";
import {
	buildResult, classifyOutcome, createLineParser, prepareRun,
	type ResolvedTask, type RunnerContext, type TaskRunResult, writeRunMetadata,
} from "./types.ts";

const STDERR_TAIL = 4096;
const KILL_GRACE_MS = 1500;
const activeGroupPids = new Set<number>();
let hooksInstalled = false;

function signalGroup(pid: number, sig: NodeJS.Signals): void {
	try { process.kill(-pid, sig); } catch { try { process.kill(pid, sig); } catch { /* exited */ } }
}

export function killAllProcessChildren(force = false): void {
	for (const pid of activeGroupPids) {
		signalGroup(pid, force ? "SIGKILL" : "SIGTERM");
		if (!force) setTimeout(() => signalGroup(pid, "SIGKILL"), KILL_GRACE_MS).unref();
	}
	activeGroupPids.clear();
}

function ensureExitHooks(): void {
	if (hooksInstalled) return;
	hooksInstalled = true;
	process.on("exit", () => killAllProcessChildren(true));
	for (const sig of ["SIGINT", "SIGTERM"] as const) {
		const handler = () => {
			if (activeGroupPids.size === 0) return;
			killAllProcessChildren(false);
			if (process.listenerCount(sig) === 1) { process.off(sig, handler); process.kill(process.pid, sig); }
		};
		process.on(sig, handler);
	}
}

const closeStream = (s: fs.WriteStream) => new Promise<void>((res) => {
	if (s.writableFinished) return res();
	s.once("finish", res); s.once("error", res); s.end();
});

export async function runInProcess(task: ResolvedTask, ctx: RunnerContext = {}): Promise<TaskRunResult> {
	const startedAt = Date.now();
	const parser = createLineParser(task.model);
	if (ctx.signal?.aborted) {
		fs.mkdirSync(task.runDir, { recursive: true });
		const res = buildResult(task, parser.acc, startedAt, { status: "aborted", exitCode: null, error: "Aborted before starting" });
		writeRunMetadata(task, res);
		return res;
	}

	const invocation = prepareRun(task);
	const transcriptStream = fs.createWriteStream(task.transcriptPath, { flags: "w" });
	const stderrStream = fs.createWriteStream(task.stderrPath, { flags: "w" });
	let stderrTail = "", wasAborted = false, timedOut = false, spawnError: Error | undefined, lastEmit = 0;

	const emit = (force = false) => {
		const now = Date.now();
		if (!ctx.onUpdate || (!force && now - lastEmit < 150)) return;
		lastEmit = now;
		ctx.onUpdate(buildResult(task, parser.acc, startedAt, { status: "running", exitCode: null }));
	};

	ensureExitHooks();
	emit(true);

	const outcome = await new Promise<{ code: number | null; signal: NodeJS.Signals | null }>((resolve) => {
		let settled = false, exited = false;
		let watchdog: ReturnType<typeof setTimeout> | undefined;
		let killTimer: ReturnType<typeof setTimeout> | undefined;
		let pid: number | undefined;

		const killGroup = () => {
			if (!pid) return;
			signalGroup(pid, "SIGTERM");
			if (!killTimer) { killTimer = setTimeout(() => { if (pid) signalGroup(pid, "SIGKILL"); }, KILL_GRACE_MS); killTimer.unref(); }
		};
		const resetWatchdog = () => {
			if (watchdog) clearTimeout(watchdog);
			watchdog = setTimeout(() => { if (!settled && !exited) { timedOut = true; killGroup(); } }, task.inactivityTimeoutSec * 1000);
			watchdog.unref();
		};
		const onAbort = () => { if (!settled) { wasAborted = true; killGroup(); } };
		const finish = (code: number | null, signal: NodeJS.Signals | null) => {
			if (settled) return;
			settled = true;
			if (watchdog) clearTimeout(watchdog);
			if (killTimer) clearTimeout(killTimer);
			ctx.signal?.removeEventListener("abort", onAbort);
			if (pid) { if (wasAborted || timedOut) signalGroup(pid, "SIGKILL"); activeGroupPids.delete(pid); }
			resolve({ code, signal });
		};

		let proc: ReturnType<typeof spawn>;
		try {
			proc = spawn(invocation.command, invocation.args, {
				cwd: task.cwd, detached: true, shell: false, stdio: ["ignore", "pipe", "pipe"],
				env: { ...process.env, PI_SUBAGENT_CHILD: "1" },
			});
		} catch (err) {
			spawnError = err instanceof Error ? err : new Error(String(err));
			return finish(null, null);
		}

		pid = proc.pid;
		if (pid) activeGroupPids.add(pid);
		resetWatchdog();

		proc.stdout?.on("data", (chunk: Buffer) => {
			resetWatchdog();
			transcriptStream.write(chunk);
			if (parser.push(chunk.toString("utf8"))) emit();
		});
		proc.stderr?.on("data", (chunk: Buffer) => {
			stderrStream.write(chunk);
			stderrTail = (stderrTail + chunk.toString("utf8")).slice(-STDERR_TAIL);
		});
		proc.on("exit", () => { exited = true; });
		proc.on("close", (code, sig) => { parser.flush(); finish(code, sig); });
		proc.on("error", (err) => { spawnError = err; finish(null, null); });

		if (ctx.signal) ctx.signal.aborted ? onAbort() : ctx.signal.addEventListener("abort", onAbort, { once: true });
	});

	await Promise.all([closeStream(transcriptStream), closeStream(stderrStream)]);
	const { status, error } = classifyOutcome({
		timedOut, wasAborted, timeoutSec: task.inactivityTimeoutSec, code: outcome.code,
		signal: outcome.signal, spawnError, stderrTail, acc: parser.acc,
	});
	const result = buildResult(task, parser.acc, startedAt, { status, exitCode: outcome.code, signal: outcome.signal ?? undefined, error });
	writeRunMetadata(task, result);
	return result;
}
