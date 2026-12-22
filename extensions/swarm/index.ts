/**
 * Runtime wiring for the swarm extension.
 *
 * All host package value imports live here so core.ts stays loadable by plain
 * `node --test` without resolving Pi's node_modules.
 */
import {
	createAgentSession, createExtensionRuntime, ModelRuntime, SessionManager, SettingsManager,
} from "@earendil-works/pi-coding-agent";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { registerSwarm, type SwarmDeps } from "./core.ts";

function buildResourceLoader(systemPrompt: string) {
	// One runtime per worker loader: AgentSession mutates its actions and invalidates
	// them on dispose(), so neither sharing nor recreating per getter call is safe.
	const runtime = createExtensionRuntime();
	const extensions = { extensions: [], errors: [], runtime };
	return {
		getExtensions: () => extensions,
		getSkills: () => ({ skills: [], diagnostics: [] }),
		getPrompts: () => ({ prompts: [], diagnostics: [] }),
		getThemes: () => ({ themes: [], diagnostics: [] }),
		getAgentsFiles: () => ({ agentsFiles: [] }),
		getSystemPrompt: () => systemPrompt,
		getSystemPromptSource: () => undefined,
		getAppendSystemPrompt: () => [],
		getAppendSystemPromptSources: () => [],
		extendResources: () => {},
		reload: async () => {},
	};
}

const deps: SwarmDeps = {
	async createServices(signal, parentRegistry, baseSettings) {
		const ids: readonly string[] = (parentRegistry as any)?.getRegisteredProviderIds?.() ?? [];
		// Bridge extension-registered providers (pi.registerProvider) that are not in models.json.
		const modelRuntime = await ModelRuntime.create({ signal, refreshOnCreate: ids.length === 0 });
		try {
			const registry = parentRegistry as any;
			for (const id of ids) {
				const native = registry.getRegisteredNativeProvider?.(id);
				if (native) modelRuntime.registerNativeProvider(native);
				else {
					const cfg = registry.getRegisteredProviderConfig?.(id);
					if (cfg) modelRuntime.registerProvider(id, cfg);
				}
			}
			if (ids.length > 0) await modelRuntime.refresh({ allowNetwork: false, signal });
			const settingsManager = SettingsManager.inMemory({
				...(baseSettings as Record<string, unknown> | undefined),
				compaction: { ...((baseSettings as any)?.compaction ?? {}), enabled: false },
				cacheWarming: "off",
			});
			return {
				modelRuntime,
				settingsManager,
				makeResourceLoader: (systemPrompt: string) => buildResourceLoader(systemPrompt),
				dispose: async () => { await modelRuntime.dispose(); },
			};
		} catch (err) {
			await modelRuntime.dispose().catch(() => undefined);
			throw err;
		}
	},

	async createSession(opts) {
		const { session } = await createAgentSession({
			cwd: opts.cwd,
			model: opts.model as never,
			thinkingLevel: opts.thinkingLevel as never,
			tools: opts.tools,
			noTools: opts.noTools,
			modelRuntime: opts.modelRuntime as never,
			settingsManager: opts.settingsManager as never,
			sessionManager: SessionManager.inMemory(opts.cwd),
			resourceLoader: opts.resourceLoader as never,
		});
		return session as never;
	},

	resolveModel(ctx, modelRuntime, modelSpec, fallbackModel) {
		const activeFallback = (fallbackModel ?? ctx.model) as { provider: string; id: string } | undefined;
		const preferProvider = activeFallback?.provider;
		if (!modelSpec?.trim()) {
			const active = activeFallback;
			if (!active) return { error: "No active model on parent session to inherit; specify model explicitly." };
			const owned = modelRuntime.getModel(active.provider, active.id);
			return owned ? { model: owned } : { error: `Active model ${active.provider}/${active.id} (possibly virtual) is not in the base catalog; pass an explicit model parameter.` };
		}
		const spec = modelSpec.trim();
		const slash = spec.indexOf("/");
		if (slash > 0) {
			const exact = modelRuntime.getModel(spec.slice(0, slash), spec.slice(slash + 1));
			if (exact) return { model: exact };
			// Otherwise the slash may belong to a bare upstream model ID like anthropic/claude-*.
		}
		const catalog = [...(modelRuntime.getAvailableSnapshot?.() ?? []), ...modelRuntime.getModels()];
		const matches = catalog.filter((m: { id: string }) => m.id === spec);
		const preferred = matches.find((m: { provider: string }) => m.provider === preferProvider) ?? matches[0];
		return preferred ? { model: preferred } : { error: `Model "${spec}" not found among catalog models.` };
	},
};

export default function swarmExtension(pi: ExtensionAPI): void {
	registerSwarm(pi, deps);
}
