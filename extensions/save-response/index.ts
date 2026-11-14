import {
	copyToClipboard,
	type ExtensionAPI,
	type ExtensionCommandContext,
} from "@earendil-works/pi-coding-agent";
import { mkdir, stat, writeFile } from "node:fs/promises";
import { homedir } from "node:os";
import path from "node:path";

type Target =
	| { mode: "clipboard" }
	| { mode: "file" | "both"; path: string };

type ParseResult = Target | { error: string };

function extractText(content: unknown): string {
	if (typeof content === "string") return content.trim();
	if (!Array.isArray(content)) return "";

	const parts: string[] = [];
	for (const block of content) {
		if (
			block &&
			typeof block === "object" &&
			(block as { type?: unknown }).type === "text" &&
			typeof (block as { text?: unknown }).text === "string"
		) {
			parts.push((block as { text: string }).text);
		}
	}
	return parts.join("\n\n").trim();
}

function lastAssistantText(ctx: ExtensionCommandContext): string | null {
	const branch = ctx.sessionManager.getBranch();
	for (let i = branch.length - 1; i >= 0; i--) {
		const entry = branch[i];
		if (entry.type !== "message" || entry.message.role !== "assistant") {
			continue;
		}
		const text = extractText(entry.message.content);
		if (text) return text;
	}
	return null;
}

function parseTarget(args: string): ParseResult {
	const value = args.trim();
	if (!value || value === "clipboard" || value === "--clipboard") {
		return { mode: "clipboard" };
	}
	if (value === "file" || value === "both") {
		return { error: "give a file path after `file` or `both`" };
	}
	if (value.startsWith("file ")) {
		const file = value.slice("file ".length).trim();
		return file ? { mode: "file", path: file } : { error: "missing file path" };
	}
	if (value.startsWith("both ")) {
		const file = value.slice("both ".length).trim();
		return file ? { mode: "both", path: file } : { error: "missing file path" };
	}
	return { mode: "file", path: value };
}

function expandPath(raw: string, cwd: string): string {
	let value = raw;
	if (value === "~") value = homedir();
	else if (value.startsWith("~/")) value = path.join(homedir(), value.slice(2));
	return path.isAbsolute(value) ? value : path.resolve(cwd, value);
}

async function outputPath(raw: string, cwd: string): Promise<string> {
	const resolved = expandPath(raw, cwd);
	try {
		const info = await stat(resolved);
		if (info.isDirectory()) {
			const stamp = new Date().toISOString().replace(/[:.]/g, "-");
			return path.join(resolved, `response-${stamp}.md`);
		}
	} catch {
		// A missing path is the normal case: create it below.
	}
	return resolved;
}

async function writeTextFile(file: string, text: string): Promise<string> {
	const resolved = path.resolve(file);
	await mkdir(path.dirname(resolved), { recursive: true });
	const body = text.endsWith("\n") ? text : `${text}\n`;
	await writeFile(resolved, body, "utf8");
	return resolved;
}

function notify(
	ctx: ExtensionCommandContext,
	message: string,
	kind: "info" | "warning" | "error" = "info",
): void {
	// RPC callers receive the command response; avoid an extra UI request that
	// can arrive before that response.
	if (ctx.hasUI && ctx.mode === "tui") ctx.ui.notify(message, kind);
}

async function saveResponse(
	args: string,
	ctx: ExtensionCommandContext,
	clipboardOnly: boolean,
): Promise<void> {
	const text = lastAssistantText(ctx);
	if (!text) {
		notify(ctx, "No assistant text found in this branch", "warning");
		return;
	}

	const target = clipboardOnly ? { mode: "clipboard" as const } : parseTarget(args);
	if ("error" in target) {
		notify(ctx, target.error, "warning");
		return;
	}

	try {
		let file: string | null = null;
		if (target.mode === "file" || target.mode === "both") {
			file = await outputPath(target.path, ctx.cwd);
			await writeTextFile(file, text);
		}
		if (target.mode === "clipboard" || target.mode === "both") {
			await copyToClipboard(text);
		}
		if (file && target.mode === "both") {
			notify(ctx, `Saved to ${file} and copied to clipboard`, "info");
		} else if (file) {
			notify(ctx, `Saved to ${file}`, "info");
		} else {
			notify(ctx, "Copied the last assistant response", "info");
		}
	} catch (error) {
		const message = error instanceof Error ? error.message : String(error);
		notify(ctx, `Could not save response: ${message}`, "error");
	}
}

export default function (pi: ExtensionAPI) {
	pi.registerCommand("save-response", {
		description:
			"Copy the last assistant response, or save it: /save-response [file <path>|both <path>]",
		handler: async (args, ctx) => {
			await saveResponse(args, ctx, false);
		},
	});

	pi.registerShortcut("ctrl+shift+s", {
		description: "Copy the last assistant response to the clipboard",
		handler: async (ctx) => {
			await saveResponse("", ctx, true);
		},
	});
}
