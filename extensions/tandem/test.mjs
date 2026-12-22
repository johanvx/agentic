import assert from 'node:assert/strict';
import test from 'node:test';
import tandem, { parseCommand } from './index.ts';

function host({ idle = true, confirmResult = true, gitStat = '', gitStatus = '' } = {}) {
  const events = new Map();
  const commands = new Map();
  const branch = [];
  const notices = [];
  const statuses = [];
  const widgets = new Map();
  const confirms = [];
  const execCalls = [];
  let idleNow = idle;
  const ctx = {
    cwd: '/repo', hasUI: true,
    isIdle: () => idleNow,
    sessionManager: { getBranch: () => branch },
    ui: {
      setStatus: (k, v) => statuses.push([k, v]),
      setWidget: (k, v) => widgets.set(k, v),
      notify: (msg, kind) => notices.push({ msg, kind }),
      confirm: async (title, body) => { confirms.push({ title, body }); return typeof confirmResult === 'function' ? confirmResult(title, body) : confirmResult; },
    },
  };
  tandem({
    on: (key, fn) => events.set(key, fn),
    registerCommand: (key, cmd) => commands.set(key, cmd),
    appendEntry: (customType, data) => branch.push({ type: 'custom', customType, data }),
    exec: async (cmd, args) => {
      execCalls.push([cmd, ...args]);
      return cmd === 'git' && args[1] === '--stat' ? { code: 0, stdout: gitStat, stderr: '' } : { code: 0, stdout: gitStatus, stderr: '' };
    },
  });
  const emit = (key, event = {}) => events.get(key)?.(event, ctx);
  const tool = (toolName, input, extra = {}) => events.get('tool_call')({ toolName, input, ...extra }, ctx);
  return {
    branch, notices, statuses, widgets, confirms, execCalls, ctx, emit, tool,
    setIdle: (v) => { idleNow = v; },
    command: (args) => commands.get('tandem').handler(args, ctx),
    section: async () => {
      const sections = { keep: 'me' };
      await emit('before_agent_start', { systemPromptOptions: { sections } });
      assert.equal(sections.keep, 'me');
      return sections.tandem;
    },
    input: (text, source = 'interactive') => emit('input', { text, source }),
  };
}

const writeEv = (path = 'src/a.cpp', content = 'x\n'.repeat(10)) => toolArgs('write', { path, content });
const toolArgs = (toolName, input) => ({ toolName, input });

test('starts off by default and persists/restores mode on branch and tree', async () => {
  const h = host();
  await h.emit('session_start');
  assert.equal(await h.tool('write', { path: 'a.cpp', content: 'ok' }), undefined);
  await h.command('explore');
  assert.equal(h.branch.at(-1).customType, 'tandem-state');
  assert.equal(h.branch.at(-1).data.mode, 'explore');
  assert.ok(h.statuses.some(([k, v]) => k === 'tandem' && v === 'tandem:explore'));

  // Simulate a fresh runtime restoring from branch.
  const h2 = host();
  h2.branch.push(...h.branch);
  await h2.emit('session_start');
  assert.match(await h2.section(), /LOCK explore/);
  assert.ok((await h2.tool('write', { path: 'a.cpp', content: 'x' })).block);

  // Branch switch away from the explore entry restores off.
  h2.branch.length = 0;
  await h2.emit('session_tree');
  assert.equal(await h2.section(), undefined);
});

