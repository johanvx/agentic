import * as fs from "node:fs";
import * as path from "node:path";
import { type AgentConfig, getAgentBaseDir } from "./types.ts";

export function parseToolsCsv(value?: string | string[]): string[] | undefined {
	const raw = Array.isArray(value) ? value : typeof value === "string" ? value.split(",") : [];
	const tools = raw.map((s) => s.trim()).filter(Boolean);
	return tools.length > 0 ? tools : undefined;
}

const unquote = (s: string) => s.trim().replace(/^(['"])(.*)\1$/, "$2");

export function parseAgentMarkdown(content: string, fallbackName: string, source: "user" | "project", filePath: string): AgentConfig {
	const text = content.replace(/\r\n/g, "\n");
	const data: Record<string, string | string[] | boolean> = {};
	let body = text.trim();
	const end = text.startsWith("---\n") ? text.indexOf("\n---", 4) : -1;
	if (end !== -1) {
		body = text.slice(end + 4).replace(/^\s*\n/, "").trim();
		let listKey: string | null = null;
		for (const line of text.slice(4, end).split("\n")) {
			const t = line.trim();
			if (!t || t.startsWith("#")) continue;
			if (listKey && /^\s*-\s+/.test(line)) { (data[listKey] as string[]).push(unquote(line.replace(/^\s*-\s+/, ""))); continue; }
			listKey = null;
			const idx = line.indexOf(":");
			if (idx === -1) continue;
			const key = line.slice(0, idx).trim();
			const val = line.slice(idx + 1).trim();
			if (!key) continue;
			if (!val) { data[key] = []; listKey = key; }
			else if (val.startsWith("[") && val.endsWith("]")) data[key] = val.slice(1, -1).split(",").map(unquote).filter(Boolean);
			else if (val === "true" || val === "false") data[key] = val === "true";
			else data[key] = unquote(val);
		}
	}
	const str = (v: unknown) => (typeof v === "string" && v.trim() ? v.trim() : undefined);
	const noExt = data.noExtensions ?? data.no_extensions ?? data["no-extensions"];
	return {
		name: str(data.name) ?? fallbackName,
		description: typeof data.description === "string" ? data.description.trim() : "",
		model: str(data.model),
		thinking: str(data.thinking),
		tools: typeof data.tools === "string" || Array.isArray(data.tools) ? parseToolsCsv(data.tools) : undefined,
		noExtensions: typeof noExt === "boolean" ? noExt : undefined,
		systemPrompt: body,
		source,
		filePath,
	};
}

function findProjectAgentsDir(cwd: string): string | null {
	for (let dir = path.resolve(cwd); ; ) {
		const candidate = path.join(dir, ".pi", "agents");
		try { if (fs.statSync(candidate).isDirectory()) return candidate; } catch { /* walk up */ }
		const parent = path.dirname(dir);
		if (parent === dir) return null;
		dir = parent;
	}
}

function loadDir(dir: string, source: "user" | "project"): AgentConfig[] {
	if (!fs.existsSync(dir)) return [];
	try {
		return fs.readdirSync(dir, { withFileTypes: true })
			.filter((e) => e.name.endsWith(".md") && (e.isFile() || e.isSymbolicLink()))
			.flatMap((e) => {
				const fp = path.join(dir, e.name);
				try { return [parseAgentMarkdown(fs.readFileSync(fp, "utf8"), e.name.slice(0, -3), source, fp)]; }
				catch { return []; }
			});
	} catch { return []; }
}

export function discoverAgents(cwd: string): AgentConfig[] {
	const map = new Map<string, AgentConfig>();
	for (const a of loadDir(path.join(getAgentBaseDir(), "agents"), "user")) map.set(a.name, a);
	const proj = findProjectAgentsDir(cwd);
	if (proj) for (const a of loadDir(proj, "project")) map.set(a.name, a);
	return Array.from(map.values());
}

export function loadAgent(name: string, cwd: string): AgentConfig | null {
	if (!name || /[/\\]|\.\./.test(name)) return null;
	const proj = findProjectAgentsDir(cwd);
	const dirs: Array<[string, "project" | "user"]> = [...(proj ? [[proj, "project"] as const] : []), [path.join(getAgentBaseDir(), "agents"), "user"]];
	for (const [dir, source] of dirs) {
		const fp = path.join(dir, `${name}.md`);
		if (fs.existsSync(fp)) {
			try { return parseAgentMarkdown(fs.readFileSync(fp, "utf8"), name, source, fp); } catch { /* ignore */ }
		}
	}
	return discoverAgents(cwd).find((a) => a.name === name) ?? null;
}
