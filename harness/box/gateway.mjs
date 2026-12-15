import { appendFileSync, readFileSync } from "node:fs";
import { createServer } from "node:http";

const [log, limit, ...models] = process.argv.slice(2);
const upstream = process.env.UPSTREAM_URL ?? "https://openrouter.ai/api/v1";
const prices = process.env.PRICES ? JSON.parse(readFileSync(process.env.PRICES, "utf8")).models : {};
let spent = 0;

function priced(model, usage) {
	if (typeof usage?.cost === "number") return usage.cost;
	const p = (prices[`openrouter/${model}`] ?? prices[model])?.usd;
	if (!p || !usage) return null;
	const cached = usage.prompt_tokens_details?.cached_tokens ?? 0;
	return ((usage.prompt_tokens - cached) * p.input + cached * p.cacheRead + usage.completion_tokens * p.output) / 1e6;
}

function usageIn(text) {
	const events = text.split("\n").filter((l) => l.startsWith("data: {") && l.includes('"usage"'));
	try {
		return events.length ? JSON.parse(events.at(-1).slice(6)) : JSON.parse(text);
	} catch {
		return {};
	}
}

createServer(async (req, res) => {
	const started = Date.now();
	const refuse = (status, message) => res.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify({ error: { message } }));
	if (req.method !== "POST" || req.url !== "/v1/chat/completions") return refuse(404, "not here");
	let text = "";
	for await (const part of req) text += part;
	let body;
	try {
		body = JSON.parse(text);
	} catch {
		return refuse(400, "not JSON");
	}
	if (!models.includes(body.model)) return refuse(403, `${body.model} is not allowed`);
	if (spent >= Number(limit)) {
		appendFileSync(log, `${JSON.stringify({ model: body.model, status: 402, usd: 0, seconds: 0 })}\n`);
		return refuse(402, "out of budget at the gateway");
	}
	const line = { model: body.model, effort: body.reasoning?.effort ?? null };
	try {
		const answer = await fetch(`${upstream}/chat/completions`, {
			method: "POST",
			headers: { authorization: `Bearer ${process.env.UPSTREAM_KEY ?? ""}`, "content-type": "application/json" },
			body: JSON.stringify({ ...body, usage: { include: true } }),
		});
		res.writeHead(answer.status, { "content-type": answer.headers.get("content-type") ?? "application/json" });
		let tail = "";
		for await (const part of answer.body) {
			res.write(part);
			tail = (tail + Buffer.from(part).toString()).slice(-20_000);
		}
		const { usage, provider } = usageIn(tail);
		const usd = priced(body.model, usage);
		spent += usd ?? 0;
		Object.assign(line, { status: answer.status, provider, prompt: usage?.prompt_tokens, cached: usage?.prompt_tokens_details?.cached_tokens, output: usage?.completion_tokens, usd });
	} catch (error) {
		line.status = String(error?.name);
	}
	res.end();
	appendFileSync(log, `${JSON.stringify({ ...line, seconds: (Date.now() - started) / 1000 })}\n`);
}).listen(8080, "0.0.0.0", () => console.log("ready"));

if (process.env.LIFETIME_S) setTimeout(() => process.exit(0), Number(process.env.LIFETIME_S) * 1000).unref();
