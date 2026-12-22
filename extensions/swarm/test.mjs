import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import test from 'node:test';
import {
  clampTools, extractMentions, normalizeHandle, parseSwarmCommandArgs,
  READ_ONLY_TOOLS, registerSwarm, runSwarm,
} from './core.ts';

const tmpRoot = mkdtempSync(join(tmpdir(), 'pi-swarm-test-'));
test.after(() => rmSync(tmpRoot, { recursive: true, force: true }));

function pushAssistant(s, text, extra = {}) {
  s.messages.push({
    role: 'assistant', content: text ? [{ type: 'text', text }] : [],
    stopReason: 'stop', provider: 'mock', model: 'mock-m', usage: { input: 10, output: 5, totalTokens: 15 }, ...extra,
  });
}

function harness(behavior, { cwd } = {}) {
  const created = [];
  const usage = [];
  const widgets = new Map();
  const statuses = [];
  let servicesDisposed = 0;
  const deps = {
    async createServices() {
      return {
        modelRuntime: {}, settingsManager: {},
        makeResourceLoader: (prompt) => ({ prompt }),
        dispose: async () => { servicesDisposed++; },
      };
    },
    async createSession(opts) {
      const s = {
        opts, sys: opts.resourceLoader.prompt, messages: [], prompts: [], disposed: false, aborts: 0,
        async prompt(text, o) { this.prompts.push({ text, o }); await behavior(this, text); },
        async abort() { this.aborts++; this.abortedFlag = true; },
        dispose() { this.disposed = true; },
      };
      created.push(s);
      return s;
    },
    resolveModel: (_ctx, _mr, spec) => spec ? { model: { id: spec } } : { model: { id: 'parent-model' } },
  };
  const ctx = {
    cwd: cwd ?? tmpRoot, hasUI: true, thinkingLevel: 'medium',
    model: { id: 'parent-model', provider: 'mock' }, modelRegistry: {},
    ui: { setStatus: (k, v) => statuses.push([k, v]), setWidget: (k, v) => widgets.set(k, v), notify() {}, theme: undefined },
  };
  const pi = { appendUsage: (u) => usage.push(u), getSettings: () => ({}) };
  return { deps, ctx, pi, created, usage, widgets, statuses, servicesDisposedCount: () => servicesDisposed };
}

function findRole(h, handle) {
  return h.created.find((s) => s.sys.includes(`Your handle is @${handle}.`));
}

test('tool clamping and @mention hygiene', () => {
  assert.deepEqual(clampTools(), [...READ_ONLY_TOOLS]);
  assert.deepEqual(clampTools(['read', 'edit', 'bash', 'grep']), ['read', 'grep']);
  assert.deepEqual(clampTools(['bash', 'write']), ['read']);
  assert.equal(normalizeHandle('@BDFL'), 'bdfl');
  assert.equal(normalizeHandle('bad handle!'), undefined);
  const known = new Map([['physics', 'physics'], ['cpp', 'cpp']]);
  assert.deepEqual(extractMentions('Contact a@physics.com or JSDoc @param, cc @CPP and @physics. @stranger', known), ['@cpp', '@physics']);
});

test('review preset runs 2 bounded rounds on reused sessions + 1 zero-tool synthesis', async () => {
  const h = harness(async (s, text) => {
    if (s.sys.includes('synthesize')) { pushAssistant(s, '# Swarm 分级审查共识\n\n## 模拟答辩题\n1. 题'); return; }
    pushAssistant(s, text.includes('Cross-review') ? 'NO_OBJECTION' : 'Initial finding at src/a.cpp:12; asking @bdfl');
  });
  const res = await runSwarm({ preset: 'review' }, h.ctx, h.deps, { pi: h.pi });
  assert.equal(res.roundsRun, 2);
  assert.equal(res.earlyStop, false); // round 2 was the scheduled last round
  assert.match(res.report, /Swarm 分级审查共识/);
  assert.equal(h.created.length, 4); // 3 reused worker sessions + 1 synthesis session
  for (const s of h.created.slice(0, 3)) {
    assert.equal(s.prompts.length, 2);
    assert.deepEqual(s.opts.tools, [...READ_ONLY_TOOLS]);
    assert.equal(s.disposed, true);
  }
  const synth = h.created[3];
  assert.deepEqual(synth.opts.tools, []);
  assert.equal(synth.opts.noTools, 'all');
  assert.equal(synth.disposed, true);
  assert.equal(h.servicesDisposedCount(), 1);
  assert.equal(h.widgets.get('swarm'), undefined);
  assert.ok(readFileSync(join(res.boardDir, 'board.jsonl'), 'utf8').trim().split('\n').length >= 7);

  // maxRounds=3 with NO_OBJECTION in round 2 skips round 3 -> earlyStop=true.
  const h3 = harness(async (s, text) => {
    if (s.opts.noTools === 'all') { pushAssistant(s, 'R'); return; }
    pushAssistant(s, text.includes('Cross-review') ? 'NO_OBJECTION' : 'initial');
  });
  const r3 = await runSwarm({ preset: 'review', maxRounds: 3 }, h3.ctx, h3.deps, { pi: h3.pi });
  assert.equal(r3.earlyStop, true);
  assert.equal(r3.roundsRun, 2);
});

