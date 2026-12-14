// copperline-router: a cache-aware model router for Pi.
//
// Level 1 routing: a virtual model `router/auto` whose route() runs before every LLM call.
// route() reads incremental session state (no transcript rescans, no network), asks the engine
// for advice, lets the policy decide, prices staying and switching, and holds one decision record
// until the response arrives, when the provider-reported usage is added and the record is written.
//
// The extension also observes calls made with any pinned model (configurations A and B), so the
// same records exist for every configuration.

import { mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";
import { breakEvenCalls, estimateCall, isWarm, loadPrices, newTokens, promptAfterSwitch, type CallEstimate } from "./cost.ts";
import { rulesEngine } from "./engines/rules.ts";
import type { Features } from "./engines/types.ts";
import { explain } from "./explain.ts";
import { ModelMemory, whyFailed } from "./memory.ts";
import { applyPolicy, loadPolicy, type Policy } from "./policy.ts";
import { shellWrites } from "./shell.ts";
import { emptyTotals, newState, onAssistantMessage, onToolCall, onToolResult, onTurnEnd, phaseOf, resetLedger, switchLosses, type SessionState } from "./state.ts";
import { beforeCut, buildSpec, runChild, taskText } from "./subtask.ts";
import { TraceWriter } from "./trace.ts";

const here = (p: string) => fileURLToPath(new URL(p, import.meta.url));

type Rec = Record<string, any>;

export default function copperlineRouter(pi: ExtensionAPI) {
	const policyPath = process.env.ROUTER_POLICY ?? here("../policy.yaml");
	const pricesPath = process.env.ROUTER_PRICES ?? here("../prices.json");
	const traceDir = process.env.ROUTER_TRACE_DIR ?? join(tmpdir(), "copperline-router");
	const engine = rulesEngine;
	const horizonCalls = Number(process.env.ROUTER_HORIZON_CALLS ?? 10);
	/** Tokenizers differ between providers (Flint and Qwen count about 1.2-1.5x Claude's tokens), so leave room. */
	const FIT_SLACK = 1.25;
	/** A sub-task's turn limit: what is left of the task's (Harbor's max_turns), else this. */
	const maxTurns = Number(process.env.ROUTER_MAX_TURNS ?? 100);
	const subtaskTimeoutMs = Number(process.env.ROUTER_SUBTASK_TIMEOUT_S ?? 1800) * 1000;
	/** Set in a sub-task's own Pi process: the parent session's id. */
	const subtaskOf = process.env.ROUTER_SUBTASK_OF ?? null;

	const policy = loadPolicy(policyPath);
	const prices = loadPrices(pricesPath);
	// What is left of the stage's share of the order. It can only lower the policy's ceiling, and a value that is not a
	// number stops the session at its first call.
	const share = process.env.ROUTER_CEILING_USD;
	if (policy.limits && share !== undefined) policy.limits.cost_ceiling_per_task_usd = Math.min(policy.limits.cost_ceiling_per_task_usd, Number(share));
	const memory = policy.rest && new ModelMemory(policy.rest, policy.models.map((m) => m.id), process.env.ROUTER_MEMORY);

	let s: SessionState = newState("unstarted");
	let trace = new TraceWriter(traceDir, `unstarted-${process.pid}`);
	let pending: Rec | null = null;
	let beforeFailure: SessionState | null = null; // the session before a failed call, to price its retry
	let requestSentAt: number | null = null;
	let replyLimit: number | null = null; // the longest reply the ceiling allows, in tokens
	let firstTokenAt: number | null = null;
	/** Prompt tokens of the session's first call: Pi's system prompt and tools, plus the task. */
	let firstPrompt = 0;
	let firstModel: string | undefined;
	const recent: Rec[] = [];

	const split = (id: string) => [id.slice(0, id.indexOf("/")), id.slice(id.indexOf("/") + 1)] as const;
	const find = (ctx: ExtensionContext, id: string) => ctx.modelRegistry.find(...split(id));
	const keyOf = (m: { provider: string; id: string }) => `${m.provider}/${m.id}`;
	const tierOf = (id?: string) => policy.models.find((m) => m.id === id)?.tier ?? null;
	const roughTokens = (messages: readonly unknown[]) => Math.ceil(JSON.stringify(messages).length / 4);

	function features(reason: Features["reason"], current: string | undefined, warm: boolean, P: number, now: number): Features {
		return {
			reason,
			callIndex: s.callIndex,
			turnIndex: s.turnIndex,
			prefixTokens: P,
			cache: warm ? "warm" : "cold",
			sinceLastCallS: s.lastCallEnd === undefined ? null : (now - s.lastCallEnd) / 1000,
			currentTier: tierOf(current),
			failedCommandsInARow: s.failedCommandsInARow,
			failingTestRunsInARow: s.failingTestRunsInARow,
			turnsWithoutProgress: s.turnsWithoutProgress,
			exploring: s.workStartedTurn === null,
			phase: phaseOf(s),
			exploringTurns: s.workStartedTurn === null ? s.turnIndex : 0,
			lastEffort: s.lastEffort,
			greenTurnsInARow: s.greenTurnsInARow,
			maxSameRegionEdits: s.maxSameRegionEdits,
			switches: s.switches,
			turnsSinceSwitch: s.turnsSinceSwitch,
			pathsTouched: [...s.pathsTouched],
			spentUsd: s.totals.usd,
			slowCallsInARow: s.slowCallsInARow,
		};
	}

	/**
	 * SKIP-CONTEXT-FIT: would the next prompt (with tokenizer slack) plus room for the reply fit in the
	 * model's context window? A model with no stated window is assumed to fit.
	 */
	function fit(ctx: ExtensionContext, id: string, promptTokens: number): { ok: boolean; need: number; window: number | null } {
		const m = find(ctx, id) as Rec | undefined;
		const window = typeof m?.contextWindow === "number" && m.contextWindow > 0 ? m.contextWindow : null;
		const reserve = Math.min(typeof m?.maxTokens === "number" && m.maxTokens > 0 ? m.maxTokens : 8192, 8192);
		const need = Math.ceil(promptTokens * FIT_SLACK) + reserve;
		return { ok: window === null || need <= window, need, window };
	}

	/** Pi knows the model and has a key for its provider. `find` alone returns models without one. */
	const usable = (ctx: ExtensionContext, id: string) => {
		const m = find(ctx, id);
		return m !== undefined && ctx.modelRegistry.hasConfiguredAuth(m);
	};
	/** Policy models with credentials, strongest first. */
	const withCredentials = (ctx: ExtensionContext) => [...policy.models].filter((m) => usable(ctx, m.id)).sort((a, b) => b.tier - a.tier);

	/**
	 * Leave out models that are resting after a failure. One is passed over only while a model at least as strong is awake:
	 * rest may move work to a stronger model, never to a weaker one, so it cannot get around a floor.
	 */
	const resting = (id: string, now: number) => memory?.resting(id, now) ?? false;
	const awake = (models: Policy["models"], now: number) =>
		models.filter((m) => !resting(m.id, now) || !models.some((o) => o.id !== m.id && o.tier >= m.tier && !resting(o.id, now)));
	/** Who takes over from a model that failed: its backup on the same tier if it has one, else the next tier up. */
	function nextAfter(ctx: ExtensionContext, failedId: string, promptTokens: number, now: number) {
		const tier = tierOf(failedId);
		if (tier === null) return undefined;
		return awake(withCredentials(ctx), now)
			.filter((m) => m.id !== failedId && (memory ? m.tier >= tier : m.tier > tier) && fit(ctx, m.id, promptTokens).ok)
			.sort((a, b) => a.tier - b.tier)[0];
	}

	/** One call's price. A warm prompt counts as cached only as far as this model has been seen to cache. */
	function price(id: string, warm: boolean, P: number, n: number, o: number): CallEstimate {
		const cached = warm ? Math.round(P * (memory?.cacheShare(id) ?? 1)) : P;
		return estimateCall(id, warm, cached, n + P - cached, o, prices);
	}

	/**
	 * LIMIT-COST-CEILING when the policy says stop. Nobody knows how long the next reply will be (Neon's went from 49 tokens
	 * to 6,665), so it is not guessed: the reply may be as long as the money left allows. When that is too short to be of
	 * use, the call is not made and the session ends with an error. "out of budget" is a phrase Pi never retries on; without
	 * it, an amount such as 0.500 would be read as a server error and tried again.
	 */
	function keepUnderCeiling(rec: Rec, call: CallEstimate): void {
		const limit = policy.limits;
		replyLimit = null;
		if (limit?.at_ceiling !== "stop") return;
		const perToken = (prices[call.model]?.usd.output ?? 0) / 1e6;
		const promptUsd = call.usd - call.tokens.output * perToken;
		const left = limit.cost_ceiling_per_task_usd - s.totals.usd - promptUsd;
		if (perToken > 0) replyLimit = Math.floor(left / perToken);
		const least = limit.least_reply_tokens ?? 1;
		if (left >= 0 && (replyLimit === null || replyLimit >= least)) return;
		pending = null;
		const money = { spent_usd: s.totals.usd, prompt_usd: promptUsd, ceiling_usd: limit.cost_ceiling_per_task_usd };
		trace.write({ ...rec, kind: "stopped", by: "LIMIT-COST-CEILING", ...money });
		throw new Error(`out of budget: LIMIT-COST-CEILING, $${s.totals.usd.toFixed(4)} spent of $${money.ceiling_usd}; after the next prompt, what is left buys less than ${least} tokens of reply`);
	}

	pi.registerVirtualModel({
		provider: "router",
		id: "auto",
		name: "Copperline router",
		thinkingLevels: ["off", "low", "medium", "high"],
		async route(request, ctx) {
			const now = Date.now();
			const thinkingLevel = request.thinkingLevel;
			const base: Rec = { kind: "decision", session: s.sessionId, call: s.callIndex, reason: request.reason, t_route: now };

			if (request.reason === "retry" && request.failed) {
				// A failed call goes to the model's backup on the same tier (RETRY-BACKUP), or else up one tier
				// (RETRY-UP-TIER): a model that is rate-limited, overloaded or out of context should not be asked
				// again. The strongest model is retried as it is (RETRY-SAME-MODEL), which keeps its cache and thinking.
				const failedId = keyOf(request.failed.model);
				const failedTier = tierOf(failedId);
				const promptNow = s.prefixTokens || roughTokens(request.messages);
				const up = nextAfter(ctx, failedId, promptNow, now);
				const error = request.failed.message.errorMessage;
				if (up) {
					// Priced like any other switch, from the session as it stood before the failed call, which
					// reported no usage. "Stay" is what that call would have cost on the model that failed.
					const was = beforeFailure ?? s;
					const P = was.prefixTokens || promptNow;
					const n = was.prefixTokens === 0 ? 0 : newTokens(failedId, was.lastOutputTokens, was.newToolChars, prices);
					const o = was.lastOutputTokens || 400;
					const warm = was.lastModel !== undefined && isWarm(failedId, was, now, prices);
					const loses = switchLosses(s, up.id, warm ? P : 0);
					pending = {
						...base,
						decision: { model: up.id, tier: up.tier, rule: up.tier === failedTier ? "RETRY-BACKUP" : "RETRY-UP-TIER", from: failedId, switched: true },
						estimate: {
							stay: price(failedId, warm, P, n, o),
							chosen: price(up.id, false, promptAfterSwitch(P + n, loses.thinking_dropped.chars, failedId, up.id, prices), 0, o),
						},
						loses,
						error,
					};
					keepUnderCeiling(pending, pending.estimate.chosen);
					return { model: find(ctx, up.id)!, thinkingLevel: request.failed.thinkingLevel ?? thinkingLevel };
				}
				pending = { ...base, decision: { model: failedId, rule: "RETRY-SAME-MODEL" }, error };
				return { model: request.failed.model, thinkingLevel: request.failed.thinkingLevel ?? thinkingLevel };
			}
			if (s.routingOff || request.reason === "direct") {
				// A direct call (a compaction summary) goes to the model that served the last call
				// (DIRECT-CURRENT): its cache is warm, it held this context, and the summary becomes the
				// context every later call works from, so it should not be written by a weaker model.
				const last = s.lastModel && policy.models.some((m) => m.id === s.lastModel) && find(ctx, s.lastModel) ? s.lastModel : undefined;
				const id = s.routingOff ? policy.when_routing_is_off : (last ?? withCredentials(ctx)[0]?.id ?? policy.when_routing_is_off);
				pending = { ...base, decision: { model: id, rule: s.routingOff ? "ROUTING-OFF" : "DIRECT-CURRENT" } };
				keepUnderCeiling(pending, price(id, false, s.prefixTokens || roughTokens(request.messages), 0, s.lastOutputTokens || 400));
				return { model: find(ctx, id)!, thinkingLevel };
			}

			const current = request.previous ? keyOf(request.previous.model) : s.lastModel;
			const P = s.prefixTokens || roughTokens(request.messages);
			// New tokens in the next prompt: the last reply and the tool results since. On the first call the rough
			// count of the messages already is the whole prompt.
			const n = s.prefixTokens === 0 ? 0 : newTokens(current, s.lastOutputTokens, s.newToolChars, prices);
			// The whole prompt as another model would receive and count it.
			const promptFor = (id: string) => (id === current ? P + n : promptAfterSwitch(P + n, switchLosses(s, id, 0).thinking_dropped.chars, current, id, prices));
			const o = s.lastOutputTokens || 400;
			const warm = current ? isWarm(current, s, now, prices) : false;
			const f = features(request.reason, current, warm, P, now);
			const advice = engine.suggest(f);
			// Models with credentials whose context window holds the next prompt. If none does, the
			// strongest one stays available (the largest window in every pool we run).
			const skipped: string[] = [];
			const all = withCredentials(ctx);
			const creds = awake(all, now);
			const asleep = all.filter((m) => !creds.includes(m)).map((m) => m.id);
			const available = new Set(
				creds
					.filter((m) => {
						const r = fit(ctx, m.id, promptFor(m.id));
						if (!r.ok) skipped.push(`${m.id} (needs ~${r.need} tokens, window ${r.window})`);
						return r.ok;
					})
					.map((m) => m.id),
			);
			if (available.size === 0 && creds.length > 0) available.add(creds[0].id);

			const stayNow: CallEstimate | null = current ? price(current, warm, P, n, o) : null;
			const estimates: Rec = {};
			const payback = (candidate: string) => {
				if (!stayNow || !current) return true;
				const switchNow = price(candidate, false, promptFor(candidate), 0, o);
				const be = breakEvenCalls(stayNow, switchNow, price(current, true, P + n, n, o), price(candidate, true, promptFor(candidate), n, o));
				estimates.switch = { ...switchNow, breakeven_calls: be, horizon_calls: horizonCalls };
				return be <= horizonCalls;
			};
			const callUsd = (id: string) => (id === current && stayNow ? stayNow.usd : price(id, false, promptFor(id), 0, o).usd);
			const d = applyPolicy(policy, advice, f, current, available, payback, callUsd);
			// switches are counted in message_end from the model that actually served the call,
			// so a switch made outside the router (another extension, /model) is counted too (OBS-5)
			const effortLosesCache = d.stay && d.effort !== s.lastEffort && prices[d.model]?.cache.lost_on_effort_change === true;
			const chosen = d.stay && stayNow && !effortLosesCache ? stayNow : price(d.model, false, promptFor(d.model), 0, o);
			const target = find(ctx, d.model)!;
			// "session" keeps the level Pi was given (configuration A's default effort); UP-EFFORT raises it.
			const level = (d.effort === "session" ? thinkingLevel : d.effort) as typeof thinkingLevel;
			const switched = !d.stay && current !== undefined;
			pending = {
				...base,
				features: f,
				engine: { name: engine.name, advice },
				policy: { version: policy.version, fired: skipped.length ? [...d.fired, "SKIP-CONTEXT-FIT"] : d.fired, unmet: d.unmet, ...(skipped.length ? { skipped } : {}), ...(asleep.length ? { resting: asleep } : {}) },
				decision: { model: d.model, tier: d.tier, effort: level, from: current ?? null, switched },
				estimate: { stay: stayNow, chosen, ...estimates },
				...(policy.limits ? { budget: { spent_usd: s.totals.usd, ceiling_usd: policy.limits.cost_ceiling_per_task_usd } } : {}),
			};
			// Context integrity: name what this switch loses before it happens. Pi drops thinking that
			// another model wrote (pi-ai transformMessages); tool calls, results and visible text survive.
			if (switched) pending.loses = switchLosses(s, d.model, warm ? P : 0);
			if (d.effort !== s.lastEffort) {
				const marker = (target as Rec).compat?.supportsMidConvoEffort === true;
				pending.effort_change = {
					from: s.lastEffort,
					to: d.effort,
					cache: marker ? "kept: Pi sends the level as a per-message effort marker" : effortLosesCache ? "lost: measured on this model" : "provider-dependent: the level is a request parameter",
				};
			}
			keepUnderCeiling(pending, chosen);
			s.lastEffort = d.effort;
			return { model: target, thinkingLevel: level };
		},
	});

	pi.on("session_start", (_event, ctx) => {
		s = newState(ctx.sessionManager.getSessionId());
		beforeFailure = null;
		trace = new TraceWriter(traceDir, s.sessionId);
		firstPrompt = 0;
		trace.write({ kind: "session_start", session: s.sessionId, policy: policy.version, engine: engine.name, model: ctx.model ? keyOf(ctx.model) : null, pid: process.pid, subtask_of: subtaskOf, ...(memory ? { remembered: memory.summary(Date.now()) } : {}) });
	});

	pi.on("before_provider_request", (event, ctx) => {
		requestSentAt = Date.now();
		firstTokenAt = null;
		if (replyLimit === null || ctx.model?.provider !== "router") return undefined;
		// Only the reply's limit. Nothing a provider caches is touched.
		const payload = event.payload as Rec;
		const key = "max_completion_tokens" in payload ? "max_completion_tokens" : "max_tokens";
		return { ...payload, [key]: Math.min(payload[key] ?? Number.POSITIVE_INFINITY, replyLimit) };
	});

	pi.on("message_update", (event) => {
		if (firstTokenAt === null && (event.message as Rec)?.role === "assistant") firstTokenAt = Date.now();
	});

	pi.on("message_end", (event, ctx) => {
		const m = event.message as Rec;
		if (m?.role !== "assistant" || m.provider === "router") return; // "router" answers only when route() itself refused
		const now = Date.now();
		const id = `${m.provider}/${m.model}`;
		const u = m.usage ?? {};
		const prompt = (u.input ?? 0) + (u.cacheRead ?? 0) + (u.cacheWrite ?? 0);
		const rec: Rec = pending ?? { kind: "observe", session: s.sessionId, call: s.callIndex, decision: { model: id } };
		const start = requestSentAt ?? rec.t_route ?? now;
		rec.actual = {
			model: id,
			stop: m.stopReason,
			input: u.input ?? 0,
			cacheRead: u.cacheRead ?? 0,
			cacheWrite: u.cacheWrite ?? 0,
			output: u.output ?? 0,
			usd: u.cost?.total ?? 0,
			latency_s: (now - start) / 1000,
			ttft_s: firstTokenAt ? (firstTokenAt - start) / 1000 : null,
		};
		onAssistantMessage(s, id, Array.isArray(m.content) ? m.content : []);
		s.lastAssistant = {
			model: id,
			stop: String(m.stopReason ?? ""),
			toolCalls: Array.isArray(m.content) ? m.content.filter((b: Rec) => b?.type === "toolCall").length : 0,
		};
		if (s.lastModel !== undefined && s.lastModel !== id) {
			s.switches += 1;
			s.turnsSinceSwitch = 0;
			rec.switch = { from: s.lastModel, to: id, by: pending ? "router" : "external" };
			s.slowCallsInARow = 0;
		}
		if (policy.limits) s.slowCallsInARow = rec.actual.latency_s > policy.limits.latency_target_per_call_s ? s.slowCallsInARow + 1 : 0;
		const est = rec.estimate?.chosen as CallEstimate | undefined;
		if (est) {
			rec.drift = {
				usd: est.usd > 0 ? (rec.actual.usd - est.usd) / est.usd : null,
				s: est.s ? (rec.actual.latency_s - est.s) / est.s : null,
				cached_tokens: rec.actual.cacheRead - est.tokens.cached,
			};
		}
		trace.write(rec);
		recent.push(rec);
		if (recent.length > 20) recent.shift();

		// Remember how the model did, for the next call and the next task. A key that is refused (401) or a context that is
		// too long says nothing about the model, and neither does a call the user stopped.
		const failed = m.stopReason === "error" && !/\b40[123]\b|context.?(?:length|window)|maximum context|too (?:long|many tokens)/i.test(String(m.errorMessage ?? ""));
		const why = failed ? whyFailed(m.errorMessage) : policy.rest && s.slowCallsInARow >= policy.rest.after_slow_calls ? "slow" : undefined;
		if (memory && (failed || prompt > 0)) {
			const seen = s.lastModel === id && !s.compactedSinceLastCall && !rec.effort_change ? s.prefixTokens : 0;
			memory.add({ at: now, model: id, ...(why ? { why } : { could: Math.min(seen, prompt), cached: rec.actual.cacheRead }), s: Math.round(rec.actual.latency_s * 10) / 10 });
			if (why === "slow") s.slowCallsInARow = 0;
		}

		// A failed call reports no usage. Keep what the session knew before it, to price the retry.
		if (m.stopReason !== "error") beforeFailure = null;
		else beforeFailure ??= { ...s };
		if (firstPrompt === 0 && prompt > 0) [firstPrompt, firstModel] = [prompt, id];
		s.newToolChars = 0; // this prompt held them
		s.prefixTokens = prompt;
		s.lastOutputTokens = u.output ?? s.lastOutputTokens;
		s.lastModel = id;
		s.lastCallEnd = now;
		s.compactedSinceLastCall = false;
		s.callIndex += 1;
		const t = s.perModel.get(id) ?? emptyTotals();
		for (const tot of [t, s.totals]) {
			tot.usd += rec.actual.usd;
			tot.input += rec.actual.input;
			tot.cacheRead += rec.actual.cacheRead;
			tot.cacheWrite += rec.actual.cacheWrite;
			tot.output += rec.actual.output;
			tot.calls += 1;
		}
		s.perModel.set(id, t);
		pending = null;
		requestSentAt = null;
		// Pi ends the whole session when a model does not exist, and still exits with 0. If another model can take over,
		// say so in the words Pi retries on; route() then picks it.
		if (memory && why === "missing" && nextAfter(ctx, id, beforeFailure?.prefixTokens ?? 0, now)) {
			return { message: { ...event.message, errorMessage: `service unavailable (${id} is missing; the router has another model): ${m.errorMessage}` } as typeof event.message };
		}
	});

	pi.on("tool_call", (event, ctx) => {
		const { toolName, input = {} } = event as Rec;
		onToolCall(s, input);
		if (policy.first_change !== "strongest" || ctx.model?.provider !== "router") return undefined;
		const changes = toolName === "edit" || toolName === "write" || (toolName === "bash" && shellWrites(String(input.command ?? "")).edits);
		const tier = tierOf(s.lastModel);
		if (!changes || tier === null || tier >= (withCredentials(ctx)[0]?.tier ?? 0)) return undefined;
		s.workStartedTurn ??= s.turnIndex; // the work begins here, so FLOOR-WORK-PHASE picks the next model
		trace.write({ kind: "refused_change", session: s.sessionId, call: s.callIndex, rule: "FLOOR-FIRST-CHANGE", model: s.lastModel, tool: toolName });
		return { block: true, reason: "This change was not made: the files are as they were. Decide for yourself whether it is right, then make the change you want." };
	});
	pi.on("tool_result", (event) => {
		const e = event as Rec;
		const text = (e.content ?? []).map((c: Rec) => (c.type === "text" ? c.text : "")).join("\n");
		s.newToolChars += text.length;
		onToolResult(s, e.toolName, e.input ?? {}, Boolean(e.isError), text.slice(-2000));
	});
	pi.on("turn_end", () => onTurnEnd(s));

	// Level 2: sub-tasks (policy `subtasks`; one trigger so far, SUBTASK-EARLY-STOP). A model below the
	// rule's tier ended its turn (no tool call; finished or cut off at its output limit) before the
	// work was verified. Without this, a cheap model that answers in prose on its first call ends the
	// whole task before the strongest model ever sees it. The router does not add anything to this
	// session: it hands the task to a fresh Pi process on the stronger model, with a written spec (the
	// task, verbatim, and what has been done in the workspace), waits for it, records its usage, and
	// lets this session end. Pi awaits this handler, so the child's work is done before Pi exits.
	// Routed sessions only. The decision reads stop reasons, tool-call counts and the phase, never text.
	const subtaskRule = policy.subtasks.find((r) => r.trigger === "early_stop");
	pi.on("agent_before_settle", async (_event, ctx) => {
		const last = s.lastAssistant;
		if (!subtaskRule || s.routingOff || ctx.model?.provider !== "router" || !last) return;
		if (last.toolCalls > 0 || (last.stop !== "stop" && last.stop !== "length")) return;
		const phase = phaseOf(s);
		if (subtaskRule.unless_phase?.includes(phase) || s.subtasks >= subtaskRule.max_per_task) return;
		const ranked = withCredentials(ctx);
		const target = subtaskRule.to_tier === "strongest" ? ranked[0] : (ranked.find((m) => m.tier === subtaskRule.to_tier) ?? ranked[0]);
		const tier = tierOf(last.model);
		if (!target || tier === null || tier >= target.tier) return;
		const task = taskText(() => ctx.sessionManager.getBranch() as unknown[]);
		if (!task) return;
		s.subtasks += 1;

		const spec = buildSpec({
			task,
			filesRead: [...s.work.read],
			filesChanged: [...s.work.changed],
			commands: s.work.commands,
			commandsRun: s.work.run,
			commandsFailed: s.work.failed,
		});
		const effort = subtaskRule.effort === "session" ? String((ctx as Rec).thinkingLevel ?? "medium") : subtaskRule.effort;
		const turns = Math.max(1, maxTurns - s.turnIndex);
		// Priced first, like a switch: the child starts cold, so its first prompt (Pi's system prompt and
		// tools, plus the spec) is written to the cache in full. The parent's first prompt held the same
		// system prompt and tools plus the task; the spec adds the work list. The child's records hold the
		// actual counts.
		const firstPromptEst = promptAfterSwitch(firstPrompt + Math.max(0, Math.ceil((spec.length - task.length) / 4)), 0, firstModel, target.id, prices);
		const estimate = price(target.id, false, 0, firstPromptEst, s.lastOutputTokens || 500);
		// The ceiling covers sub-tasks too: one whose first call would pass it is not started. Where the policy says stop,
		// a started child is stopped after the call that passes what is left; otherwise only turns and time limit it.
		const ceiling = policy.limits?.cost_ceiling_per_task_usd;
		if (ceiling !== undefined && s.totals.usd + estimate.usd > ceiling) {
			trace.write({ kind: "subtask_skipped", session: s.sessionId, call: s.callIndex, rule: subtaskRule.id, by: "LIMIT-COST-CEILING", spent_usd: s.totals.usd, estimate });
			return;
		}
		const [provider, modelId] = split(target.id);
		const base: Rec = {
			session: s.sessionId,
			call: s.callIndex,
			rule: subtaskRule.id,
			trigger: { model: last.model, stop: last.stop, phase },
			child: { model: target.id, effort, max_turns: turns, timeout_s: subtaskTimeoutMs / 1000 },
			context: "fresh: the written spec only, none of this session's history",
			estimate: { first_call: estimate },
		};
		trace.write({ kind: "subtask_start", ...base, spec, spec_chars: spec.length });
		const sessionDir = join(traceDir, "subtask-sessions");
		mkdirSync(sessionDir, { recursive: true });
		const res = await runChild({
			args: [
				"--print",
				"--mode",
				"json",
				"--session-dir",
				sessionDir,
				"--extension",
				here("./index.ts"),
				"--provider",
				provider,
				"--model",
				modelId,
				"--thinking",
				effort,
			],
			input: spec,
			cwd: (ctx as Rec).cwd ?? process.cwd(),
			env: { ...process.env, ROUTER_SUBTASK_OF: s.sessionId, ROUTER_MAX_TURNS: String(turns) },
			maxTurns: turns,
			timeoutMs: subtaskTimeoutMs,
			maxUsd: policy.limits?.at_ceiling === "stop" ? policy.limits.cost_ceiling_per_task_usd - s.totals.usd : undefined,
		});
		for (const [id, u] of Object.entries(res.perModel)) {
			const t = s.perModel.get(id) ?? emptyTotals();
			for (const tot of [t, s.totals]) {
				tot.usd += u.usd;
				tot.input += u.input;
				tot.cacheRead += u.cacheRead;
				tot.cacheWrite += u.cacheWrite;
				tot.output += u.output;
				tot.calls += u.calls;
			}
			s.perModel.set(id, t);
		}
		trace.write({ kind: "subtask", ...base, result: res });
		return undefined; // this session ends here, unchanged
	});

	// Compaction. A model would have to read the whole conversation again to summarise it: $0.26 on Neon at 85,000 tokens,
	// half a build. The router already knows what matters, because the work itself is in the files: what was asked, which
	// files were read and changed, what was run, where the tests stand, and what the models said. So it writes that.
	pi.on("session_before_compact", (event, ctx) => {
		if (policy.compaction?.summary !== "facts" || ctx.model?.provider !== "router") return undefined;
		const { firstKeptEntryId, tokensBefore } = event.preparation;
		const { asked, said } = beforeCut(event.branchEntries, firstKeptEntryId);
		if (!asked && !said.length) return undefined; // nothing recognised: let Pi do it its own way
		const tests = s.edits === 0 ? undefined : s.testsPassedSinceEdit ? "passed after the last change" : s.failingTestRunsInARow > 0 ? "failing" : "not seen passing since the last change";
		const facts = { filesRead: [...s.work.read], filesChanged: [...s.work.changed], commands: s.work.commands, commandsRun: s.work.run, commandsFailed: s.work.failed };
		return { compaction: { summary: buildSpec({ task: asked, ...facts, tests, said }), firstKeptEntryId, tokensBefore } };
	});

	pi.on("session_compact", (event, ctx) => {
		s.compactedSinceLastCall = true; // a compaction rebuilds the prefix: treat it as a cache reset
		// The summary is an LLM call of its own that never reaches message_end, so its usage is only
		// on the compaction entry. Count it, or the totals miss it: on local Flint (32K window) the
		// summaries were 82% of a task's output tokens (eval/README.md, smoke-stock run).
		// Routed sessions send the summary through route() with reason "direct"; that decision is still
		// pending here, and names the model that wrote the summary. Pinned sessions use ctx.model.
		const entry = (event.compactionEntry ?? {}) as Rec;
		const u = entry.usage ?? {};
		const direct = pending?.reason === "direct" ? pending : null;
		const pinned = ctx.model && ctx.model.provider !== "router" ? keyOf(ctx.model) : undefined;
		const id: string = direct?.decision?.model ?? pinned ?? s.lastModel ?? "unknown";
		const now = Date.now();
		const usage = {
			model: id,
			input: u.input ?? 0,
			cacheRead: u.cacheRead ?? 0,
			cacheWrite: u.cacheWrite ?? 0,
			output: u.output ?? 0,
			usd: u.cost?.total ?? 0,
			latency_s: requestSentAt ? (now - requestSentAt) / 1000 : null,
		};
		if (direct) {
			pending = null;
			requestSentAt = null;
		}
		const t = s.perModel.get(id) ?? emptyTotals();
		for (const tot of entry.usage ? [t, s.totals] : []) {
			tot.usd += usage.usd;
			tot.input += usage.input;
			tot.cacheRead += usage.cacheRead;
			tot.cacheWrite += usage.cacheWrite;
			tot.output += usage.output;
			tot.calls += 1;
		}
		if (entry.usage) s.perModel.set(id, t);
		// The summary replaces the history before firstKeptEntryId, thinking blocks included: rebuild the
		// ledger from what is still in context. Rare, so one pass over the branch is fine here.
		try {
			const branch = ctx.sessionManager.getBranch() as Rec[];
			const ci = branch.findLastIndex((e) => e.type === "compaction");
			const first = branch.findIndex((e) => e.id === entry.firstKeptEntryId);
			const keptEntries = first >= 0 ? branch.slice(first, ci > first ? ci : undefined) : [];
			resetLedger(s, keptEntries.filter((e) => e.type === "message").map((e) => e.message));
		} catch {
			resetLedger(s, []);
		}
		trace.write({
			kind: "compaction",
			session: s.sessionId,
			call: s.callIndex,
			reason: event.reason,
			tokensBefore: entry.tokensBefore ?? null,
			cache_reset: { model: s.lastModel ?? null, cached_tokens_lost: s.prefixTokens, why: "the summary rewrites the prefix, so the next call on any model starts cold" },
			decision: direct?.decision ?? null,
			written_by: entry.usage ? id : "router",
			usage,
		});
	});

	pi.on("cache_warming_decision", (event, ctx) => {
		trace.write({ kind: "cache_warming", session: s.sessionId, model: ctx.model ? keyOf(ctx.model) : null, lastModel: s.lastModel ?? null, ...(event as Rec) });
	});

	function receipt(): string {
		const strongest = [...policy.models].sort((a, b) => b.tier - a.tier)[0].id;
		const pA = prices[strongest]?.usd;
		const T = s.totals;
		const promptTokens = T.input + T.cacheRead + T.cacheWrite;
		const pinnedA = pA ? (T.input * pA.input + T.cacheRead * pA.cacheRead + T.cacheWrite * pA.cacheWrite + T.output * pA.output) / 1e6 : null;
		const lines = [
			`Copperline router receipt  (policy ${policy.version}, engine ${engine.name}, session ${s.sessionId})`,
			...[...s.perModel].map(([id, t]) => `  ${id}: ${t.calls} calls, $${t.usd.toFixed(4)}, ${t.cacheRead} cached / ${t.input + t.cacheWrite} uncached input, ${t.output} output`),
			`  total: ${T.calls} calls, $${T.usd.toFixed(4)}, ${s.switches} switches${s.subtasks ? `, ${s.subtasks} sub-task (its calls are in the lines above)` : ""}`,
			`  cache hit rate: ${promptTokens ? ((100 * T.cacheRead) / promptTokens).toFixed(1) : "n/a"}% of prompt tokens read from cache`,
			`  ESTIMATE, staying on ${strongest} (configuration A's model): ${pinnedA === null ? "n/a" : `$${pinnedA.toFixed(4)}`} (same tokens re-priced; a pinned run would differ)`,
		];
		return lines.join("\n");
	}

	pi.registerCommand("route", {
		description: "Explain recent routing decisions; `/route off` pins one model, `/route on` resumes, `/route receipt` shows the receipt",
		handler: async (args, ctx) => {
			const arg = args.trim();
			if (arg === "off") {
				s.routingOff = true;
				const m = find(ctx, policy.when_routing_is_off);
				if (m) await pi.setModel(m);
				trace.write({ kind: "routing_off", session: s.sessionId, pinned: policy.when_routing_is_off });
				ctx.ui.notify(`Routing off. Pinned to ${policy.when_routing_is_off}.`, "info");
				return;
			}
			if (arg === "on") {
				s.routingOff = false;
				const m = ctx.modelRegistry.find("router", "auto");
				if (m) await pi.setModel(m);
				trace.write({ kind: "routing_on", session: s.sessionId });
				ctx.ui.notify("Routing on (router/auto).", "info");
				return;
			}
			if (arg === "receipt") {
				ctx.ui.notify(receipt(), "info");
				return;
			}
			ctx.ui.notify(recent.slice(-5).map(explain).join("\n") || "No decisions yet.", "info");
		},
	});

	pi.on("session_shutdown", () => {
		if (s.totals.calls === 0) return;
		const text = receipt();
		trace.write({ kind: "receipt", session: s.sessionId, text, totals: s.totals, switches: s.switches });
		trace.writeText(`${s.sessionId}.receipt.txt`, `${text}\n`);
	});
}