test('explore blocks write/edit and non-readonly subagent, confirms bash writes, fails closed without UI', async () => {
  const h = host();
  await h.command('explore');
  assert.ok((await h.tool('write', { path: 'src/a.cpp', content: 'hi' })).block);
  assert.ok((await h.tool('edit', { path: 'a.cpp', edits: [{ oldText: 'a', newText: 'b' }] })).block);
  assert.ok((await h.tool('bash', { command: 'git diff' })) === undefined);
  assert.equal(h.confirms.length, 0);

  // Destructive/write bash forms must all trigger confirm in explore mode.
  const before = h.confirms.length;
  for (const cmd of ['git checkout -- src/a.cpp', 'rm file.txt', 'echo err 2>err.log', 'echo ok 1>out.txt']) {
    await h.tool('bash', { command: cmd });
  }
  assert.equal(h.confirms.length, before + 4);
  assert.equal(await h.tool('bash', { command: 'git diff 2>/dev/null | cat' }), undefined);

  const cBefore = h.confirms.length;
  const bashBlocked = await h.tool('bash', { command: 'echo hi > out.txt' });
  assert.equal(bashBlocked, undefined);
  assert.equal(h.confirms.length, cBefore + 1);

  for (const input of [
    { prompt: 'check' },
    { prompt: 'check', tools: 'read,bash' },
    { agent: 'scout', prompt: 'check' },
    { tasks: [{ prompt: 'ok', tools: 'read,ls' }, { prompt: 'bad' }] },
    { prompt: 'mod', tools: '+read' },
    { tools: 'read,grep', tasks: [{ prompt: 'inherits top-level tools in tandem but NOT in subagent' }] },
  ]) {
    assert.ok((await h.tool('subagent', input)).block, JSON.stringify(input));
  }
  assert.equal(await h.tool('subagent', { tasks: [{ prompt: 'ok', tools: 'read, grep, ls' }] }), undefined);

  // codemode nested write triggers tool_call with toolName write and parentToolCallId.
  assert.ok((await h.tool('write', { path: 'x.ts', content: 'y' }, { parentToolCallId: 'cm1' })).block);

  h.ctx.hasUI = false;
  assert.ok((await h.tool('bash', { command: 'rm -rf build' })).block);
});

test('header lock allows default and custom globs inside workspace only', async () => {
  const h = host();
  await h.command('header');
  assert.equal(await h.tool('write', { path: 'foo.h', content: 'int x;' }), undefined);
  assert.equal(await h.tool('write', { path: 'include/a/b.hpp', content: 'int x;' }), undefined);
  assert.ok((await h.tool('write', { path: 'src/a.cpp', content: 'int x;' })).block);
  assert.ok((await h.tool('write', { path: '../outside.h', content: 'int x;' })).block);

  await h.command('header *.idl,*.h');
  assert.equal(await h.tool('write', { path: 'contracts/api.idl', content: 'x' }), undefined);
  assert.equal(await h.tool('write', { path: 'root.h', content: 'x' }), undefined);
  assert.ok((await h.tool('write', { path: 'include/a/b.hpp', content: 'x' })).block);
  await h.command('header ./include/*.h');
  assert.equal(await h.tool('write', { path: 'include/a.h', content: 'x' }), undefined);
  assert.ok((await h.tool('write', { path: '..foo.h', content: 'x' })).block);
  await h.command('header ..foo.h');
  assert.equal(await h.tool('write', { path: '..foo.h', content: 'x' }), undefined);
});

test('code mode fuses cumulative slice lines, confirms once, allows current call only on approve', async () => {
  let approve = false;
  const h = host({ confirmResult: () => approve });
  await h.command('code 20');
  assert.equal(await h.tool('write', { path: 'a.cpp', content: 'l\n'.repeat(12) }), undefined);
  // 12 + 9 = 21 > 20 -> confirm denied, counter unchanged, terminate unset
  const denied = await h.tool('edit', { path: 'a.cpp', edits: [{ oldText: '1\n', newText: 'l\n'.repeat(9) }] });
  assert.equal(denied.block, true);
  assert.equal(denied.terminate, undefined);
  assert.match(denied.reason, /maxLines=20/);
  assert.equal(h.confirms.length, 1);

  // Next 8-line write still fits under 20 because denied call was not added.
  assert.equal(await h.tool('write', { path: 'a.cpp', content: 'l\n'.repeat(8) }), undefined);
  // Now sliceUsed = 20. Confirm approve allows one 15-line write.
  approve = true;
  assert.equal(await h.tool('write', { path: 'b.cpp', content: 'l\n'.repeat(15) }), undefined);
  assert.equal(h.confirms.length, 2);

  // New agent run resets slice counter.
  await h.emit('agent_start');
  assert.equal(await h.tool('write', { path: 'c.cpp', content: 'l\n'.repeat(19) }), undefined);

  // Unknown/malformed shapes fail closed in code mode instead of counting 0 lines.
  assert.ok((await h.tool('edit', { path: 'a.cpp' })).block);
  assert.ok((await h.tool('write', { path: 'a.cpp' })).block);

  // Non-UI environment fails closed on exceeding cap.
  h.ctx.hasUI = false;
  assert.ok((await h.tool('write', { path: 'd.cpp', content: 'l\n'.repeat(5) })).block);
});

