import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import * as fs from "node:fs";
import { createRequire, registerHooks } from "node:module";
import * as os from "node:os";
import * as path from "node:path";
import test from "node:test";
import { pathToFileURL } from "node:url";
import { getTmuxAttachCommand, isTmuxAvailable, listActiveTmuxRuns } from "./runner-tmux.ts";

// Pi supplies this peer at runtime. Node's ESM resolver ignores NODE_PATH,
// so standalone tests also look it up through the local Pi installation.
const require = createRequire(import.meta.url);
const tuiUrl = pathToFileURL(require.resolve("@earendil-works/pi-tui")).href;
const { visibleWidth } = await import(tuiUrl);
const hooks = registerHooks({
	resolve(id, context, next) {
		if (id === "@earendil-works/pi-tui") return { shortCircuit: true, url: tuiUrl };
		return next(id, context);
	},
});
const { default: subagentExtension } = await import("./index.ts");
hooks.deregister();

function createFakePi(dir) {
	const binPath = path.join(dir, "fake-pi");
	const script = `#!/usr/bin/env node
const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");

const args = process.argv.slice(2);
const ddIdx = args.indexOf("--");
const flagArgs = ddIdx === -1 ? args : args.slice(0, ddIdx);
const posArgs = ddIdx === -1 ? [] : args.slice(ddIdx + 1);
const prompt = posArgs[posArgs.length - 1] || "";

function getFlag(name) {
	const i = flagArgs.indexOf(name);
	return i !== -1 && i + 1 < flagArgs.length ? flagArgs[i + 1] : undefined;
}

function emitAssistant(text, extra = {}) {
	const msg = {
		role: "assistant",
		content: [{ type: "text", text }],
		model: getFlag("--model") || "mock/model",
		stopReason: extra.stopReason || "stop",
		usage: { input: 100, output: 50, cacheRead: 0, cacheWrite: 0, totalTokens: 150, cost: { total: 0.001 } },
		...extra,
	};
	process.stdout.write(JSON.stringify({ type: "message_end", message: msg }) + "\\n");
}

let spec = {};
try { spec = JSON.parse(prompt); } catch { spec = { mode: "echo", text: prompt }; }

const sessionFile = getFlag("--session");
let historyCount = 0;
if (sessionFile) {
	fs.mkdirSync(path.dirname(sessionFile), { recursive: true });
	if (fs.existsSync(sessionFile)) {
		historyCount = fs.readFileSync(sessionFile, "utf8").split("\\n").filter(Boolean).length;
	}
	fs.appendFileSync(sessionFile, JSON.stringify({
		type: "message",
		message: { role: "user", content: prompt },
	}) + "\\n");
}

const promptFile = getFlag("--append-system-prompt");
const systemPrompt = promptFile && fs.existsSync(promptFile) ? fs.readFileSync(promptFile, "utf8") : undefined;

async function main() {
	if (spec.mode === "concurrency") {
		const logFile = spec.logFile;
		const id = spec.id;
		fs.appendFileSync(logFile, "enter:" + id + "\\n");
		await new Promise((r) => setTimeout(r, spec.delayMs || 250));
		fs.appendFileSync(logFile, "exit:" + id + "\\n");
		emitAssistant("done:" + id);
		return;
	}
	if (spec.mode === "large") {
		const chunk = "A".repeat(1024) + "\\n";
		const bigText = chunk.repeat(spec.kb || 240);
		for (let i = 0; i < (spec.stderrKb || 140); i++) {
			process.stderr.write("E".repeat(1023) + "\\n");
		}
		emitAssistant(bigText);
		return;
	}
	if (spec.mode === "silent") {
		// Write only to stderr periodically to prove stderr does NOT reset stdout inactivity watchdog.
		const iv = setInterval(() => process.stderr.write("stderr-heartbeat\\n"), 300);
		await new Promise((r) => setTimeout(r, 15000));
		clearInterval(iv);
		emitAssistant("should-have-timed-out");
		return;
	}
	if (spec.mode === "stream") {
		const steps = spec.steps || 6;
		const intervalMs = spec.intervalMs || 450;
		for (let i = 0; i < steps; i++) {
			process.stdout.write(JSON.stringify({ type: "tool_execution_start", toolName: "tick-" + i }) + "\\n");
			await new Promise((r) => setTimeout(r, intervalMs));
		}
		emitAssistant("stream-complete:" + steps);
		return;
	}
	if (spec.mode === "spawn_grandchild") {
		const grandchild = spawn(process.execPath, ["-e", "setInterval(() => {}, 1000)"], { stdio: "ignore" });
		fs.writeFileSync(spec.pidFile, JSON.stringify({ childPid: process.pid, grandchildPid: grandchild.pid }));
		process.stdout.write(JSON.stringify({ type: "tool_execution_start", toolName: "waiting" }) + "\\n");
		await new Promise((r) => setTimeout(r, 30000));
		return;
	}
	if (spec.mode === "inspect") {
		const info = {
			childEnv: process.env.PI_SUBAGENT_CHILD,
			model: getFlag("--model"),
			thinking: getFlag("--thinking"),
			tools: getFlag("--tools"),
			noExtensions: flagArgs.includes("--no-extensions"),
			noSession: flagArgs.includes("--no-session"),
			sessionFile,
			historyCount,
			systemPrompt,
			files: posArgs.slice(0, -1),
			cwd: process.cwd(),
		};
		if (sessionFile) {
			fs.appendFileSync(sessionFile, JSON.stringify({
				type: "message",
				message: { role: "assistant", content: [{ type: "text", text: JSON.stringify(info) }] },
			}) + "\\n");
		}
		if (spec.delayMs) await new Promise((r) => setTimeout(r, spec.delayMs));
		emitAssistant(JSON.stringify(info));
		return;
	}
	emitAssistant("echo:" + prompt);
}

main().catch((err) => {
	process.stderr.write(String(err) + "\\n");
	process.exit(1);
});
`;
	fs.writeFileSync(binPath, script, { encoding: "utf8", mode: 0o755 });
	return binPath;
}

