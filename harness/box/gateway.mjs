import { appendFileSync, readFileSync } from "node:fs";
import { createServer } from "node:http";

const [log, limit, ...models] = process.argv.slice(2);
const upstream = process.env.UPSTREAM_URL ?? "https://openrouter.ai/api/v1";
const isOpenRouter = upstream.toLowerCase().includes("openrouter.ai");
const prices = process.env.PRICES ? JSON.parse(readFileSync(process.env.PRICES, "utf8")).models : {};
const DEFAULT_PRICE = { input: 1.0, output: 4.0, cacheRead: 0.25 };
const quietMs = Number(process.env.QUIET_S ?? 60) * 1000;
let spent = 0;

function priced(model, usage) {
	if (typeof usage?.cost === "number") return usage.cost;
	if (!usage) return null;
	const p = (prices[`openrouter/${model}`] ?? prices[model])?.usd ?? DEFAULT_PRICE;
	const prompt = Number(usage.prompt_tokens ?? 0);
	const completion = Number(usage.completion_tokens ?? 0);
	const cached = Number(usage.prompt_tokens_details?.cached_tokens ?? 0);
	return ((prompt - cached) * p.input + cached * (p.cacheRead ?? p.input) + completion * p.output) / 1e6;
}

function usageIn(text) {
	const events = text.split("\n").filter((l) => l.startsWith("data: {") && l.includes('"usage"'));
	try {
		return events.length ? JSON.parse(events.at(-1).slice(6)) : JSON.parse(text);
	} catch {
		return {};
	}
}

// A call we cut off never says what it cost, so count what went out and came in, at three characters a token.
function atMost(model, sent, received) {
	return priced(model, { prompt_tokens: sent / 3, completion_tokens: received / 3 });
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
	const quiet = new AbortController();
	let timer;
	const heard = () => {
		clearTimeout(timer);
		timer = setTimeout(() => quiet.abort(), quietMs);
	};
	let received = 0;
	heard();
	try {
		const forward = isOpenRouter ? { ...body, usage: { include: true } } : body;
		const answer = await fetch(`${upstream}/chat/completions`, {
			method: "POST",
			headers: { authorization: `Bearer ${process.env.UPSTREAM_KEY ?? ""}`, "content-type": "application/json" },
			body: JSON.stringify(forward),
			signal: quiet.signal,
		});
		res.writeHead(answer.status, { "content-type": answer.headers.get("content-type") ?? "application/json" });
		let tail = "";
		for await (const part of answer.body) {
			res.write(part);
			const said = Buffer.from(part).toString();
			// OpenRouter sends comment lines to keep a line open while the model says nothing.
			if (!said.startsWith(":") || said.includes("data:")) {
				heard();
				received += said.length;
			}
			tail = (tail + said).slice(-20_000);
		}
		const { usage, provider } = usageIn(tail);
		const usd = priced(body.model, usage);
		spent += usd ?? 0;
		Object.assign(line, { status: answer.status, provider, prompt: usage?.prompt_tokens, cached: usage?.prompt_tokens_details?.cached_tokens, output: usage?.completion_tokens, usd });
	} catch (error) {
		if (quiet.signal.aborted) {
			const usd = atMost(body.model, text.length, received);
			spent += usd ?? 0;
			Object.assign(line, { status: "quiet", usd });
		} else line.status = String(error?.name);
		const message = `service unavailable: the model ${quiet.signal.aborted ? `said nothing for ${quietMs / 1000} seconds` : "broke off"}`;
		if (res.headersSent) res.write(`data: ${JSON.stringify({ error: { message, code: 503 } })}\n\n`);
		else res.writeHead(503, { "content-type": "application/json" }).write(JSON.stringify({ error: { message } }));
	} finally {
		clearTimeout(timer);
	}
	res.end();
	appendFileSync(log, `${JSON.stringify({ ...line, seconds: (Date.now() - started) / 1000 })}\n`);
}).listen(Number(process.env.GATEWAY_PORT ?? 8080), process.env.GATEWAY_HOST ?? "0.0.0.0", () => console.log("ready"));

if (process.env.LIFETIME_S) setTimeout(() => process.exit(0), Number(process.env.LIFETIME_S) * 1000).unref();
