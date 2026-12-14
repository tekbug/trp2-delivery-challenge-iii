import { readFileSync } from "node:fs";

const read = (name) => JSON.parse(readFileSync(new URL(`../data/${name}.json`, import.meta.url), "utf8"));

export function openStore(data = { members: read("members"), tools: read("tools"), loans: read("loans") }) {
	const member = new Map(data.members.map((m) => [m.number, m]));
	const tool = new Map(data.tools.map((t) => [t.number, t]));
	return {
		members: () => data.members,
		tools: () => data.tools,
		loans: () => data.loans,
		member: (number) => member.get(number),
		tool: (number) => tool.get(number),
		/** The tools that are out of the shed now. */
		toolsOut: () => new Set(data.loans.filter((l) => !l.returned).flatMap((l) => l.tools)),
	};
}