function createHost(cwd) {
	const tools = new Map();
	const commands = new Map();
	const events = new Map();
	const notices = [];
	const api = {
		registerTool: (def) => tools.set(def.name, def),
		registerCommand: (name, cmd) => commands.set(name, cmd),
		on: (event, handler) => events.set(event, handler),
	};
	subagentExtension(api);
	const toolCtx = {
		cwd,
		model: undefined,
		thinkingLevel: undefined,
		hasUI: true,
		mode: "tui",
		ui: {
			notify: (msg, kind) => notices.push({ msg, kind }),
			select: async (_title, options) => options[0],
			custom: async (fn) => fn({ stop() {}, start() {}, requestRender() {} }, {}, {}, () => {}),
		},
	};
	return {
		tools,
		commands,
		events,
		notices,
		async runTool(params, signal, onUpdate) {
			const tool = tools.get("subagent");
			assert.ok(tool, "subagent tool should be registered");
			const res = await tool.execute("call-1", params, signal, onUpdate, toolCtx);
			const hook = events.get("tool_result");
			const patch = hook ? hook({ toolName: "subagent", details: res.details }) : undefined;
			return { ...res, isError: Boolean(patch?.isError) };
		},
		async runCommand(args = "") {
			const cmd = commands.get("subagent");
			assert.ok(cmd, "/subagent command should be registered");
			return cmd.handler(args, toolCtx);
		},
	};
}

