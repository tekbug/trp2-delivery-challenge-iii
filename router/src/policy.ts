import { readFileSync } from "node:fs";
import { parse } from "yaml";
import type { Advice, Features } from "./engines/types.ts";
import type { RestPolicy } from "./memory.ts";

type TierRef = number | "strongest";
interface Rule { id: string; why?: string; when?: Record<string, number | string>; by_tiers?: number; to_tier?: TierRef; trouble?: boolean }
interface Limits {
	cost_ceiling_per_task_usd: number;
	at_ceiling?: "stop" | "cheapest";
	least_reply_tokens?: number;
	reader_reply_tokens?: number;
	latency_target_per_call_s: number;
	rules?: { id: string; why?: string }[];
}
interface Floor { id: string; paths?: string[]; phase?: string; min_tier: TierRef; why?: string; re?: RegExp[] }
export type Effort = "session" | "off" | "minimal" | "low" | "medium" | "high" | "xhigh";

interface EffortPolicy {
	default: Effort;
	on_step_up_at_strongest: Effort;
	sticky?: boolean;
	why?: string;
}
interface NoSwitch { id: string; why?: string; when?: Record<string, number | string>; min_turns_between_switches?: number; max_switches_per_task?: number }
export interface SubtaskRule { id: string; trigger: "early_stop"; unless_phase?: string[]; to_tier: TierRef; effort: Effort; max_per_task: number; why?: string }

export interface Policy {
	version: string;
	models: { id: string; tier: number; note?: string }[];
	judge?: string;
	rest?: RestPolicy;
	compaction?: { summary: "facts" };
	first_change?: "strongest";
	when_routing_is_off: string;
	limits?: Limits;
	floors: Floor[];
	step_up: Rule[];
	step_down: Rule[];
	no_switch: NoSwitch[];
	effort?: EffortPolicy;
	subtasks: SubtaskRule[];
}

