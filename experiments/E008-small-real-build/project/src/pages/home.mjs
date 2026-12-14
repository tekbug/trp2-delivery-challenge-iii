import { page } from "../html.mjs";

export function home(store) {
	const out = store.toolsOut().size;
	return page("Tool library", `<p>${store.tools().length} tools, ${out} of them out with members.</p>`);
}