test("tool rows fit terminal columns during streaming, expansion and resize", () => {
	const tool = createHost(process.cwd()).tools.get("subagent");
	const theme = {
		fg: (_, text) => `\x1b[38;2;151;161;174m${text}\x1b[39m`,
		bold: (text) => `\x1b[1m${text}\x1b[22m`,
	};
	const prompt = "a".repeat(49) + "👩‍💻" + "中文".repeat(60);
	const response = "完成".repeat(46) + "\r\n\t👩‍💻 e\u0301\nline 3\n" + "扩展".repeat(60);
	const task = { label: "检查", status: "running", elapsedMs: 100, usage: {}, finalResponse: response, logPath: "目录/".repeat(50) };
	const single = { details: { mode: "single", results: [task] } };
	const failed = { ...task, status: "failed", error: "错误".repeat(100) };
	const parallel = { details: { mode: "parallel", results: [task, failed] } };
	const rows = [
		tool.renderResult(single, { expanded: false, isPartial: true }, theme),
		tool.renderResult(parallel, { expanded: true, isPartial: false }, theme),
		tool.renderResult({ content: [{ type: "text", text: response }] }, {}, theme),
		tool.renderCall({ prompt }, theme),
		tool.renderCall({ tasks: [{ prompt }, { prompt: "中文".repeat(60) }] }, theme),
	];
	for (const row of rows) {
		for (const width of [164, 91, 40, 11, 3, 2, 1, 0, 240]) {
			for (const line of row.render(width)) {
				assert.ok(visibleWidth(line) <= width, `rendered ${visibleWidth(line)} columns in ${width}`);
				assert.ok(line.isWellFormed(), "must not split surrogate pairs");
				assert.doesNotMatch(line, /[\r\n\t]/);
			}
		}
	}
	assert.ok(rows[0].render(240)[1].includes("完成".repeat(46)));
});

function isPidAlive(pid) {
	try {
		process.kill(pid, 0);
		return true;
	} catch {
		return false;
	}
}

async function waitUntil(pred, timeoutMs = 5000, stepMs = 50) {
	const deadline = Date.now() + timeoutMs;
	while (Date.now() < deadline) {
		if (pred()) return true;
		await new Promise((r) => setTimeout(r, stepMs));
	}
	return pred();
}

function withTestEnv(fn) {
	return async (t) => {
		const root = fs.mkdtempSync(path.join(os.tmpdir(), "pi-subagent-test-"));
		const agentDir = path.join(root, "agent");
		const workDir = path.join(root, "work");
		fs.mkdirSync(agentDir, { recursive: true });
		fs.mkdirSync(workDir, { recursive: true });
		const fakePi = createFakePi(root);

		const prev = {
			PI_CODING_AGENT_DIR: process.env.PI_CODING_AGENT_DIR,
			PI_SUBAGENT_BIN: process.env.PI_SUBAGENT_BIN,
			PI_SUBAGENT_CHILD: process.env.PI_SUBAGENT_CHILD,
			PI_SUBAGENT_TMUX_SOCKET: process.env.PI_SUBAGENT_TMUX_SOCKET,
		};
		process.env.PI_CODING_AGENT_DIR = agentDir;
		process.env.PI_SUBAGENT_BIN = fakePi;
		delete process.env.PI_SUBAGENT_CHILD;

		try {
			await fn(t, { root, agentDir, workDir, fakePi });
		} finally {
			for (const [k, v] of Object.entries(prev)) {
				if (v === undefined) delete process.env[k];
				else process.env[k] = v;
			}
			fs.rmSync(root, { recursive: true, force: true });
		}
	};
}

test("1. parallel execution of 3 tasks respects maxConcurrency and returns aggregated summaries", withTestEnv(async (_t, { root, workDir }) => {
	const logFile = path.join(root, "concurrency.log");
	const host = createHost(workDir);
	const res = await host.runTool({
		maxConcurrency: 2,
		tasks: [
			{ prompt: JSON.stringify({ mode: "concurrency", id: "t1", logFile, delayMs: 250 }) },
			{ prompt: JSON.stringify({ mode: "concurrency", id: "t2", logFile, delayMs: 250 }) },
			{ prompt: JSON.stringify({ mode: "concurrency", id: "t3", logFile, delayMs: 250 }) },
		],
	});

	assert.equal(res.isError, false);
	assert.equal(res.details.mode, "parallel");
	assert.equal(res.details.results.length, 3);
	for (const r of res.details.results) {
		assert.equal(r.status, "completed");
		assert.equal(r.exitCode, 0);
	}
	assert.match(res.content[0].text, /Parallel subagent run: 3\/3 completed/);
	assert.match(res.content[0].text, /done:t1/);
	assert.match(res.content[0].text, /done:t2/);
	assert.match(res.content[0].text, /done:t3/);

	let active = 0;
	let peak = 0;
	for (const line of fs.readFileSync(logFile, "utf8").trim().split("\n")) {
		if (line.startsWith("enter:")) active++;
		else if (line.startsWith("exit:")) active--;
		if (active > peak) peak = active;
	}
	assert.equal(peak, 2, `expected peak concurrency 2, got ${peak}`);
}));

