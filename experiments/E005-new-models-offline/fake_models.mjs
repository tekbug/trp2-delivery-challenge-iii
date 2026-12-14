// A stand-in for the metered model service: the two kinds of address Sim Hours gives, with scripted answers. It costs nothing.
// The scripted agent reads five times, writes the file, runs the test, then says it is done.
import { createServer } from "node:http";
import { appendFileSync } from "node:fs";

const [log, missing = ""] = process.argv.slice(2);
const STEPS = [
	...Array.from({ length: 5 }, () => ["read", { path: "/work/add.mjs" }]),
	["write", { path: "/work/add.mjs", content: "export const add = (a, b) => a + b;\n" }],
	["bash", { command: "node --test" }],
];
const usage = { in: 4000, out: 200 };

createServer(async (req, res) => {
	let text = "";
	for await (const part of req) text += part;
	const body = JSON.parse(text || "{}");
	const claude = req.url.split("?")[0].endsWith("/messages");
	const key = (req.headers["x-api-key"] ?? req.headers.authorization ?? "").replace("Bearer ", "");
	const refused = body.model === missing;
	appendFileSync(log, JSON.stringify({ path: req.url, model: body.model, gateway_key_used: key === "gateway-key", refused, provider: body.provider ?? null, cache_marks: text.split("cache_control").length - 1, reasoning: body.reasoning ?? null }) + "\n");
	if (refused) return res.writeHead(404, { "content-type": "application/json" }).end(JSON.stringify({ error: { type: "not_found_error", message: `model ${body.model} is not offered` } }));

	const done = claude
		? body.messages.flatMap((m) => (Array.isArray(m.content) ? m.content : [])).filter((c) => c.type === "tool_result").length
		: body.messages.filter((m) => m.role === "tool").length;
	const step = STEPS[done];
	res.writeHead(200, { "content-type": "text/event-stream" });
	if (claude) {
		const send = (type, data) => res.write(`event: ${type}\ndata: ${JSON.stringify({ type, ...data })}\n\n`);
		send("message_start", { message: { id: `m${done}`, type: "message", role: "assistant", model: body.model, content: [], stop_reason: null, usage: { input_tokens: usage.in, output_tokens: 1 } } });
		send("content_block_start", { index: 0, content_block: step ? { type: "tool_use", id: `t${done}`, name: step[0], input: {} } : { type: "text", text: "" } });
		send("content_block_delta", { index: 0, delta: step ? { type: "input_json_delta", partial_json: JSON.stringify(step[1]) } : { type: "text_delta", text: "Done." } });
		send("content_block_stop", { index: 0 });
		send("message_delta", { delta: { stop_reason: step ? "tool_use" : "end_turn", stop_sequence: null }, usage: { output_tokens: usage.out } });
		send("message_stop", {});
	} else {
		const send = (delta, finish_reason = null, more = {}) =>
			res.write(`data: ${JSON.stringify({ id: `c${done}`, object: "chat.completion.chunk", model: body.model, choices: [{ index: 0, delta, finish_reason }], ...more })}\n\n`);
		send(step ? { role: "assistant", tool_calls: [{ index: 0, id: `t${done}`, type: "function", function: { name: step[0], arguments: JSON.stringify(step[1]) } }] } : { role: "assistant", content: "Done." });
		send({}, step ? "tool_calls" : "stop", { usage: { prompt_tokens: usage.in, completion_tokens: usage.out, total_tokens: usage.in + usage.out } });
		res.write("data: [DONE]\n\n");
	}
	res.end();
}).listen(8080, "127.0.0.1");
