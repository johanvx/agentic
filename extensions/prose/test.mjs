import assert from "node:assert/strict";
import test from "node:test";
import prose, { PROSE_SECTION, parseCommand, restoreState } from "./index.ts";

function host({ noProse = false, hasUI = true } = {}) {
	const events = new Map();
	const commands = new Map();
	const flags = new Map();
	const branch = [];
	const notices = [];
	const statuses = [];

	const ctx = {
		hasUI,
		sessionManager: { getBranch: () => branch },
		ui: {
			setStatus: (k, v) => statuses.push([k, v]),
			notify: (msg, kind) => notices.push({ msg, kind }),
		},
	};

	prose({
		registerFlag: (name, opts) => flags.set(name, opts),
		getFlag: (name) => (name === "no-prose" ? noProse : undefined),
		on: (key, fn) => events.set(key, fn),
		registerCommand: (key, cmd) => commands.set(key, cmd),
		appendEntry: (customType, data) => branch.push({ type: "custom", customType, data }),
	});

	const emit = (key, event = {}) => events.get(key)?.(event, ctx);
	const section = async () => {
		const sections = { keep: "me" };
		await emit("before_agent_start", { systemPromptOptions: { sections } });
		assert.equal(sections.keep, "me");
		return sections.prose;
	};

	return {
		branch,
		commands,
		flags,
		notices,
		statuses,
		ctx,
		emit,
		section,
		command: (args) => commands.get("prose").handler(args, ctx),
	};
}

test("starts on by default, injects prose section, and keeps status bar quiet", async () => {
	const h = host();
	assert.ok(h.flags.has("no-prose"));
	await h.emit("session_start");
	assert.equal(await h.section(), PROSE_SECTION);
	assert.deepEqual(h.statuses.at(-1), ["prose", undefined]);
});

test("command toggles state, persists to branch, and updates status bar", async () => {
	const h = host();
	await h.emit("session_start");

	await h.command("off");
	assert.equal(await h.section(), undefined);
	assert.deepEqual(h.statuses.at(-1), ["prose", "prose:off"]);
	assert.equal(h.branch.at(-1).customType, "prose-state");
	assert.equal(h.branch.at(-1).data.off, true);

	await h.command("toggle");
	assert.equal(await h.section(), PROSE_SECTION);
	assert.deepEqual(h.statuses.at(-1), ["prose", undefined]);

	const entriesBeforeStatus = h.branch.length;
	await h.command("status");
	assert.equal(h.branch.length, entriesBeforeStatus);
	assert.match(h.notices.at(-1).msg, /on/);
});

test("--no-prose starts off, while saved branch entries take precedence on resume", async () => {
	const h = host({ noProse: true });
	await h.emit("session_start");
	assert.equal(await h.section(), undefined);
	assert.deepEqual(h.statuses.at(-1), ["prose", "prose:off"]);

	await h.command("on");
	assert.equal(await h.section(), PROSE_SECTION);

	// Fresh runtime with --no-prose still honors the later saved branch entry.
	const h2 = host({ noProse: true });
	h2.branch.push(...h.branch);
	await h2.emit("session_start");
	assert.equal(await h2.section(), PROSE_SECTION);

	// Switching to a branch without entries falls back to --no-prose.
	h2.branch.length = 0;
	await h2.emit("session_tree");
	assert.equal(await h2.section(), undefined);
});

test("session_shutdown clears status and non-UI mode stays safe", async () => {
	const h = host({ hasUI: false });
	await h.emit("session_start");
	await h.command("off");
	assert.equal(await h.section(), undefined);
	assert.equal(h.statuses.length, 0);

	const hUI = host({ hasUI: true });
	await hUI.command("off");
	await hUI.emit("session_shutdown");
	assert.deepEqual(hUI.statuses.at(-1), ["prose", undefined]);
});

test("PROSE_SECTION frames defaults as context-sensitive and defers to domain skills", () => {
	assert.match(PROSE_SECTION, /context-sensitive defaults/i);
	assert.match(PROSE_SECTION, /overrides? these defaults when justified/i);
	assert.match(PROSE_SECTION, /`prose-review`/);
	assert.match(PROSE_SECTION, /`scientific-writing`/);
	assert.match(PROSE_SECTION, /`paper`/);
	assert.match(PROSE_SECTION, /unreported information/i);
});

test("parseCommand and restoreState handle edge cases cleanly", () => {
	assert.deepEqual(parseCommand("", false), { status: true });
	assert.deepEqual(parseCommand("STATUS", true), { status: true });
	assert.deepEqual(parseCommand("off", false), { off: true });
	assert.deepEqual(parseCommand("on", true), { off: false });
	assert.deepEqual(parseCommand("toggle", false), { off: true });
	assert.ok("error" in parseCommand("on extra", false));
	assert.ok("error" in parseCommand("bogus", false));

	assert.equal(restoreState([], false), false);
	assert.equal(restoreState([], true), true);
	assert.equal(
		restoreState([
			{ type: "custom", customType: "other", data: { off: true } },
			{ type: "custom", customType: "prose-state", data: { off: "bad" } },
		], false),
		false,
	);
});
