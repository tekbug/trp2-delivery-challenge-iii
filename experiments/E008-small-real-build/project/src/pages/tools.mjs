import { esc, page, table } from "../html.mjs";

export function tools(store) {
	const out = store.toolsOut();
	const rows = [...store.tools()]
		.sort((a, b) => a.name.localeCompare(b.name))
		.map((t) => [esc(t.name), esc(t.kind), out.has(t.number) ? "Out" : "In the shed"]);
	return page("Tools", table(["Tool", "Kind", "Where"], rows));
}
