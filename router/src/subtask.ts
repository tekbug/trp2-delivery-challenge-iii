import { spawn } from "node:child_process";
import { existsSync } from "node:fs";

export function taskText(branch: () => unknown[]): string {
	try {
		const first = (branch() as any[]).find((e) => e?.type === "message" && e.message?.role === "user");
		const c = first?.message?.content;
		if (typeof c === "string") return c;
		return (Array.isArray(c) ? c : []).filter((b: any) => b?.type === "text").map((b: any) => b.text).join("\n");
	} catch {
		return "";
	}
}

const textOf = (content: unknown): string =>
	typeof content === "string" ? content : (Array.isArray(content) ? content : []).filter((b: any) => b?.type === "text").map((b: any) => b.text).join("\n");

export function everythingSaidBefore(branch: readonly unknown[], firstKeptEntryId: string): { asked: string; said: string[] } {
	const at = (branch as any[]).findIndex((e) => e?.id === firstKeptEntryId);
	const messages = (at < 0 ? branch : branch.slice(0, at)).map((e: any) => (e?.type === "message" ? e.message : null));
	const texts = (role: string) => messages.filter((m) => m?.role === role).map((m) => textOf(m.content).trim()).filter(Boolean);
	return { asked: texts("user").join("\n\n"), said: texts("assistant").map((t) => t.replace(/\s+/g, " ").slice(0, 300)).slice(-20) };
}

export interface SpecFacts {
	task: string;
	filesRead: string[];
	filesChanged: string[];
	commands: { command: string; failed: boolean }[];
	commandsRun: number;
	commandsFailed: number;
	tests?: string;
	said?: string[];
}

const MAX_LISTED = 30;
const list = (xs: string[]) => (xs.length <= MAX_LISTED ? xs.join(", ") : `${xs.slice(0, MAX_LISTED).join(", ")} and ${xs.length - MAX_LISTED} more`);

export function buildSpec(f: SpecFacts): string {
	const done: string[] = [];
	if (f.filesRead.length) done.push(`- Files read: ${list(f.filesRead)}`);
	if (f.filesChanged.length) done.push(`- Files changed (the changes are in the working tree now): ${list(f.filesChanged)}`);
	if (f.commandsRun) {
		done.push(`- Commands run: ${f.commandsRun} (${f.commandsFailed} failed). The last ${f.commands.length}:`);
		for (const c of f.commands) done.push(`  - ${c.failed ? "failed" : "ok"}: ${c.command}`);
	}
	if (f.tests) done.push(`- Tests: ${f.tests}`);
	if (f.said?.length) done.push("- Said along the way:", ...f.said.map((t) => `  - ${t}`));
	if (!done.length) return f.task;
	return [f.task.trim(), "", "---", "Work on this task has already started in this workspace. What has been done so far:", ...done].join("\n");
}

export interface Usage {
	calls: number;
	input: number;
	cacheRead: number;
	cacheWrite: number;
	output: number;
	usd: number;
}
const noUsage = (): Usage => ({ calls: 0, input: 0, cacheRead: 0, cacheWrite: 0, output: 0, usd: 0 });

export interface ChildResult {
	ended: "finished" | "max_turns" | "max_usd" | "timeout" | "spawn_error";
	exitCode: number | null;
	signal: string | null;
	turns: number;
	usage: Usage;
	perModel: Record<string, Usage>;
	lastStop: string | null;
	finalText: string;
	seconds: number;
	stderrTail: string;
}

export function piInvocation(args: string[]): { command: string; args: string[] } {
	const override = process.env.ROUTER_PI_SCRIPT;
	if (override) return { command: process.execPath, args: [override, ...args] };
	const script = process.argv[1];
	if (script && existsSync(script)) return { command: process.execPath, args: [script, ...args] };
	return { command: "pi", args };
}

export function runChild(opts: { args: string[]; input: string; cwd: string; env: NodeJS.ProcessEnv; maxTurns: number; timeoutMs: number; maxUsd?: number }): Promise<ChildResult> {
	const started = Date.now();
	const r: ChildResult = { ended: "finished", exitCode: null, signal: null, turns: 0, usage: noUsage(), perModel: {}, lastStop: null, finalText: "", seconds: 0, stderrTail: "" };
	return new Promise((resolve) => {
		const inv = piInvocation(opts.args);
		let proc: ReturnType<typeof spawn>;
		try {
			proc = spawn(inv.command, inv.args, { cwd: opts.cwd, env: opts.env, stdio: ["pipe", "pipe", "pipe"] });
		} catch (err) {
			r.ended = "spawn_error";
			r.stderrTail = String(err);
			resolve(r);
			return;
		}
		let buffer = "";
		let done = false;
		const stop = (why: ChildResult["ended"]) => {
			if (r.ended === "finished") r.ended = why;
			proc.kill("SIGTERM");
			setTimeout(() => proc.kill("SIGKILL"), 5000).unref();
		};
		const timer = setTimeout(() => stop("timeout"), opts.timeoutMs);
		const onLine = (line: string) => {
			if (!line.trim()) return;
			let ev: any;
			try {
				ev = JSON.parse(line);
			} catch {
				return;
			}
			const m = ev?.type === "message_end" ? ev.message : null;
			if (m?.role !== "assistant" || r.ended !== "finished") return;
			const u = m.usage ?? {};
			const id = `${m.provider}/${m.model}`;
			const per = (r.perModel[id] ??= noUsage());
			for (const t of [r.usage, per]) {
				t.calls += 1;
				t.input += u.input ?? 0;
				t.cacheRead += u.cacheRead ?? 0;
				t.cacheWrite += u.cacheWrite ?? 0;
				t.output += u.output ?? 0;
				t.usd += u.cost?.total ?? 0;
			}
			r.turns += 1;
			r.lastStop = m.stopReason ?? null;
			const text = (Array.isArray(m.content) ? m.content : []).filter((b: any) => b?.type === "text").map((b: any) => b.text).join("\n");
			if (text.trim()) r.finalText = text.slice(0, 2000);
			if (r.turns >= opts.maxTurns) stop("max_turns");
			else if (opts.maxUsd !== undefined && r.usage.usd >= opts.maxUsd) stop("max_usd");
		};
		proc.stdout?.on("data", (d) => {
			const lines = (buffer + d.toString()).split("\n");
			buffer = lines.pop() ?? "";
			for (const l of lines) onLine(l);
		});
		proc.stderr?.on("data", (d) => {
			r.stderrTail = (r.stderrTail + d.toString()).slice(-2000);
		});
		const finish = (code: number | null, signal: NodeJS.Signals | null) => {
			if (done) return;
			done = true;
			clearTimeout(timer);
			if (buffer.trim()) onLine(buffer);
			r.exitCode = code;
			r.signal = signal;
			r.seconds = (Date.now() - started) / 1000;
			resolve(r);
		};
		proc.on("close", finish);
		proc.on("error", (err) => {
			r.ended = "spawn_error";
			r.stderrTail = String(err);
			finish(null, null);
		});
		proc.stdin?.on("error", () => {});
		proc.stdin?.end(opts.input);
	});
}