test("2. large output (>200 KB) drains without deadlock, persists full log, and truncates parent result", withTestEnv(async (_t, { workDir }) => {
	const host = createHost(workDir);
	const res = await host.runTool({
		prompt: JSON.stringify({ mode: "large", kb: 240, stderrKb: 140 }),
	});

	assert.equal(res.isError, false);
	const r = res.details.results[0];
	assert.equal(r.status, "completed");
	assert.equal(r.exitCode, 0);
	assert.ok(fs.statSync(r.logPath).size > 200 * 1024, "full transcript on disk should exceed 200 KB");
	assert.ok(fs.statSync(r.stderrPath).size > 100 * 1024, "full stderr on disk should exceed 100 KB");
	assert.ok(fs.existsSync(path.join(path.dirname(r.logPath), "meta.json")), "meta.json should be persisted");

	const returnedText = res.content[0].text;
	assert.ok(Buffer.byteLength(returnedText, "utf8") < 16 * 1024, "returned tool output should be compact/truncated");
	assert.match(returnedText, /\[truncated:/);
	assert.ok(returnedText.includes(r.logPath), "returned output should reference full log path");
}));

test("3. inactivity watchdog kills silent child at 2s but allows actively streaming child past 2s", withTestEnv(async (_t, { workDir }) => {
	const host = createHost(workDir);

	const silentRes = await host.runTool({
		prompt: JSON.stringify({ mode: "silent" }),
		inactivityTimeoutSec: 2,
	});
	assert.equal(silentRes.isError, true);
	assert.equal(silentRes.details.results[0].status, "timeout");
	assert.match(silentRes.details.results[0].error, /Timed out after 2s of stdout inactivity/);
	assert.ok(silentRes.details.results[0].elapsedMs >= 1800 && silentRes.details.results[0].elapsedMs < 6000);

	const streamRes = await host.runTool({
		prompt: JSON.stringify({ mode: "stream", steps: 6, intervalMs: 450 }),
		inactivityTimeoutSec: 2,
	});
	assert.equal(streamRes.isError, false);
	assert.equal(streamRes.details.results[0].status, "completed");
	assert.equal(streamRes.details.results[0].exitCode, 0);
	assert.ok(streamRes.details.results[0].elapsedMs >= 2400, "streaming child should run past 2s timeout");
	assert.match(streamRes.content[0].text, /stream-complete:6/);
}));

test("4. parent AbortSignal terminates child process group with zero orphan processes", withTestEnv(async (_t, { root, workDir }) => {
	const pidFile = path.join(root, "pids.json");
	const host = createHost(workDir);
	const ac = new AbortController();

	const runPromise = host.runTool(
		{ prompt: JSON.stringify({ mode: "spawn_grandchild", pidFile }) },
		ac.signal,
	);

	const wrotePids = await waitUntil(() => fs.existsSync(pidFile), 4000);
	assert.ok(wrotePids, "child should have written pid file");
	const { childPid, grandchildPid } = JSON.parse(fs.readFileSync(pidFile, "utf8"));
	assert.ok(isPidAlive(childPid), "child should be alive before abort");
	assert.ok(isPidAlive(grandchildPid), "grandchild should be alive before abort");

	ac.abort();
	const res = await runPromise;
	assert.equal(res.isError, true);
	assert.equal(res.details.results[0].status, "aborted");

	const allDead = await waitUntil(() => !isPidAlive(childPid) && !isPidAlive(grandchildPid), 3000);
	assert.ok(allDead, `expected zero orphan processes (child=${childPid}, grandchild=${grandchildPid})`);
}));

test("5. named session persistence/resume, agent frontmatter overrides, noExtensions, and recursion guard", withTestEnv(async (_t, { workDir }) => {
	const projectAgents = path.join(workDir, ".pi", "agents");
	fs.mkdirSync(projectAgents, { recursive: true });
	fs.writeFileSync(
		path.join(projectAgents, "reviewer.md"),
		"---\nname: reviewer\ndescription: Read-only code reviewer\nmodel: anthropic/claude-haiku\nthinking: low\ntools: read,grep\n---\nReview code carefully.\n",
	);

	const host = createHost(workDir);

	// Named session turn 1 + turn 2
	const s1 = await host.runTool({ session: "research-alpha", prompt: JSON.stringify({ mode: "inspect" }) });
	const s2 = await host.runTool({ session: "research-alpha", prompt: JSON.stringify({ mode: "inspect" }) });
	const info1 = JSON.parse(s1.details.results[0].finalResponse);
	const info2 = JSON.parse(s2.details.results[0].finalResponse);
	assert.equal(info1.childEnv, "1");
	assert.equal(info1.noSession, false);
	assert.equal(info1.sessionFile, info2.sessionFile, "same logical session name must reuse deterministic session file");
	assert.equal(info1.historyCount, 0);
	assert.ok(info2.historyCount >= 2, "resumed session must contain prior JSONL entries");

	// Ephemeral session when omitted
	const eph = await host.runTool({ prompt: JSON.stringify({ mode: "inspect" }) });
	const ephInfo = JSON.parse(eph.details.results[0].finalResponse);
	assert.equal(ephInfo.noSession, true);

	// Agent frontmatter defaults
	const agDefault = await host.runTool({ agent: "reviewer", prompt: JSON.stringify({ mode: "inspect" }) });
	const agDefaultInfo = JSON.parse(agDefault.details.results[0].finalResponse);
	assert.equal(agDefaultInfo.model, "anthropic/claude-haiku");
	assert.equal(agDefaultInfo.thinking, "low");
	assert.equal(agDefaultInfo.tools, "read,grep");
	assert.equal(agDefaultInfo.systemPrompt, "Review code carefully.");

	// Explicit per-call parameters MUST override agent frontmatter defaults
	const agOverride = await host.runTool({
		agent: "reviewer",
		model: "openai/gpt-5",
		thinking: "high",
		tools: "read,ls",
		noExtensions: true,
		files: ["README.md"],
		prompt: JSON.stringify({ mode: "inspect" }),
	});
	const agOverrideInfo = JSON.parse(agOverride.details.results[0].finalResponse);
	assert.equal(agOverrideInfo.model, "openai/gpt-5");
	assert.equal(agOverrideInfo.thinking, "high");
	assert.equal(agOverrideInfo.tools, "read,ls");
	assert.equal(agOverrideInfo.noExtensions, true);
	assert.deepEqual(agOverrideInfo.files, ["@README.md"]);

	// Bundled skill discovery, promptGuidelines, and subagent_models section in parent vs child
	const parentDiscover = host.events.get("resources_discover");
	assert.ok(parentDiscover, "parent should register resources_discover for bundled skill");
	const discovered = parentDiscover();
	assert.equal(discovered?.skillPaths?.length, 1);
	assert.ok(fs.existsSync(discovered.skillPaths[0]), "discovered SKILL.md must exist on disk");
	assert.ok(host.tools.get("subagent").promptGuidelines?.length >= 2, "tool should include concise promptGuidelines");

	const beforeStart = host.events.get("before_agent_start");
	assert.ok(beforeStart, "parent should register before_agent_start for model visibility");
	const sections = {};
	beforeStart(
		{ systemPromptOptions: { selectedTools: ["read", "subagent"], sections } },
		{
			model: { provider: "anthropic", id: "claude-sonnet-4-5" },
			thinkingLevel: "medium",
			scopedModels: [
				{ model: { provider: "anthropic", id: "claude-sonnet-4-5" }, thinkingLevel: "medium" },
				{ model: { provider: "openai", id: "gpt-5-mini" }, thinkingLevel: "low" },
			],
			modelRegistry: {
				getAvailable: () => [
					{ provider: "anthropic", id: "claude-sonnet-4-5" },
					{ provider: "openai", id: "gpt-5-mini" },
					{ provider: "google", id: "gemini-2.5-pro" },
				],
			},
		},
	);
	assert.match(sections.subagent_models, /Current \(default\): anthropic\/claude-sonnet-4-5 \(thinking: medium\)/);
	assert.match(sections.subagent_models, /Scoped models: anthropic\/claude-sonnet-4-5:medium, openai\/gpt-5-mini:low/);
	assert.match(sections.subagent_models, /Other authenticated models: google\/gemini-2\.5-pro/);
	assert.doesNotMatch(sections.subagent_models, /Other authenticated models:.*openai\/gpt-5-mini/);

	const skippedSections = {};
	beforeStart(
		{ systemPromptOptions: { selectedTools: ["read"], sections: skippedSections } },
		{ model: { provider: "anthropic", id: "claude-sonnet-4-5" }, scopedModels: [], modelRegistry: { getAvailable: () => [] } },
	);
	assert.equal(skippedSections.subagent_models, undefined, "should not inject subagent_models when subagent tool is inactive");

	// PI_SUBAGENT_CHILD=1 strict recursion guard
	process.env.PI_SUBAGENT_CHILD = "1";
	const childTools = [];
	const childCommands = [];
	const childEvents = [];
	subagentExtension({
		registerTool: (def) => childTools.push(def.name),
		registerCommand: (name) => childCommands.push(name),
		on: (event) => childEvents.push(event),
	});
	assert.deepEqual(childTools, [], "subagent tool MUST NOT register when PI_SUBAGENT_CHILD=1");
	assert.deepEqual(childCommands, [], "/subagent command MUST NOT register when PI_SUBAGENT_CHILD=1");
	assert.deepEqual(childEvents, [], "resources_discover and hooks MUST NOT register when PI_SUBAGENT_CHILD=1");
}));

test("6. tmux backend smoke test, attach command selection, and abort cleanup", withTestEnv(async (t, { workDir }) => {
	if (!isTmuxAvailable()) {
		t.skip("tmux not available");
		return;
	}
	const socket = `pi-subagent-test-${process.pid}-${Date.now()}`;
	process.env.PI_SUBAGENT_TMUX_SOCKET = socket;
	const host = createHost(workDir);

	try {
		// Verify switch-client vs attach-session logic
		const prevTmux = process.env.TMUX;
		process.env.TMUX = "/tmp/tmux-1000/default,123,0";
		assert.deepEqual(getTmuxAttachCommand("demo").args.slice(-3), ["switch-client", "-t", "demo"]);
		delete process.env.TMUX;
		assert.deepEqual(getTmuxAttachCommand("demo").args.slice(-3), ["attach-session", "-t", "demo"]);
		if (prevTmux !== undefined) process.env.TMUX = prevTmux;

		// Run a task in tmux backend and verify durable JSONL session + transcript
		const res = await host.runTool({
			backend: "tmux",
			prompt: JSON.stringify({ mode: "inspect", delayMs: 250 }),
		});
		assert.equal(res.isError, false, `tmux run failed: ${res.details.results[0].error}`);
		const r = res.details.results[0];
		assert.equal(r.backend, "tmux");
		assert.equal(r.status, "completed");
		assert.equal(r.exitCode, 0);
		assert.ok(r.tmuxSession?.startsWith("pi-sub-"));
		assert.ok(r.sessionFile && fs.existsSync(r.sessionFile), "durable JSONL session file should exist");
		assert.ok(fs.existsSync(r.logPath), "transcript log should exist");
		const info = JSON.parse(r.finalResponse);
		assert.equal(info.childEnv, "1");
		assert.equal(info.sessionFile, r.sessionFile);

		// Verify live tracking + clean abort cleanup
		const ac = new AbortController();
		const longRun = host.runTool(
			{ backend: "tmux", prompt: JSON.stringify({ mode: "stream", steps: 40, intervalMs: 500 }) },
			ac.signal,
		);
		const seenActive = await waitUntil(() => listActiveTmuxRuns().length === 1, 3000);
		assert.ok(seenActive, "active tmux run should appear in listActiveTmuxRuns()");
		const activeSession = listActiveTmuxRuns()[0].tmuxSession;

		ac.abort();
		const aborted = await longRun;
		assert.equal(aborted.isError, true);
		assert.equal(aborted.details.results[0].status, "aborted");
		assert.equal(listActiveTmuxRuns().length, 0);
		const checkGone = spawnSync("tmux", ["-L", socket, "has-session", "-t", activeSession]);
		assert.notEqual(checkGone.status, 0, "aborted tmux session should be cleaned up");
	} finally {
		spawnSync("tmux", ["-L", socket, "kill-server"]);
	}
}));