export function globToRegExp(glob: string): RegExp {
	const ANY_DIRS = "\u0000";
	const ANYTHING = "\u0001";
	const re = glob
		.replace(/[.+^${}()|[\]\\]/g, "\\$&")
		.replace(/\*\*\//g, ANY_DIRS)
		.replace(/\*\*/g, ANYTHING)
		.replace(/\*/g, "[^/]*")
		.replaceAll(ANY_DIRS, "(?:.*/)?")
		.replaceAll(ANYTHING, ".*");
	return new RegExp(`^${re}$`);
}

/** One model has several names: `anthropic/claude-opus-5-5` is `openrouter/anthropic/claude-opus-5.5:batch`. */
const sameModel = (a: string, b: string) => {
	const bare = (id: string) => id.slice(id.lastIndexOf("/") + 1).split(":")[0].toLowerCase().replace(/[^a-z0-9]/g, "");
	return bare(a) === bare(b);
};

export function loadPolicy(path: string): Policy {
	const p = parse(readFileSync(path, "utf8")) as Policy;
	if (!p?.version || !Array.isArray(p.models) || p.models.length === 0) throw new Error(`policy ${path}: needs version and at least one model`);
	if (!p.models.some((m) => m.id === p.when_routing_is_off)) throw new Error(`policy ${path}: when_routing_is_off must be one of models`);
	const builder = p.judge && p.models.find((m) => sameModel(m.id, p.judge!));
	if (builder) throw new Error(`policy ${path}: ${p.judge} is the judge, so ${builder.id} cannot be one of models`);
	for (const f of p.floors ?? []) {
		if (!f.paths && !f.phase) throw new Error(`policy ${path}: floor ${f.id} needs paths or a phase`);
		f.re = (f.paths ?? []).map(globToRegExp);
	}
	p.floors ??= [];
	p.step_up ??= [];
	p.step_down ??= [];
	p.no_switch ??= [];
	p.subtasks ??= [];
	for (const r of p.subtasks) {
		if (r.trigger !== "early_stop") throw new Error(`policy ${path}: sub-task rule ${r.id} has unknown trigger ${r.trigger}`);
		if (!(r.max_per_task >= 1)) throw new Error(`policy ${path}: sub-task rule ${r.id} needs max_per_task >= 1`);
	}
	return p;
}

export interface Decision {
	model: string;
	tier: number;
	effort: Effort;
	fired: string[];
	unmet: string[];
	stay: boolean;
}

function counterMet(when: Record<string, number | string> | undefined, f: Features): boolean {
	if (!when) return false;
	const map: Record<string, number | string> = {
		failing_test_runs_in_a_row: f.failingTestRunsInARow,
		failed_commands_in_a_row: f.failedCommandsInARow,
		turns_without_progress: f.turnsWithoutProgress,
		edits_to_same_region: f.maxSameRegionEdits,
		green_turns_in_a_row: f.greenTurnsInARow,
		exploring_turns: f.exploringTurns,
		slow_calls_in_a_row: f.slowCallsInARow,
		cache: f.cache,
		phase: f.phase,
	};
	return Object.entries(when).every(([k, v]) => (typeof v === "number" ? Number(map[k] ?? 0) >= v : map[k] === v));
}

export function applyPolicy(
	p: Policy,
	advice: Advice,
	f: Features,
	current: string | undefined,
	available: Set<string>,
	payback: (candidate: string) => boolean,
	callUsd?: (candidate: string) => number,
): Decision {
	const fired: string[] = [];
	const unmet: string[] = [];
	const pool = p.models.filter((m) => available.has(m.id)).sort((a, b) => a.tier - b.tier);
	if (pool.length === 0) throw new Error("no policy model has credentials");
	const tierOf = (id?: string) => p.models.find((m) => m.id === id)?.tier ?? null;
	const curTier = tierOf(current);
	const strongest = pool[pool.length - 1].tier;
	const resolve = (t: TierRef) => (t === "strongest" ? strongest : t);

	let target = advice.tier;

	let steppedUp = false;
	let troubled = false;
	for (const r of p.step_up) {
		if (counterMet(r.when, f)) {
			if (r.trouble === false && curTier === strongest) continue;
			target = Math.max(target, r.to_tier !== undefined ? resolve(r.to_tier) : (curTier ?? 0) + (r.by_tiers ?? 1));
			fired.push(r.id);
			steppedUp = true;
			if (r.to_tier === undefined && r.trouble !== false) troubled = true;
		}
	}
	if (!steppedUp) {
		for (const r of p.step_down) {
			if (counterMet(r.when, f) && curTier !== null) {
				target = Math.min(target, curTier - (r.by_tiers ?? 1));
				fired.push(r.id);
			}
		}
	}

	let floorTier = -1;
	let floorTierInPolicy = -1;
	const strongestInPolicy = Math.max(...p.models.map((m) => m.tier));
	let pathFloor = -1;
	for (const fl of p.floors) {
		const byPath = f.pathsTouched.some((path) => fl.re?.some((re) => re.test(path)));
		const byPhase = fl.phase !== undefined && fl.phase === f.phase;
		if (byPath || byPhase) {
			floorTier = Math.max(floorTier, resolve(fl.min_tier));
			floorTierInPolicy = Math.max(floorTierInPolicy, fl.min_tier === "strongest" ? strongestInPolicy : fl.min_tier);
			if (byPath) pathFloor = Math.max(pathFloor, resolve(fl.min_tier));
			fired.push(fl.id);
		}
	}
	if (floorTier > target) target = floorTier;

	let pick = pool.find((m) => m.tier >= target) ?? pool[pool.length - 1];
	if (pick.tier < floorTierInPolicy) unmet.push(`FLOOR-UNMET(min ${floorTierInPolicy}, best ${pick.tier})`);

	const switching = current !== undefined && pick.id !== current && available.has(current);
	const currentMeetsFloor = curTier !== null && curTier >= floorTier;
	const movingUp = curTier !== null && pick.tier > curTier;
	if (switching && currentMeetsFloor && !steppedUp && !movingUp) {
		const hold = (id: string) => {
			fired.push(id);
			pick = pool.find((m) => m.id === current) ?? pick;
		};
		const dwell = p.no_switch.find((r) => r.min_turns_between_switches !== undefined);
		const maxSw = p.no_switch.find((r) => r.max_switches_per_task !== undefined);
		const midSequence = p.no_switch.find((r) => r.id === "HOLD-MID-TOOL-SEQUENCE");
		if (f.reason === "continuation" && midSequence && (!midSequence.when || counterMet(midSequence.when, f))) hold(midSequence.id);
		else if (dwell && f.switches > 0 && f.turnsSinceSwitch < (dwell.min_turns_between_switches ?? 0)) hold(dwell.id);
		else if (maxSw && f.switches >= (maxSw.max_switches_per_task ?? Infinity)) hold(maxSw.id);
		else if (p.no_switch.some((r) => r.id === "HOLD-NO-PAYBACK") && !payback(pick.id)) hold("HOLD-NO-PAYBACK");
	}

	const ceiling = p.limits?.cost_ceiling_per_task_usd;
	const capped = p.limits?.at_ceiling !== "stop" && ceiling !== undefined && callUsd !== undefined && f.spentUsd + callUsd(pick.id) > ceiling;
	if (capped) {
		const least = pool.find((m) => m.tier >= pathFloor) ?? pool[pool.length - 1];
		if (least.tier < pick.tier) pick = least;
		fired.push("LIMIT-COST-CEILING");
	}

	let effort = p.effort?.default ?? "session";
	if (p.effort && troubled && !capped && pick.tier === strongest && curTier === strongest) {
		effort = p.effort.on_step_up_at_strongest;
		fired.push("UP-EFFORT");
	} else if (p.effort?.sticky && f.lastEffort === p.effort.on_step_up_at_strongest && pick.id === current) {
		effort = f.lastEffort;
	} else if (p.effort && f.lastEffort === p.effort.on_step_up_at_strongest && effort !== f.lastEffort) {
		fired.push("DOWN-EFFORT");
	}

	return { model: pick.id, tier: pick.tier, effort, fired, unmet, stay: pick.id === current };
}
