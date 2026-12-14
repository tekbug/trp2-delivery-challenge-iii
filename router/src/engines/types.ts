export type Effort = "off" | "minimal" | "low" | "medium" | "high" | "xhigh" | "max";

export interface Features {
	reason: "user" | "continuation" | "retry" | "direct";
	callIndex: number;
	turnIndex: number;
	prefixTokens: number;
	cache: "warm" | "cold";
	sinceLastCallS: number | null;
	currentTier: number | null;
	failedCommandsInARow: number;
	failingTestRunsInARow: number;
	turnsWithoutProgress: number;
	exploring: boolean;
	phase: "exploring" | "working" | "verified";
	exploringTurns: number;
	lastEffort: string;
	greenTurnsInARow: number;
	maxSameRegionEdits: number;
	switches: number;
	turnsSinceSwitch: number;
	pathsTouched: string[];
	spentUsd: number;
	slowCallsInARow: number;
}

export interface Advice {
	tier: number;
	effort: Effort;
	confidence: number;
	why: string[];
}

export interface Engine {
	name: string;
	suggest(f: Features): Advice;
}