test('hard cap maxRounds at 4 and clamp custom role tools', async () => {
  const h = harness(async (s) => {
    if (s.opts.noTools === 'all') { pushAssistant(s, 'FINAL REPORT'); return; }
    const me = s.sys.match(/Your handle is @(\w+)\./)[1];
    const other = me === 'alpha' ? '@beta' : '@alpha';
    pushAssistant(s, `cross-exam by ${me}: challenging ${other}`);
  });
  const res = await runSwarm({
    preset: 'custom', maxRounds: 99,
    roles: [
      { handle: 'alpha', prompt: 'role a', tools: ['bash', 'grep', 'write'] },
      { handle: 'beta', prompt: 'role b', tools: ['bash'] },
    ],
  }, h.ctx, h.deps, { pi: h.pi });
  assert.equal(res.roundsRun, 4);
  assert.equal(res.earlyStop, false);
  assert.deepEqual(findRole(h, 'alpha').opts.tools, ['grep']);
  assert.deepEqual(findRole(h, 'beta').opts.tools, ['read']);
  assert.equal(findRole(h, 'alpha').prompts.length, 4);
  assert.equal(findRole(h, 'alpha').prompts[0].o.expandPromptTemplates, false);
});

test('round >=3 wakes only @mentioned non-self roles; errors never recycle prior text or wake self', async () => {
  const h = harness(async (s, text) => {
    if (s.opts.noTools === 'all') { pushAssistant(s, 'REPORT'); return; }
    const m = text.match(/Cross-review round (\d+)/);
    const round = m ? Number(m[1]) : 1;
    if (round === 1) { pushAssistant(s, `init ${s.sys.match(/Your handle is (@\w+)\./)[1]}`); return; }
    if (round === 2) {
      if (s.sys.includes('Your handle is @alpha.')) { pushAssistant(s, 'As @alpha I retract; asking @beta to verify src/x.ts:4'); return; }
      if (s.sys.includes('Your handle is @beta.')) { pushAssistant(s, '', { stopReason: 'error', errorMessage: 'HTTP 429' }); return; }
      pushAssistant(s, 'NO_OBJECTION');
      return;
    }
    pushAssistant(s, 'beta follow-up');
  });
  const res = await runSwarm({ preset: 'custom', maxRounds: 3, roles: [
    { handle: 'alpha', prompt: 'a' }, { handle: 'beta', prompt: 'b' }, { handle: 'gamma', prompt: 'c' },
  ] }, h.ctx, h.deps, { pi: h.pi });
  assert.equal(findRole(h, 'alpha').prompts.length, 2, 'self-mention "@alpha" must not wake alpha in round 3');
  assert.equal(findRole(h, 'gamma').prompts.length, 2, 'gamma not mentioned in round 2');
  assert.equal(findRole(h, 'beta').prompts.length, 3, 'beta was mentioned by alpha in round 2');
  assert.ok(res.errors.some((e) => e.includes('HTTP 429')));
  const entries = readFileSync(join(res.boardDir, 'board.jsonl'), 'utf8').trim().split('\n').map((l) => JSON.parse(l));
  const betaR2 = entries.find((e) => e.round === 2 && e.from === '@beta');
  assert.equal(betaR2.failed, true);
  assert.ok(!betaR2.text.includes('init @beta'), 'must not reuse round 1 text on round 2 error');
});

test('single-role custom swarm skips peer debate; multi-turn usage reported once per assistant message', async () => {
  const h = harness(async (s) => {
    if (s.opts.noTools === 'all') { pushAssistant(s, 'R'); return; }
    pushAssistant(s, '', { stopReason: 'toolUse' });
    pushAssistant(s, 'findings');
  });
  await runSwarm({ preset: 'custom', roles: [{ handle: 'solo', prompt: 'only' }] }, h.ctx, h.deps, { pi: h.pi });
  // Round 1 has 2 assistant messages (toolUse + final), synthesis has 1 -> 3 usage records.
  assert.equal(h.usage.length, 3);
  assert.equal(findRole(h, 'solo').prompts.length, 1);
});

