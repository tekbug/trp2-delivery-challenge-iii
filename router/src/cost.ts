import { readFileSync } from "node:fs";
import type { SessionState } from "./state.ts";

export interface PriceEntry {
	usd: { input: number; output: number; cacheRead: number; cacheWrite: number };
	cache: { kind: "explicit" | "implicit" | "kv-prefix"; ttl_s: number | null; lost_on_effort_change?: boolean; note?: string };
	latency?: { prefill_tps: number | null; decode_tps: number | null; load_s: number | null };
	tokenizer?: { chars_per_token: number; prompt_ratio: number; note?: string };
	long_context?: { above_tokens: number; multiplier: number };
	source: string;
}
export type PriceTable = Record<string, PriceEntry>;

export function loadPrices(path: string): PriceTable {
	return JSON.parse(readFileSync(path, "utf8")).models as PriceTable;
}

export interface CallEstimate {
	model: string;
	cache: "warm" | "cold";
	usd: number;
	s: number | null;
	tokens: { cached: number; uncached: number; output: number };
}

export function isWarm(model: string, s: SessionState, nowMs: number, prices: PriceTable): boolean {
	if (s.lastModel !== model || s.lastCallEnd === undefined || s.compactedSinceLastCall) return false;
	const ttl = prices[model]?.cache.ttl_s;
	return ttl == null || (nowMs - s.lastCallEnd) / 1000 <= ttl;
}

const FALLBACK_CHARS_PER_TOKEN = 3.5;

export function newTokens(model: string | undefined, lastOutputTokens: number, toolResultChars: number, prices: PriceTable): number {
	const cpt = (model && prices[model]?.tokenizer?.chars_per_token) || FALLBACK_CHARS_PER_TOKEN;
	return lastOutputTokens + Math.round(toolResultChars / cpt);
}

export function promptAfterSwitch(promptTokens: number, droppedThinkingChars: number, from: string | undefined, to: string, prices: PriceTable): number {
	const a = from ? prices[from]?.tokenizer : undefined;
	const b = prices[to]?.tokenizer;
	const kept = Math.max(0, promptTokens - droppedThinkingChars / (a?.chars_per_token ?? FALLBACK_CHARS_PER_TOKEN));
	return Math.round((kept * (b?.prompt_ratio ?? 1)) / (a?.prompt_ratio ?? 1));
}

export function estimateCall(model: string, warm: boolean, prefixTokens: number, addedTokens: number, outputTokens: number, prices: PriceTable, resident = true): CallEstimate {
	const p = prices[model];
	const M = 1_000_000;
	const cached = warm ? prefixTokens : 0;
	const uncached = warm ? addedTokens : prefixTokens + addedTokens;
	let usd = 0;
	if (p) {
		if (warm) usd = (prefixTokens * p.usd.cacheRead + addedTokens * p.usd.cacheWrite + outputTokens * p.usd.output) / M;
		else if (p.cache.kind === "implicit") usd = ((prefixTokens + addedTokens) * p.usd.input + outputTokens * p.usd.output) / M;
		else usd = ((prefixTokens + addedTokens) * p.usd.cacheWrite + outputTokens * p.usd.output) / M;
		if (p.long_context && prefixTokens + addedTokens > p.long_context.above_tokens) usd *= p.long_context.multiplier;
	}
	let s: number | null = null;
	const lat = p?.latency;
	if (lat?.prefill_tps && lat.decode_tps) {
		s = uncached / lat.prefill_tps + outputTokens / lat.decode_tps + (!warm && !resident && lat.load_s ? lat.load_s : 0);
	}
	return { model, cache: warm ? "warm" : "cold", usd, s, tokens: { cached, uncached, output: outputTokens } };
}

export function breakEvenCalls(stayNow: CallEstimate, switchNow: CallEstimate, stayWarm: CallEstimate, switchWarm: CallEstimate): number {
	const useSeconds = stayNow.usd === 0 && switchNow.usd === 0 && stayNow.s != null && switchNow.s != null;
	const v = (e: CallEstimate) => (useSeconds ? (e.s ?? 0) : e.usd);
	const premium = v(switchNow) - v(stayNow);
	if (premium <= 0) return 0;
	const saving = v(stayWarm) - v(switchWarm);
	return saving <= 0 ? Number.POSITIVE_INFINITY : premium / saving;
}
