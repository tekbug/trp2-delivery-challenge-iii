import type { Advice, Engine, Features } from "./types.ts";

const STRONGEST = 99;

export const rulesEngine: Engine = {
	name: "rules",
	suggest(f: Features): Advice {
		const why: string[] = [];

		if (f.turnsWithoutProgress >= 4 || f.maxSameRegionEdits >= 3 || f.failingTestRunsInARow >= 1 || f.failedCommandsInARow >= 2) {
			why.push(
				`trouble: ${f.failingTestRunsInARow} failing test runs, ${f.failedCommandsInARow} failed commands in a row, ` +
					`${f.turnsWithoutProgress} turns without progress, ${f.maxSameRegionEdits} edits to one region`,
			);
			return { tier: STRONGEST, effort: "high", confidence: 0.7, why };
		}
		if (f.phase === "working") {
			why.push("working: edits and diagnosis go to the strongest model");
			return { tier: STRONGEST, effort: "medium", confidence: 0.8, why };
		}
		if (f.phase === "verified") {
			why.push(`verified: tests pass after the last edit (${f.greenTurnsInARow} green turns)`);
			return { tier: 1, effort: "low", confidence: 0.6, why };
		}
		why.push(`exploring: reading the code (${f.exploringTurns} turns so far)`);
		return { tier: 0, effort: "low", confidence: 0.6, why };
	},
};
