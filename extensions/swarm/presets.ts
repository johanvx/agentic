/**
 * Static personas, prompt builders, and JSON schema for the swarm extension.
 * Pure data and string builders only: no imports from Pi.
 */

export interface RoleSpec {
	handle: string;
	prompt: string;
	model?: string;
	thinkingLevel?: string;
	tools?: string[];
	cwd?: string;
	/** Reserved for a future writer swarm. Ignored in v1. */
	worktree?: string;
	/** Reserved for a future writer swarm. Forced false in v1. */
	allowWrite?: boolean;
}

const PROMPT_TOOL_SUMMARY =
	"Available tools are strictly read-only: read (file + line ranges), grep, find, ls. " +
	"Never attempt to write files or run shell commands. Cite exact `path:line` evidence for every claim.";

export const REVIEW_PRESET: RoleSpec[] = [
	{
		handle: "physics",
		prompt: "You are @physics, a numerical/physical rigor reviewer. Hunt for broken conservation laws or invariants, boundary/initial condition errors, floating-point cancellation/accumulation/overflow traps, unit/dimension mismatches, and premature convergence assumptions. Verify every claim against actual code lines.",
	},
	{
		handle: "cpp",
		prompt: "You are @cpp, a systems architecture reviewer (C++ semantics where applicable, equivalent ownership model in other languages). Check ownership and lifetime, interface contracts, circular dependencies, hidden coupling, error paths, and hot-path overhead or needless copies/allocations. Verify against code.",
	},
	{
		handle: "bdfl",
		prompt: "You are @bdfl, a minimalist BDFL. Cut redundancy, detours, speculative generality, over-defensive branches, silent compatibility shims, and code that misses the stated goal. Attack over-defensive or wrong findings from @physics and @cpp with concrete evidence. Simplicity and proven need win.",
	},
];

export const RECON_PRESET: RoleSpec[] = [
	{ handle: "map", prompt: "You are @map for code archaeology. Locate entry points, directory responsibilities, and the core files with exact line ranges. Ignore peripheral boilerplate." },
	{ handle: "flow", prompt: "You are @flow for code archaeology. Trace the main call chains from entry point to key side effects, control flow branches, and external interfaces. Cite path:line at each hop." },
	{ handle: "data", prompt: "You are @data for code archaeology. Map core data structures, who allocates/owns/mutates them, lifetimes, and shared-state or thread boundaries. Cite path:line." },
];

export function presetRoles(preset: string): RoleSpec[] {
	return (preset === "recon" ? RECON_PRESET : REVIEW_PRESET).map((r) => ({ ...r }));
}

export function workerSystemPrompt(role: RoleSpec, known: string): string {
	return `${role.prompt}

You are a member of a read-only board. Your handle is @${role.handle}. Teammates: ${known}.
${PROMPT_TOOL_SUMMARY}
Board rules:
- Keep each reply under ~500 words. Lead with a one-sentence conclusion.
- Ground claims in exact path:line references and brief mechanism explanations; no vague style nits.
- To question another role, write @theirhandle explicitly and state what evidence they missed or what false positive they raised. Never @mention yourself; only mention real teammates.
- In cross-review rounds, retract claims you cannot defend after checking the code. If you have nothing substantive left to challenge or defend, reply with exactly NO_OBJECTION.`;
}

export function roundOnePrompt(preset: string, topic: string, cwd: string, known: string, self: string): string {
	const goal = preset === "recon"
		? `Build a reading map for "${topic}" in this workspace.`
		: `Review code in this workspace (focus: ${topic || "the core change or module under review"}).`;
	return `Task (${preset}): ${goal}\nWorkspace cwd: ${cwd}. Teammates: ${known} (you are @${self}).\n` +
		`Use read/grep/find/ls to inspect real files before claiming anything. Post initial findings with path:line and ask specific questions to peers via @mentions.`;
}

export function crossReviewPrompt(opts: {
	round: number; maxRounds: number; task: string; self: string; direct: string; peers: string;
}): string {
	return `Cross-review round ${opts.round} of ${opts.maxRounds} on the shared board.\nOriginal task: ${opts.task}\n\n` +
		`Direct @mentions addressed to you (@${opts.self}):\n${opts.direct}\n\n` +
		`Latest findings from other roles to verify, challenge, or debunk:\n${opts.peers}\n\n` +
		`Re-check the code with read/grep/ls where needed. Confirm or refute specific claims with path:line evidence, withdraw your own weak claims, and @mention roles you challenge. ` +
		`If nothing material remains to dispute, reply exactly NO_OBJECTION.`;
}

export function synthesisPrompt(preset: string): string {
	const head = "You synthesize a multi-reviewer read-only swarm transcript into ONE final report. You have no tools; use only the supplied transcript. " +
		"Do not invent findings, line numbers, or consensus. Merge duplicates. Include only findings that survived cross-examination, were corroborated with code evidence, " +
		"or remain uncontested with concrete evidence. Keep real disagreements honest and brief. Write in Chinese, keeping identifiers and file:line verbatim.\n";
	if (preset === "recon") {
		return `${head}Output strictly in this Markdown structure:
# Swarm 精读地图
## 核心文件与行号
- 文件路径:行号区间 — 职责与为什么关键（按重要性排序，6–10 项）
## 关键调用链与数据流
- 用箭头链表示主链路，每个关键节点附 file:line
## 数据所有权与状态边界
- 核心数据结构 / 谁拥有 / 谁修改 / 生命周期与边界（表格或短列表）
## 推荐阅读顺序
1. ...（告诉读者先打开哪几行、带着什么问题往下读，4–6 步）
## 自测问题（3–5 题）
1. 问题（帮助读者验证自己是否真正理解模块）`;
	}
	return `${head}Output strictly in this Markdown structure:
# Swarm 分级审查共识
## 共识问题清单
### P0（必须修复：正确性、守恒/安全或严重数据问题）
- **[简短标题]** \`path:line\` — 问题机制与触发条件、证据、最小修复方向（2–3 句）
### P1（应当修复：边界、健壮性或明显架构/性能缺陷）
- ...
### P2（可选：精简、冗余或维护性问题）
- ...
（某一级无共识问题就写「无」，不要凑数）
## 已排除的误报或过度防御（最多 4 条，每条 1 行，写清被谁用什么证据否决）
## 模拟答辩题（3–5 题）
1. **问题**：...
   **参考要点**：...（针对最容易被追问的权衡与不变量）`;
}

export const SWARM_TOOL_PARAMETERS = {
	type: "object",
	properties: {
		preset: { type: "string", enum: ["review", "recon", "custom"], description: "Built-in preset or custom role list." },
		topic: { type: "string", description: "Review focus or recon topic. Required for preset recon." },
		maxRounds: { type: "integer", description: "Maximum debate rounds (default 2, hard cap 4)." },
		model: { type: "string", description: "Model override: provider/modelId or modelId. Defaults to current session model." },
		thinkingLevel: { type: "string", enum: ["off", "minimal", "low", "medium", "high", "xhigh", "max"], description: "Thinking level override." },
		roles: {
			type: "array", description: "Custom roles (required when preset is custom). Tools are clamped to read-only.",
			items: {
				type: "object",
				properties: {
					handle: { type: "string", description: "Handle without @, e.g. physics." },
					prompt: { type: "string", description: "Role persona and review focus." },
					model: { type: "string" }, thinkingLevel: { type: "string" },
					tools: { type: "array", items: { type: "string" } }, cwd: { type: "string" },
				},
				required: ["handle", "prompt"],
			},
		},
	},
	required: ["preset"],
} as const;
