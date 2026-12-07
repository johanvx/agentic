import assert from 'node:assert/strict';
import test from 'node:test';
import { existsSync, readFileSync } from 'node:fs';
import outputDiscipline, { OFF_NOTE, SECTION_NAME } from './index.ts';

// Drive the registered Pi callbacks. No provider, session file, or subprocess is needed.
function host(options, initiallyOff = false, exec) {
  const events = new Map();
  const commands = new Map();
  const branch = [];
  const notices = [];
  const widgets = [];
  const ctx = {
    hasUI: true, isIdle: () => true, sessionManager: { getBranch: () => branch },
    ui: { setStatus() {}, setWidget: (_, lines) => widgets.push(lines), notify: text => notices.push(text) },
  };
  outputDiscipline({
    on: (key, fn) => events.set(key, fn), registerCommand: (key, cmd) => commands.set(key, cmd),
    exec, registerFlag() {}, getFlag: () => initiallyOff,
    appendEntry: (customType, data) => branch.push({ type: 'custom', customType, data }),
  }, options);
  const emit = (key, event = {}) => events.get(key)(event, ctx);
  return {
    branch, notices, widgets, emit, command: args => commands.get('discipline').handler(args, ctx),
    project: messages => emit('context_with_system', { messages }),
    section: async () => {
      const sections = { project: 'preserve this' };
      await emit('before_agent_start', { systemPromptOptions: { sections } });
      assert.equal(sections.project, 'preserve this');
      return sections[SECTION_NAME];
    },
  };
}

const system = { role: 'system', content: 'host policy', toolsAdded: [], timestamp: 0 };
const user = { role: 'user', content: [{ type: 'text', text: 'Review only' }], timestamp: 1 };
const done = { role: 'custom', customType: 'worker:done', content: 'result', timestamp: 2 };

test('a fresh input gets a request-local reminder without altering its content or host tools', async () => {
  const h = host();
  await h.emit('session_start');
  assert.match(await h.section(), /review alone does not authorize edits/);
  assert.match(await h.section(), /25 words maximum/);
  const original = Object.freeze([system, user]);
  const { messages } = h.project(original);
  assert.deepEqual(messages.slice(0, -1), original);
  assert.equal(messages.at(-1).display, false);
  assert.equal(h.project(messages), undefined);
  assert.equal(h.project([...original, { role: 'assistant' }, { role: 'toolResult' }]), undefined);
  assert.deepEqual(h.branch, []);
});

test('only a declared completion reaches the parent reminder', () => {
  const h = host({ completedResultTypes: ['worker:done'] });
  const { messages } = h.project([system, done]);
  assert.equal(messages[1], done);
  assert.match(messages[2].content, /reported result/);
  assert.equal(h.project([system, { ...done, customType: 'worker:progress' }]), undefined);
  assert.equal(host().project([system, done]), undefined);
});

test('worker and independent roles never receive parent completion instructions', async () => {
  for (const role of ['worker', 'independent']) {
    const h = host({ role, completedResultTypes: ['worker:done'] });
    assert.doesNotMatch(await h.section(), /Delegate only/);
    assert.equal(h.project([system, done]), undefined);
    if (role === 'worker') assert.match(h.project([system, user]).messages.at(-1).content, /parent/);
  }
});

test('reminders switch independently and both settings follow the active branch', async () => {
  const h = host({}, true);
  await h.emit('session_start');
  assert.equal(await h.section(), OFF_NOTE);
  await h.command('on');
  await h.command('steer off');
  assert.notEqual(await h.section(), OFF_NOTE);
  assert.equal(h.project([system, user]), undefined);
  await h.command('off');
  await h.command('steer on');
  assert.equal(h.project([system, user]), undefined);
  h.branch.splice(2);
  await h.emit('session_tree');
  assert.notEqual(await h.section(), OFF_NOTE);
  assert.equal(h.project([system, user]), undefined);
  h.branch.length = 0;
  await h.emit('session_tree');
  assert.equal(await h.section(), OFF_NOTE);
});

test('legacy entries, whole-message toggles and the advisory check still work', async () => {
  const h = host();
  h.branch.push({ type: 'custom', customType: 'output-discipline', data: { off: true } });
  await h.emit('session_start');
  await h.emit('input', { source: 'interactive', text: 'Explain 当前会话恢复使用输出规范' });
  await h.emit('input', { source: 'extension', text: 'turn on output discipline for this session' });
  assert.equal(await h.section(), OFF_NOTE);
  await h.command('check');
  assert.match(h.notices.at(-1), /no assistant text/);
  await h.emit('input', { source: 'interactive', text: '当前会话恢复使用输出规范。' });
  assert.ok(h.project([system, user]));
  await h.emit('input', { source: 'rpc', text: 'Turn off output discipline for this session!' });
  assert.equal(await h.section(), OFF_NOTE);
});

const reply = { type: 'message', message: { role: 'assistant', content: '分析结果；记录数据。' } };

test('check handles the Windows alias, displays findings, and removes the private file', async () => {
  const commands = [];
  let file;
  const h = host({}, false, async (command, args) => {
    commands.push(command);
    file = args.at(-1);
    assert.equal(readFileSync(file, 'utf8').trim(), reply.message.content);
    if (process.platform === 'win32' && command === 'python3') return {code: 9009, stderr: '', stdout: ''};
    assert.deepEqual(args.slice(-5, -2), ['-I', '-X', 'utf8']);
    if (command === 'uv') assert.ok(args.includes('--no-python-downloads') && args.includes('--offline'));
    return {code: 0, stdout: `${file}:1: ZHSEMI: 分析结果`, stderr: `${file}: 1 blocking`};
  });
  h.branch.push(reply);
  await h.command('check');
  assert.deepEqual(commands, process.platform === 'win32' ? ['python3', 'uv'] : ['python3']);
  assert.equal(h.widgets.at(-1)[1], 'reply:1: ZHSEMI: 分析结果');
  assert.equal(existsSync(file), false);
});

test('a checker error retains its diagnostic and does not trigger a second launch', async () => {
  const commands = [];
  const h = host({}, false, async command => {
    commands.push(command);
    return {code: 2, stdout: '', stderr: 'cannot read reply'};
  });
  h.branch.push(reply);
  await h.command('check');
  assert.deepEqual(commands, ['python3']);
  assert.match(h.notices.at(-1), /check failed: cannot read reply/);
});
