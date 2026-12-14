// Stands between the agent's container and OpenRouter. It holds the key, so the agent never sees one; it lets through only
// the listed models; and it stops at a spending limit, whatever the agent or the router does.
//   OPEN_ROUTER_API_KEY=... node gateway.mjs <log file> <limit in dollars> <model> [<model> ...]     prints its port
import { appendFileSync } from "node:fs";
import { createServer } from "node:http";

const [log, limit, ...models] = process.argv.slice(2);
let spent = 0;

createServer(async (req, res) => {
	const started = Date.now();
	const refuse = (status, message) => res.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify({ error: { message } }));
	if (req.method !== "POST" || req.url !== "/v1/chat/completions") return refuse(404, "not here");
	let text = "";
	for await (const part of req) text += part;
	const body = JSON.parse(text);
	if (!models.includes(body.model)) return refuse(403, "this model is not allowed");
	if (spent >= Number(limit)) return refuse(402, "out of budget at the gateway");
	const line = { model: body.model, effort: body.reasoning?.effort ?? null };
	try {
		const answer = await fetch("https://openrouter.ai/api/v1/chat/completions", {
			method: "POST",
			headers: { authorization: `Bearer ${process.env.OPEN_ROUTER_API_KEY}`, "content-type": "application/json" },
			body: JSON.stringify({ ...body, usage: { include: true } }),
		});
		res.writeHead(answer.status, { "content-type": answer.headers.get("content-type") ?? "application/json" });
		let tail = "";
		for await (const part of answer.body) {
			res.write(part);
			tail = (tail + Buffer.from(part).toString()).slice(-20_000);
		}
		const last = tail.split("\n").filter((l) => l.startsWith("data: {") && l.includes('"usage"')).at(-1);
		const { usage, provider } = last ? JSON.parse(last.slice(6)) : {};
		spent += usage?.cost ?? 0;
		Object.assign(line, { status: answer.status, provider, prompt: usage?.prompt_tokens, cached: usage?.prompt_tokens_details?.cached_tokens, output: usage?.completion_tokens, usd: usage?.cost });
	} catch (error) {
		line.status = String(error?.name);
	}
	res.end();
	appendFileSync(log, `${JSON.stringify({ ...line, seconds: (Date.now() - started) / 1000 })}\n`);
}).listen(0, "127.0.0.1", function () {
	console.log(this.address().port);
});