test('external abort aborts active workers, skips synthesis, and cleans up once', async () => {
  let inFlight = 0;
  const h = harness(async (s) => {
    if (s.opts.noTools === 'all') throw new Error('synthesis must not run after abort');
    inFlight++;
    await new Promise((resolve) => {
      const check = setInterval(() => { if (s.abortedFlag) { clearInterval(check); resolve(); } }, 5);
    });
    inFlight--;
    pushAssistant(s, '', { stopReason: 'aborted' });
  });
  const controller = new AbortController();
  const p = runSwarm({ preset: 'review' }, h.ctx, h.deps, { pi: h.pi, signal: controller.signal });
  setTimeout(() => controller.abort(), 30);
  const res = await p;
  assert.equal(res.aborted, true);
  assert.equal(inFlight, 0);
  assert.equal(res.roundsRun, 0);
  assert.ok(h.created.every((s) => s.disposed));
  assert.equal(h.created.some((s) => s.opts.noTools === 'all'), false);
  assert.equal(h.servicesDisposedCount(), 1);
});

function mockHostDeps(overrides = {}) {
  return {
    createServices: async () => ({ modelRuntime: {}, settingsManager: {}, makeResourceLoader: (p) => ({ prompt: p }), dispose: async () => {} }),
    createSession: async (opts) => {
      const s = {
        messages: [], sys: opts.resourceLoader.prompt,
        async prompt() { pushAssistant(s, opts.noTools === 'all' ? 'TOOL REPORT' : 'solo finding'); },
        async abort() {}, dispose() {},
      };
      return s;
    },
    resolveModel: () => ({ model: { id: 'm', provider: 'mock' } }),
    ...overrides,
  };
}

function mockPi() {
  const tools = new Map(), commands = new Map(), events = new Map();
  const sent = [], usage = [];
  const pi = {
    on: (k, fn) => events.set(k, fn),
    registerTool: (t) => tools.set(t.name, t),
    registerCommand: (k, c) => commands.set(k, c),
    sendMessage: (m, o) => sent.push({ m, o }),
    appendUsage: (u) => usage.push(u),
    getSettings: () => ({}),
  };
  return { pi, tools, commands, events, sent, usage };
}

function mockCtx(mode = 'tui', notices = []) {
  return {
    cwd: tmpRoot, hasUI: true, mode, modelRegistry: {}, model: {}, thinkingLevel: 'medium',
    ui: { notify: (msg, kind) => notices.push({ msg, kind }), setWidget() {}, setStatus() {} },
  };
}

test('registerSwarm tool records usage, throws isError on invalid input, and runs command cleanly', async () => {
  const { pi, tools, commands, sent, usage } = mockPi();
  registerSwarm(pi, mockHostDeps());
  const notices = [];
  const ctx = mockCtx('tui', notices);

  await assert.rejects(() => tools.get('swarm').execute('t1', { preset: 'recon' }, undefined, undefined, ctx));
  await assert.rejects(() => tools.get('swarm').execute('tx', { preset: 'custom' }, undefined, undefined, ctx));
  assert.ok(parseSwarmCommandArgs('recon').error);

  const ok = await tools.get('swarm').execute('t0', { preset: 'custom', maxRounds: 1, roles: [{ handle: 'solo', prompt: 'x' }] }, undefined, undefined, ctx);
  assert.match(ok.content[0].text, /TOOL REPORT/);
  assert.ok(usage.length >= 2, 'appendUsage must be wired from registerSwarm');

  // Non-TUI command awaits and posts report via sendMessage with triggerTurn: false.
  await commands.get('swarm').handler('review extensions/swarm', mockCtx('rpc', notices));
  assert.equal(sent.length, 1);
  assert.equal(sent[0].o.triggerTurn, false);
});

test('TUI detached command aborts via /swarm abort and never touches stale ctx after shutdown', async () => {
  const { pi, commands, events, sent } = mockPi();
  const deps = mockHostDeps({
    createSession: async () => {
      const s = {
        messages: [], aborted: false, _release: undefined,
        async prompt() {
          await new Promise((r) => { this._release = r; });
          if (this.aborted) pushAssistant(s, '', { stopReason: 'aborted' }); else pushAssistant(s, 'late');
        },
        async abort() { this.aborted = true; this._release?.(); },
        dispose() {},
      };
      return s;
    },
  });
  registerSwarm(pi, deps);
  const notices = [];
  const ctx = mockCtx('tui', notices);
  await commands.get('swarm').handler('review extensions/swarm', ctx);
  assert.ok(notices.some((n) => n.msg.includes('started in background')));
  await new Promise((r) => setTimeout(r, 20));
  await commands.get('swarm').handler('abort', ctx);
  await new Promise((r) => setTimeout(r, 30));
  assert.equal(sent.length, 0, 'aborted run posts no report card');

  // Now start again and shut down while mid-flight.
  await commands.get('swarm').handler('review extensions/swarm', ctx);
  await new Promise((r) => setTimeout(r, 20));
  await events.get('session_shutdown')({}, ctx);
  await new Promise((r) => setTimeout(r, 20));
  assert.equal(sent.length, 0, 'no stale pi.sendMessage after session_shutdown');
});