test('concurrent codemode slice calls serialize confirm and counter updates', async () => {
  let openDialogs = 0, maxOpen = 0, calls = 0;
  const h = host({
    confirmResult: async () => {
      calls++;
      openDialogs++;
      maxOpen = Math.max(maxOpen, openDialogs);
      await new Promise((r) => setTimeout(r, 10));
      openDialogs--;
      return true;
    },
  });
  await h.command('code 10');
  const results = await Promise.all([
    h.tool('write', { path: 'a', content: 'x\n'.repeat(8) }),
    h.tool('write', { path: 'b', content: 'x\n'.repeat(8) }),
    h.tool('write', { path: 'c', content: 'x\n'.repeat(8) }),
  ]);
  assert.ok(results.every((r) => r === undefined));
  assert.equal(maxOpen, 1);
  assert.equal(calls, 2);
});

test('agent_end refreshes diff widget even when ctx.isIdle() is false, clears on clean or off', async () => {
  const stat = ' src/a.cpp | 10 +++++-----\n 1 file changed, 5 insertions(+), 5 deletions(-)\n';
  const h = host({ gitStat: stat, gitStatus: ' M src/a.cpp\n?? new.h\n' });
  await h.command('explore');
  h.setIdle(false);
  await h.emit('agent_end');
  await new Promise((r) => setTimeout(r, 120));
  const w = h.widgets.get('tandem-diff');
  assert.ok(Array.isArray(w));
  assert.match(w.at(-1), /5 insertions.*1 untracked/);
  await h.command('off');
  assert.equal(h.widgets.get('tandem-diff'), undefined);
});

test('tandem: input triggers respect source, bare switches, task transforms and comment markers', async () => {
  const h = host();
  await h.input('tandem: explore', 'extension');
  assert.equal(await h.tool('write', { path: 'a.cpp', content: 'x' }), undefined);

  assert.deepEqual(await h.input('tandem: explore'), { action: 'handled' });
  assert.ok((await h.tool('write', { path: 'a.cpp', content: 'x' })).block);
  const sec = await h.section();
  assert.match(sec, /@\?\?\?/);
  assert.match(sec, /@!!!/);
  assert.doesNotMatch(sec, /\/\/ \?\?\?/);

  assert.deepEqual(await h.input('tandem: explain this module'), { action: 'transform', text: 'explain this module' });
  assert.match(await h.section(), /LOCK explore/);
  await h.input('tandem: code 120');
  assert.match(await h.section(), /max 120 lines/);
  assert.deepEqual(await h.input('tandem: code write the parser'), { action: 'transform', text: 'write the parser' });
  assert.match(await h.section(), /max 120 lines/);
  const entryCount = h.branch.length;
  assert.deepEqual(await h.input('tandem: status'), { action: 'handled' });
  assert.equal(h.branch.length, entryCount);
  assert.deepEqual(await h.input('tandem: code -5'), { action: 'handled' });
  assert.match(await h.section(), /LOCK code/);
  assert.deepEqual(await h.input('tandem: off do X'), { action: 'transform', text: 'do X' });
  assert.equal(await h.section(), undefined);
  await h.input('tandem: explore');
  assert.deepEqual(await h.input('tandem: off'), { action: 'handled' });
  assert.equal(await h.section(), undefined);
});

test('parseCommand validates arguments and supports status passthrough', () => {
  const base = { mode: 'off', maxLines: 250, headerGlobs: ['**/*.h'] };
  assert.ok(parseCommand('code abc', base).error);
  assert.ok(parseCommand('code -5', base).error);
  assert.equal(parseCommand('status', { ...base, mode: 'code' }).state.mode, 'code');
});
