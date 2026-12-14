// What the router remembers about the models from one task to the next: who failed, who was slow, and how much of a
// prompt each one really reads from its cache.
//
// One JSON line per call, holding only a model's name, numbers and four fixed words. Nothing from the task, its files or a
// provider's error text can get in, so one client's work cannot reach another's through here. Memory changes who is asked
// first. It never lowers a floor, raises the ceiling or adds a model.

import { appendFileSync, existsSync, readFileSync } from "node:fs";

/** missing: the service does not offer it. busy: rate-limited or overloaded. slow: past the latency target. broken: the rest. */
export type Why = "missing" | "busy" | "slow" | "broken";
export interface RestPolicy { first_s: number; most_s: number; missing_s: number; after_slow_calls: number }
/** `could` = prompt tokens this model had already seen; `cached` = how many of them it read from its cache. */
export interface Seen { at: number; model: string; why?: Why; s?: number; could?: number; cached?: number }
interface Known { calls: number; failures: number; inARow: number; restUntil: number; why: Why | null; could: number; cached: number }

/** Below this many tokens a measured cache share says little, so the model is taken to cache everything. */
const ENOUGH_TOKENS = 20_000;

const MISSING = /\b404\b|not a valid model|no endpoints found|model[^.]{0,80}not (?:found|offered|available)/i;
const BUSY = /\b(?:429|503|529)\b|rate.?limit|too many requests|overloaded|capacity|unavailable/i;

export function whyFailed(error: unknown): Why {
	const text = String(error ?? "");
	return MISSING.test(text) ? "missing" : BUSY.test(text) ? "busy" : "broken";
}

export class ModelMemory {
	private known = new Map<string, Known>();
	private rest: RestPolicy;
	private file: string | undefined;

	constructor(rest: RestPolicy, models: string[], file?: string, now = Date.now()) {
		this.rest = rest;
		this.file = file;
		for (const id of models) this.known.set(id, { calls: 0, failures: 0, inARow: 0, restUntil: 0, why: null, could: 0, cached: 0 });
		if (!file || !existsSync(file)) return;
		for (const line of readFileSync(file, "utf8").split("\n")) {
			try {
				const e = JSON.parse(line) as Seen;
				if (e.at <= now) this.learn(e);
			} catch {
				// a half-written or foreign line teaches nothing
			}
		}
	}

	add(e: Seen): void {
		if (!this.known.has(e.model)) return;
		this.learn(e);
		if (this.file) appendFileSync(this.file, `${JSON.stringify(e)}\n`);
	}

	private learn(e: Seen): void {
		const k = this.known.get(e.model);
		if (!k) return;
		k.calls += 1;
		if (!e.why) {
			Object.assign(k, { inARow: 0, restUntil: 0, why: null });
			k.could += e.could ?? 0;
			k.cached += Math.min(e.cached ?? 0, e.could ?? 0);
			return;
		}
		k.failures += 1;
		k.inARow += 1;
		k.why = e.why;
		const { first_s, most_s, missing_s } = this.rest;
		const seconds = e.why === "missing" ? missing_s : e.why === "slow" ? most_s : Math.min(first_s * 2 ** (k.inARow - 1), most_s);
		k.restUntil = e.at + seconds * 1000;
	}

	resting(model: string, now: number): boolean {
		return (this.known.get(model)?.restUntil ?? 0) > now;
	}

	/** The share of an already-seen prompt that this model has read from its cache so far. */
	cacheShare(model: string): number {
		const k = this.known.get(model);
		return k && k.could >= ENOUGH_TOKENS ? k.cached / k.could : 1;
	}

	/** What a session starts from, for its first record. */
	summary(now: number): Record<string, unknown> {
		return Object.fromEntries(
			[...this.known].map(([id, k]) => [id, { calls: k.calls, failures: k.failures, resting_s: Math.max(0, Math.round((k.restUntil - now) / 1000)), why: k.why, cache_share: this.cacheShare(id) }]),
		);
	}
}
