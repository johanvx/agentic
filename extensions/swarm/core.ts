/**
 * Swarm orchestration: shared read-only board, @mention routing, bounded debate,
 * and a single synthesis pass. Pure TS orchestration; runtime SDK values come from
 * ./index.ts via SwarmDeps so `node --test` needs no node_modules.
 */
import { appendFileSync, mkdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";
import {
	crossReviewPrompt, presetRoles, roundOnePrompt, SWARM_TOOL_PARAMETERS, synthesisPrompt,
	workerSystemPrompt, type RoleSpec,
} from "./presets.ts";

export type { RoleSpec } from "./presets.ts";
export const READ_ONLY_TOOLS = ["read", "grep", "find", "ls"] as const;
export const DEFAULT_MAX_ROUNDS = 2;
export const MAX_ROUNDS = 4;
const WIDGET_KEY = "swarm";
const STATUS_KEY = "swarm";
const USAGE = "Usage: /swarm review [focus] | /swarm recon <topic> | /swarm abort";

export interface BoardMessage {
	id: number;
	round: number;
	from: string; // "@handle" or "@user"
	to: string[]; // non-self "@handle" mentions, or ["@all"] for broadcast
	text: string;
	failed?: boolean;
}

export interface SessionLike {
	prompt(text: string, options?: { expandPromptTemplates?: boolean }): Promise<void>;
	messages: ReadonlyArray<Record<string, unknown>>;
	abort(): Promise<void>;
	dispose(): void;
}

export interface SwarmServices {
	modelRuntime: any;
	settingsManager: unknown;
	makeResourceLoader(systemPrompt: string): unknown;
	dispose(): Promise<void>;
}

export interface SwarmDeps {
	createServices(signal: AbortSignal | undefined, parentRegistry: unknown, baseSettings?: unknown): Promise<SwarmServices>;
	createSession(opts: {
		cwd: string; model: unknown; thinkingLevel?: string; tools: string[]; noTools?: "all" | "builtin";
		modelRuntime: unknown; settingsManager: unknown; resourceLoader: unknown;
	}): Promise<SessionLike>;
	resolveModel(ctx: ExtensionContext, modelRuntime: any, modelSpec: string | undefined, fallbackModel?: unknown): { model?: unknown; error?: string };
}

export interface RunSwarmInput {
	preset: "review" | "recon" | "custom";
	topic?: string;
	maxRounds?: number;
	model?: string;
	thinkingLevel?: string;
	roles?: Array<Partial<RoleSpec> & { handle: string; prompt: string }>;
}

export interface RunSwarmResult {
	report: string;
	boardDir: string;
	roundsRun: number;
	earlyStop: boolean;
	aborted: boolean;
	errors: string[];
}

export function clampTools(tools?: string[]): string[] {
	if (!tools) return [...READ_ONLY_TOOLS];
	const effective = READ_ONLY_TOOLS.filter((t) => tools.includes(t));
	return effective.length > 0 ? effective : ["read"];
}

export function normalizeHandle(raw: string): string | undefined {
	const h = raw.replace(/^@/, "").trim().toLowerCase();
	return /^[a-z][\w-]*$/.test(h) ? h : undefined;
}

/** Extract canonical mentions of known handles only (ignores emails and JSDoc @param). */
export function extractMentions(text: string, knownHandles: ReadonlyMap<string, string>): string[] {
	const found = new Set<string>();
	const re = /(?:^|[^\w])@([a-zA-Z][\w-]*)/g;
	let m: RegExpExecArray | null;
	while ((m = re.exec(text)) !== null) {
		const canonical = knownHandles.get(m[1].toLowerCase());
		if (canonical) found.add(`@${canonical}`);
	}
	return [...found];
}

function isNoObjection(text: string): boolean {
	return text.trim().replace(/^["'`]|["'`]$/g, "").trim().toUpperCase() === "NO_OBJECTION";
}

function clip(text: string, max = 6000): string {
	return text.length <= max ? text : `${text.slice(0, max)}\n...[truncated ${text.length - max} chars]`;
}

/** session.prompt() resolves on provider errors/aborts; inspect only new messages in this run. */
async function promptDelta(session: SessionLike, text: string): Promise<{ text: string; messages: Record<string, unknown>[]; error?: string }> {
	const start = session.messages.length;
	await session.prompt(text, { expandPromptTemplates: false });
	const delta = session.messages.slice(start);
	const assistants = delta.filter((m) => m.role === "assistant");
	const last = assistants.at(-1);
	if (!last) return { text: "", messages: delta, error: "no assistant message produced" };
	if (last.stopReason === "error" || last.stopReason === "aborted") {
		return { text: "", messages: delta, error: `stopReason=${last.stopReason}: ${String(last.errorMessage ?? "")}` };
	}
	const parts = Array.isArray(last.content) ? last.content as Array<Record<string, unknown>> : [];
	const out = parts.filter((b) => b.type === "text" && typeof b.text === "string").map((b) => String(b.text)).join("\n").trim();
	return { text: out, messages: delta };
}

async function abortThenDispose(sessions: Iterable<SessionLike>, abortActiveOnly: Set<SessionLike>, pendingAborts: Promise<unknown>[], disposedSet: Set<SessionLike>): Promise<void> {
	const active = [...abortActiveOnly].map((s) => s.abort().catch(() => undefined));
	await Promise.allSettled([...active, ...pendingAborts]);
	for (const s of new Set(sessions)) {
		if (disposedSet.has(s)) continue;
		disposedSet.add(s);
		try { s.dispose(); } catch { /* already disposed */ }
	}
}

export async function runSwarm(
	rawInput: RunSwarmInput,
	ctx: ExtensionContext,
	deps: SwarmDeps,
	extras: { pi: ExtensionAPI; signal?: AbortSignal; isAlive?: () => boolean; onUpdate?: (text: string) => void },
): Promise<RunSwarmResult> {
	const preset = rawInput.preset;
	const topic = (rawInput.topic ?? "").trim();
	if (preset === "recon" && !topic) throw new Error("swarm recon requires a non-empty topic (e.g. /swarm recon extensions/tandem).");
	if (preset === "custom" && !rawInput.roles?.length) throw new Error('preset "custom" requires a non-empty roles array.');

	// Snapshot every ctx getter we need up front: ExtensionContext getters throw after session replacement.
	const cwd = ctx.cwd;
	const parentModel = ctx.model;
	const parentThinking = ctx.thinkingLevel;
	const parentRegistry = ctx.modelRegistry;
	const maxRounds = Math.min(MAX_ROUNDS, Math.max(1, Math.floor(rawInput.maxRounds ?? DEFAULT_MAX_ROUNDS) || DEFAULT_MAX_ROUNDS));
	const roles: RoleSpec[] = rawInput.roles
		? rawInput.roles.map((r) => {
			const handle = normalizeHandle(r.handle);
			if (!handle || !r.prompt?.trim()) throw new Error(`Invalid custom role handle/prompt: ${r.handle}`);
			return { ...r, handle };
		})
		: presetRoles(preset);
	const unique = new Map<string, string>();
	for (const r of roles) {
		if (unique.has(r.handle)) throw new Error(`Duplicate role handle: @${r.handle}`);
		unique.set(r.handle, r.handle);
	}
	if (roles.length === 0) throw new Error("Swarm needs at least one role.");

	const { pi } = extras;
	const alive = () => extras.isAlive ? extras.isAlive() : true;
	let baseSettings: unknown;
	try { baseSettings = pi.getSettings?.(); } catch { /* ignore */ }

	const runController = new AbortController();
	const onParentAbort = () => runController.abort();
	extras.signal?.addEventListener("abort", onParentAbort, { once: true });
	if (extras.signal?.aborted) runController.abort();

	const runId = `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`;
	const relBoard = join("tmp", "swarm", runId);
	const boardDir = join(cwd, relBoard);
	try { mkdirSync(boardDir, { recursive: true }); } catch { /* board still works in memory */ }

	const board: BoardMessage[] = [];
	const errors: string[] = [];
	const statuses = new Map<string, "working" | "waiting" | "done">(roles.map((r) => [r.handle, "waiting"]));
	const lastReplies = new Map<string, string>();
	const sessions = new Map<string, SessionLike>();
	const allSessions = new Set<SessionLike>();
	const inFlight = new Set<SessionLike>();
	const pendingAborts: Promise<unknown>[] = [];
	const disposedSet = new Set<SessionLike>();
	let services: SwarmServices | undefined;

	const pushBoard = (round: number, from: string, to: string[], text: string, failed = false): BoardMessage => {
		const msg: BoardMessage = { id: board.length + 1, round, from, to, text, ...(failed ? { failed: true } : {}) };
		board.push(msg);
		try { appendFileSync(join(boardDir, "board.jsonl"), JSON.stringify(msg) + "\n"); } catch { /* ignore */ }
		return msg;
	};
	pushBoard(0, "@user", ["@all"], preset === "recon" ? `recon topic: ${topic}` : `review scope/focus: ${topic || "core changed files or module in workspace"}`);

	function renderUi(roundLabel: string): void {
		if (!alive()) return;
		try {
			if (!ctx.hasUI) return;
			ctx.ui.setStatus(STATUS_KEY, `swarm:${preset} ${roundLabel}`);
			const theme = ctx.ui.theme;
			const color = (st: string) => st === "working" ? "warning" : st === "done" ? "success" : "muted";
			const lines = [
				`Swarm ${preset} — ${roundLabel}`,
				...roles.map((r) => {
					const st = statuses.get(r.handle) ?? "waiting";
					const label = `${`@${r.handle}`.padEnd(11)} ${st}`;
					return theme ? theme.fg(color(st), label) : label;
				}),
			];
			ctx.ui.setWidget(WIDGET_KEY, lines);
		} catch { /* stale ctx */ }
	}

	const onAbort = () => { for (const s of inFlight) pendingAborts.push(s.abort().catch(() => undefined)); };
	runController.signal.addEventListener("abort", onAbort);

	const recordUsage = (msgs: Record<string, unknown>[], note: string) => {
		if (!alive()) return;
		for (const m of msgs) {
			if (m.role !== "assistant" || !m.usage) continue;
			try { pi.appendUsage({ kind: "swarm", provider: String(m.provider), model: String(m.model), usage: m.usage as never, note }); } catch { /* shut down */ }
		}
	};

	let roundsRun = 0;
	let earlyStop = false;
	try {
		services = await deps.createServices(runController.signal, parentRegistry, baseSettings);
		if (runController.signal.aborted) return finishAborted();
		const knownList = roles.map((r) => `@${r.handle}`).join(", ");

		const ensureWorkerSession = async (role: RoleSpec): Promise<SessionLike> => {
			const existing = sessions.get(role.handle);
			if (existing) return existing;
			const rm = deps.resolveModel(ctx, services!.modelRuntime, role.model ?? rawInput.model, parentModel);
			if (rm.error || !rm.model) throw new Error(rm.error ?? "no model resolved");
			const s = await deps.createSession({
				cwd: role.cwd ? resolve(cwd, role.cwd) : cwd,
				model: rm.model, thinkingLevel: role.thinkingLevel ?? rawInput.thinkingLevel ?? parentThinking,
				tools: clampTools(role.tools), modelRuntime: services!.modelRuntime, settingsManager: services!.settingsManager,
				resourceLoader: services!.makeResourceLoader(workerSystemPrompt(role, knownList)),
			});
			allSessions.add(s);
			if (runController.signal.aborted) {
				// Aborted while creating: abort immediately and do not start a prompt.
				await s.abort().catch(() => undefined);
			}
			sessions.set(role.handle, s);
			return s;
		};

		const execWorkerRound = async (role: RoleSpec, round: number, promptText: string): Promise<{ text: string; failed: boolean }> => {
			if (runController.signal.aborted) return { text: "", failed: true };
			statuses.set(role.handle, "working");
			renderUi(`r${round}/${maxRounds}`);
			let session: SessionLike | undefined;
			try {
				session = await ensureWorkerSession(role);
				if (runController.signal.aborted) return { text: "", failed: true };
				inFlight.add(session);
				const res = await promptDelta(session, promptText);
				recordUsage(res.messages, `@${role.handle} r${round}`);
				if (res.error) {
					errors.push(`@${role.handle} r${round}: ${res.error}`);
					return { text: res.error, failed: true };
				}
				return { text: res.text || "(no text reply)", failed: false };
			} catch (err) {
				const msg = err instanceof Error ? err.message : String(err);
				errors.push(`@${role.handle} r${round}: ${msg}`);
				return { text: msg, failed: true };
			} finally {
				if (session) inFlight.delete(session);
				statuses.set(role.handle, round >= maxRounds || runController.signal.aborted ? "done" : "waiting");
				renderUi(`r${round}/${maxRounds}`);
				if (alive()) { try { extras.onUpdate?.(`Swarm ${preset}: @${role.handle} finished round ${round}/${maxRounds}`); } catch { /* ignore */ } }
			}
		};

		function finishAborted(): RunSwarmResult {
			return { report: `Swarm ${preset} aborted after ${roundsRun} completed round(s). Partial transcript: ${relBoard}/board.jsonl.`, boardDir, roundsRun, earlyStop, aborted: true, errors };
		}

		// Round 1: parallel initial pass for all roles.
		renderUi(`r1/${maxRounds}`);
		const r1 = await Promise.all(roles.map((role) => execWorkerRound(role, 1, roundOnePrompt(preset, topic, cwd, knownList, role.handle))));
		if (!runController.signal.aborted) {
			roles.forEach((r, i) => {
				const mentions = r1[i].failed ? [] : extractMentions(r1[i].text, unique).filter((m) => m !== `@${r.handle}`);
				lastReplies.set(r.handle, r1[i].text);
				pushBoard(1, `@${r.handle}`, mentions.length ? mentions : ["@all"], r1[i].failed ? `[Round 1 failed: ${r1[i].text}]` : r1[i].text, r1[i].failed);
			});
			roundsRun = 1;
			if (r1.every((x) => x.failed)) throw new Error(`All swarm roles failed in round 1: ${errors.join("; ")}`);
		} else return finishAborted();

		// Rounds 2..maxRounds: round 2 cross-examines all peers; rounds >= 3 wake @mentioned roles.
		for (let round = 2; round <= maxRounds && roles.length > 1 && !runController.signal.aborted; round++) {
			const prevMessages = board.filter((m) => m.round === round - 1);
			const validPrev = prevMessages.filter((m) => !m.failed);
			if (validPrev.length > 0 && validPrev.every((m) => isNoObjection(m.text))) {
				earlyStop = true;
				break;
			}
			const mentionsByTarget = new Map<string, BoardMessage[]>();
			for (const m of prevMessages) {
				if (m.failed) continue;
				for (const mention of extractMentions(m.text, unique)) {
					if (mention === m.from) continue; // self-mentions never schedule another turn
					const list = mentionsByTarget.get(mention) ?? [];
					list.push(m);
					mentionsByTarget.set(mention, list);
				}
			}
			const awake = round === 2 ? roles : roles.filter((r) => mentionsByTarget.has(`@${r.handle}`));
			if (awake.length === 0) { earlyStop = true; break; }

			const results = await Promise.all(awake.map((role) => {
				const direct = (mentionsByTarget.get(`@${role.handle}`) ?? [])
					.map((m) => `- From ${m.from}: ${clip(m.text, 2000)}`).join("\n") || "(none)";
				const peers = roles.filter((r) => r.handle !== role.handle)
					.map((r) => `### @${r.handle} (latest)\n${clip(lastReplies.get(r.handle) ?? "(no output)", 4000)}`).join("\n\n");
				return execWorkerRound(role, round, crossReviewPrompt({ round, maxRounds, task: board[0].text, self: role.handle, direct, peers }));
			}));
			if (!runController.signal.aborted) {
				awake.forEach((r, i) => {
					const mentions = results[i].failed ? [] : extractMentions(results[i].text, unique).filter((m) => m !== `@${r.handle}`);
					if (!results[i].failed) lastReplies.set(r.handle, results[i].text);
					pushBoard(round, `@${r.handle}`, mentions.length ? mentions : ["@all"], results[i].failed ? `[Round ${round} failed: ${results[i].text}]` : results[i].text, results[i].failed);
				});
				roundsRun = round;
			}
		}
		if (runController.signal.aborted) return finishAborted();

		for (const r of roles) statuses.set(r.handle, "done");
		renderUi("synthesis");

		// Final synthesis pass with zero tools.
		const thread = board.slice(1).filter((m) => !m.failed).map((m) => `### Round ${m.round} — ${m.from}\n${clip(m.text, 8000)}`).join("\n\n");
		const rm = deps.resolveModel(ctx, services.modelRuntime, rawInput.model, parentModel);
		if (rm.error || !rm.model) throw new Error(rm.error ?? "No model available for synthesis.");
		const synthSession = await deps.createSession({
			cwd, model: rm.model, thinkingLevel: rawInput.thinkingLevel ?? parentThinking,
			tools: [], noTools: "all", modelRuntime: services.modelRuntime, settingsManager: services.settingsManager,
			resourceLoader: services.makeResourceLoader(synthesisPrompt(preset)),
		});
		allSessions.add(synthSession);
		let report = "";
		try {
			if (runController.signal.aborted) return finishAborted();
			inFlight.add(synthSession);
			const res = await promptDelta(synthSession, `Original task: ${board[0].text}\n\nBoard transcript:\n${thread}\n\nProduce the final report now.`);
			recordUsage(res.messages, "synthesis");
			if (res.error) {
				if (runController.signal.aborted) return finishAborted();
				throw new Error(`Synthesis failed: ${res.error}`);
			}
			report = res.text;
		} finally {
			inFlight.delete(synthSession);
		}

		const full = `${report}\n\n---\n_swarm ${preset}: ${roundsRun}/${maxRounds} rounds${earlyStop ? " (early stop)" : ""}, board: \`${relBoard}/board.jsonl\`${errors.length ? ` · ${errors.length} role warning(s)` : ""}_`;
		try { writeFileSync(join(boardDir, "report.md"), full + "\n"); } catch { /* ignore */ }
		return { report: full, boardDir, roundsRun, earlyStop, aborted: false, errors };
	} finally {
		runController.signal.removeEventListener("abort", onAbort);
		extras.signal?.removeEventListener("abort", onParentAbort);
		await abortThenDispose(allSessions, inFlight, pendingAborts, disposedSet);
		if (services) { try { await services.dispose(); } catch { /* ignore */ } }
		if (alive()) {
			try { if (ctx.hasUI) { ctx.ui.setWidget(WIDGET_KEY, undefined); ctx.ui.setStatus(STATUS_KEY, undefined); } } catch { /* stale ctx */ }
		}
	}
}

export function parseSwarmCommandArgs(args: string): { input?: RunSwarmInput; abort?: boolean; error?: string } {
	const text = args.trim();
	if (text.toLowerCase() === "abort") return { abort: true };
	if (!text) return { error: USAGE };
	const m = /^(review|recon)(?:\s+([\s\S]+))?$/i.exec(text);
	if (!m) return { error: USAGE };
	const preset = m[1].toLowerCase() as "review" | "recon";
	const topic = (m[2] ?? "").trim();
	if (preset === "recon" && !topic) return { error: "Usage: /swarm recon <topic> (topic is required)" };
	return { input: { preset, topic: topic || undefined } };
}

/** Register the `swarm` tool and `/swarm` command on an extension API. */
export function registerSwarm(pi: ExtensionAPI, deps: SwarmDeps): void {
	let hostDisposed = false;
	let sessionGen = 0;
	let activeRun: { controller: AbortController; label: string; done: Promise<unknown> } | undefined;
	const clearUi = (ctx: ExtensionContext, ok: () => boolean) => {
		if (!ok()) return;
		try { if (ctx.hasUI) { ctx.ui.setWidget(WIDGET_KEY, undefined); ctx.ui.setStatus(STATUS_KEY, undefined); } } catch { /* stale ctx */ }
	};
	const safeNotify = (ctx: ExtensionContext, ok: () => boolean, msg: string, kind: "info" | "warning" | "error" = "info") => {
		if (!ok()) return;
		try { if (ctx.hasUI) ctx.ui.notify(msg, kind); } catch { /* stale ctx */ }
	};

	const runAndReport = (input: RunSwarmInput, ctx: ExtensionContext, label: string, externalSignal?: AbortSignal, onUpdate?: (text: string) => void): Promise<RunSwarmResult> => {
		const controller = new AbortController();
		const myGen = sessionGen;
		const ok = () => !hostDisposed && myGen === sessionGen;
		const forwardAbort = () => controller.abort();
		externalSignal?.addEventListener("abort", forwardAbort, { once: true });
		if (externalSignal?.aborted) controller.abort();
		const done = runSwarm(input, ctx, deps, {
			pi, signal: controller.signal, isAlive: ok, onUpdate,
		});
		const tracked = done.finally(() => {
			externalSignal?.removeEventListener("abort", forwardAbort);
			if (activeRun?.done === tracked) activeRun = undefined;
			clearUi(ctx, ok);
		});
		activeRun = { controller, label, done: tracked };
		return tracked;
	};

	pi.registerTool({
		name: "swarm",
		label: "Swarm",
		promptSnippet: "Run a read-only multi-role review or code reconnaissance swarm with cross-examination and consensus synthesis.",
		promptGuidelines: [
			"Use `swarm` only when the user asks for a swarm review/recon or multi-reviewer cross-examination; it makes several paid model calls.",
			"Use `swarm` with preset review for consensus-graded findings and defense questions, or preset recon with a topic for a file/line call-chain map.",
		],
		description: "Run read-only in-process reviewer sessions (tools clamped to read/grep/find/ls) sharing a message board with @mention routing, bounded debate rounds (default 2, max 4), and a synthesis pass producing a consensus-graded report or reading map.",
		parameters: SWARM_TOOL_PARAMETERS as never,
		async execute(_toolCallId, rawParams, signal, onUpdate, ctx) {
			const params = rawParams as unknown as RunSwarmInput;
			if (activeRun) throw new Error(`A swarm run is already active (${activeRun.label}). Wait or run /swarm abort first.`);
			if (params.preset === "recon" && !params.topic?.trim()) throw new Error("swarm preset recon requires a non-empty topic parameter.");
			const result = await runAndReport(params, ctx, `${params.preset}: ${params.topic ?? "default"}`, signal,
				(text) => onUpdate?.({ content: [{ type: "text", text }], details: { progress: text } }));
			return {
				content: [{ type: "text", text: result.report }],
				details: { preset: params.preset, roundsRun: result.roundsRun, earlyStop: result.earlyStop, aborted: result.aborted, errors: result.errors, boardDir: result.boardDir },
			};
		},
	});

	pi.registerCommand("swarm", {
		description: "Run a read-only review or recon swarm: /swarm review [focus] | /swarm recon <topic> | /swarm abort",
		getArgumentCompletions: (prefix) => {
			const values = ["review", "recon", "abort"];
			const matches = values.filter((v) => v.startsWith(prefix.trim().toLowerCase()));
			return matches.length > 0 ? matches.map((v) => ({ value: v, label: v })) : null;
		},
		handler: async (args, ctx) => {
			const parsed = parseSwarmCommandArgs(args);
			if (parsed.abort) {
				if (activeRun) { activeRun.controller.abort(); ctx.ui.notify(`Aborting swarm (${activeRun.label})...`, "warning"); }
				else ctx.ui.notify("No swarm run is currently active.");
				return;
			}
			if (parsed.error || !parsed.input) { ctx.ui.notify(parsed.error ?? USAGE, "warning"); return; }
			if (activeRun) { ctx.ui.notify(`Swarm already running (${activeRun.label}). Use /swarm abort to cancel it first.`, "warning"); return; }
			const input = parsed.input;
			const label = `${input.preset}: ${input.topic ?? "default"}`;
			const mode = ctx.mode;
			const runGen = sessionGen;
			const ok = () => !hostDisposed && runGen === sessionGen;
			const execute = async () => {
				try {
					const result = await runAndReport(input, ctx, label);
					if (!ok()) return;
					if (!result.aborted) {
						// Append immediately to chat and session context without triggering an LLM turn.
						try { pi.sendMessage({ customType: "swarm-report", content: result.report, display: true }, { triggerTurn: false }); } catch { return; }
						if (mode === "print") process.stdout.write(result.report + "\n");
					}
					safeNotify(ctx, ok, `Swarm ${input.preset} ${result.aborted ? "aborted" : `finished (${result.roundsRun} rounds${result.earlyStop ? ", early stop" : ""})`}. Board: ${result.boardDir}`);
				} catch (err) {
					safeNotify(ctx, ok, `Swarm failed: ${err instanceof Error ? err.message : String(err)}`, "error");
					clearUi(ctx, ok);
				}
			};
			if (mode === "tui") {
				// Return immediately so the TUI stays interactive and `/swarm abort` can run.
				ctx.ui.notify(`Swarm ${label} started in background (max ${DEFAULT_MAX_ROUNDS} rounds). Use /swarm abort to cancel.`);
				void execute();
				return;
			}
			await execute();
		},
	});

	pi.on("session_start", () => {
		// A session switch (/new, /resume) can reuse this closure; abort the old session's run
		// and bump the generation so its late results never write into the new session.
		sessionGen++;
		activeRun?.controller.abort();
	});

	pi.on("session_shutdown", async (_event, ctx) => {
		hostDisposed = true;
		sessionGen++;
		const run = activeRun;
		if (run) {
			run.controller.abort();
			// Pi awaits session_shutdown; give ModelRuntime.dispose() a bounded window to settle OAuth writes.
			let timer: ReturnType<typeof setTimeout> | undefined;
			await Promise.race([
				run.done.catch(() => undefined),
				new Promise((r) => { timer = setTimeout(r, 3000); timer.unref?.(); }),
			]).finally(() => { if (timer) clearTimeout(timer); });
		}
		try { if (ctx.hasUI) { ctx.ui.setWidget(WIDGET_KEY, undefined); ctx.ui.setStatus(STATUS_KEY, undefined); } } catch { /* stale ctx */ }
	});
}
