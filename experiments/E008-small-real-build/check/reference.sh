#!/bin/sh
# One right answer, to prove the checks can be passed. Run in a copy of the project.
cat > src/pages/late.mjs <<'JS'
import { addDays, daysBetween } from "../dates.mjs";
import { esc, page, table } from "../html.mjs";

export function late(store, { today }) {
	const loans = store.loans().filter((l) => !l.returned).map((l) => {
		const due = addDays(l.from, store.member(l.member).volunteer ? 28 : 14);
		return { ...l, due, days: daysBetween(due, today) };
	}).filter((l) => l.days > 0).sort((a, b) => b.days - a.days || a.member - b.member);
	const count = new Map();
	for (const l of loans) count.set(l.member, (count.get(l.member) ?? 0) + 1);
	const rows = loans.map((l) => [l.member, esc(store.member(l.member).name) + (count.get(l.member) >= 3 ? " No more loans" : ""), l.tools.map((n) => esc(store.tool(n).name)).join("; "), l.due, l.days]);
	return page("Late", (loans.length ? `<p>${count.size} members have something late.</p>` : "") + table(["Number", "Name", "Tools", "Due back", "Days late"], rows, "Nothing is late."));
}
JS
sed -i 's#^import { tools }#import { late } from "./pages/late.mjs";\nimport { tools }#; s#"/tools": tools }#"/tools": tools, "/late": late }#' src/server.mjs
sed -i 's#<a href="/tools">Tools</a>#<a href="/tools">Tools</a><a href="/late">Late</a>#' src/html.mjs
