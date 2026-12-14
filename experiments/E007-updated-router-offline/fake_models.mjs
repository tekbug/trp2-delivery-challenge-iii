// A stand-in for OpenRouter with scripted answers. It costs nothing. Usage is counted from what was really sent, and a
// model "caches" what it saw in its last call.
//   node fake_models.mjs <log> '{"fail": {"<model>": 429}, "reads": 2}'
import { appendFileSync } from "node:fs";
import { createServer } from "node:http";

const [log, setup = "{}"] = process.argv.slice(2);
const { fail = {}, reads = 2 } = JSON.parse(setup);
const ERROR = { 404: "No endpoints found for this model.", 429: "Provider returned error: temporarily rate-limited upstream" };
const seen = {};
let step = 0;

createServer(async (req, res) => {
	let text = "";
	for await (const part of req) text += part;
	const body = JSON.parse(text || "{}");
	const status = fail[body.model] ?? 200;
	const prompt = Math.round(JSON.stringify(body.messages).length / 4);
	const first = JSON.stringify(body.messages.find((m) => m.role === "user")?.content ?? "");
	appendFileSync(log, `${JSON.stringify({ model: body.model, status, prompt, tools: (body.tools ?? []).length, first_user_message: first.slice(0, 3000) })}\n`);
	if (status !== 200) return res.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify({ error: { message: ERROR[status], code: status } }));

	const STEPS = [
		...Array.from({ length: reads }, (_, i) => ["read", { path: `/work/rules${i}.txt` }]),
		["write", { path: "/work/add.mjs", content: "export const add = (a, b) => a + b;\n" }],
		["bash", { command: "node --test" }],
	];
	const refused = JSON.stringify(body.messages.at(-1)).includes("This change was not made");
	if (refused) step--;
	const now = STEPS[step++];
	const cached = Math.min(seen[body.model] ?? 0, prompt);
	seen[body.model] = prompt;
	res.writeHead(200, { "content-type": "text/event-stream" });
	const send = (delta, finish_reason = null, more = {}) =>
		res.write(`data: ${JSON.stringify({ id: `c${step}`, object: "chat.completion.chunk", model: body.model, choices: [{ index: 0, delta, finish_reason }], ...more })}\n\n`);
	const say = `Step ${step}: the stock rules say items are kept 30 days.`;
	send(now ? { role: "assistant", content: say, tool_calls: [{ index: 0, id: `t${step}`, type: "function", function: { name: now[0], arguments: JSON.stringify(now[1]) } }] } : { role: "assistant", content: "Done." });
	send({}, now ? "tool_calls" : "stop", { usage: { prompt_tokens: prompt, completion_tokens: 100, total_tokens: prompt + 100, prompt_tokens_details: { cached_tokens: cached } } });
	res.end("data: [DONE]\n\n");
}).listen(8080, "127.0.0.1");
