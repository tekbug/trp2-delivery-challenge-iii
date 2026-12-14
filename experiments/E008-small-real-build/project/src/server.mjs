import { createServer } from "node:http";
import { isDay, todayIs } from "./dates.mjs";
import { esc, page } from "./html.mjs";
import { home } from "./pages/home.mjs";
import { tools } from "./pages/tools.mjs";
import { openStore } from "./store.mjs";

const PAGES = { "/": home, "/tools": tools };

/** An address such as "/tools?today=2026-05-09" in, { status, html } out. */
export function handle(url, store = openStore()) {
	const { pathname, searchParams } = new URL(url, "http://localhost");
	const today = searchParams.get("today") ?? todayIs();
	if (!isDay(today)) return { status: 400, html: page("That is not a day", `<p>Use a day such as 2026-05-09, not ${esc(today)}.</p>`) };
	const show = PAGES[pathname];
	if (!show) return { status: 404, html: page("Not found", "<p>There is no such page.</p>") };
	return { status: 200, html: show(store, { today, searchParams }) };
}

if (process.argv[1] === new URL(import.meta.url).pathname) {
	createServer((req, res) => {
		const { status, html } = handle(req.url);
		res.writeHead(status, { "content-type": "text/html; charset=utf-8" }).end(html);
	}).listen(Number(process.env.PORT ?? 3000));
}
