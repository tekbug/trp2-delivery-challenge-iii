import { shellWrites } from "./shell.ts";

export interface Totals {
	usd: number;
	input: number;
	cacheRead: number;
	cacheWrite: number;
	output: number;
	calls: number;
}

export interface SessionState {
	sessionId: string;
	callIndex: number;
	turnIndex: number;
	lastModel?: string;
	lastCallEnd?: number;
	compactedSinceLastCall: boolean;
	prefixTokens: number;
	newToolChars: number;
	lastOutputTokens: number;
	slowCallsInARow: number;
	switches: number;
	turnsSinceSwitch: number;
	failedCommandsInARow: number;
	failingTestRunsInARow: number;
	turnsWithoutProgress: number;
	workStartedTurn: number | null;
	edits: number;
	testsPassedSinceEdit: boolean;
	reasoning: Map<string, { blocks: number; chars: number }>;
	kept: { toolCalls: number; textChars: number };
	lastEffort: string;
	greenTurnsInARow: number;
	maxSameRegionEdits: number;
	editRegions: Map<string, number>;
	pathsTouched: Set<string>;
	progressThisTurn: boolean;
	failureThisTurn: boolean;
	routingOff: boolean;
	subtasks: number;
	work: { read: Set<string>; changed: Set<string>; commands: { command: string; failed: boolean }[]; run: number; failed: number };
	lastAssistant: { model: string; stop: string; toolCalls: number } | null;
	perModel: Map<string, Totals>;
	totals: Totals;
}

export const emptyTotals = (): Totals => ({ usd: 0, input: 0, cacheRead: 0, cacheWrite: 0, output: 0, calls: 0 });

export function newState(sessionId: string): SessionState {
	return {
		sessionId,
		callIndex: 0,
		turnIndex: 0,
		compactedSinceLastCall: false,
		prefixTokens: 0,
		newToolChars: 0,
		lastOutputTokens: 0,
		slowCallsInARow: 0,
		switches: 0,
		turnsSinceSwitch: 0,
		failedCommandsInARow: 0,
		failingTestRunsInARow: 0,
		turnsWithoutProgress: 0,
		workStartedTurn: null,
		edits: 0,
		testsPassedSinceEdit: false,
		reasoning: new Map(),
		kept: { toolCalls: 0, textChars: 0 },
		lastEffort: "session",
		greenTurnsInARow: 0,
		maxSameRegionEdits: 0,
		editRegions: new Map(),
		pathsTouched: new Set(),
		progressThisTurn: false,
		failureThisTurn: false,
		routingOff: false,
		subtasks: 0,
		work: { read: new Set(), changed: new Set(), commands: [], run: 0, failed: 0 },
		lastAssistant: null,
		perModel: new Map(),
		totals: emptyTotals(),
	};
}

export type Phase = "exploring" | "working" | "verified";

export function phaseOf(s: SessionState): Phase {
	if (s.workStartedTurn === null) return "exploring";
	return s.edits > 0 && s.testsPassedSinceEdit ? "verified" : "working";
}

export function onAssistantMessage(s: SessionState, model: string, content: readonly Record<string, unknown>[]): void {
	for (const b of content) {
		if (b.type === "thinking") {
			const r = s.reasoning.get(model) ?? { blocks: 0, chars: 0 };
			r.blocks += 1;
			r.chars += String(b.thinking ?? "").length;
			s.reasoning.set(model, r);
		} else if (b.type === "text") s.kept.textChars += String(b.text ?? "").length;
		else if (b.type === "toolCall") s.kept.toolCalls += 1;
	}
}

export function resetLedger(s: SessionState, messages: readonly { model?: string; provider?: string; role?: string; content?: unknown }[]): void {
	s.reasoning = new Map();
	s.kept = { toolCalls: 0, textChars: 0 };
	for (const m of messages) {
		if (m.role === "assistant" && Array.isArray(m.content)) onAssistantMessage(s, `${m.provider}/${m.model}`, m.content as Record<string, unknown>[]);
	}
}

export function switchLosses(s: SessionState, to: string, warmPrefixTokens: number) {
	let blocks = 0;
	let chars = 0;
	const by: string[] = [];
	for (const [model, r] of s.reasoning) {
		if (model === to || r.blocks === 0) continue;
		blocks += r.blocks;
		chars += r.chars;
		by.push(model);
	}
	return {
		thinking_dropped: { blocks, chars, written_by: by },
		cached_tokens_lost: warmPrefixTokens,
		kept: { tool_calls: s.kept.toolCalls, visible_text_chars: s.kept.textChars },
	};
}

const TEST_COMMAND = /\b(pytest|py\.test|tox|nox|unittest|npm (run )?test|yarn test|pnpm test|jest|vitest|mocha|go test|cargo test|mvn test|node --test|gradle test|make test|rspec|phpunit)\b/;

/** Agents often pipe tests through tail or grep, and the pipe's exit code hides the failure. */
const TEST_FAILURE = /\b[1-9]\d* (?:failed|failures?|errors?)\b|\bFAILED\b|\bfail(?:ed|ures)?[ =:]+[1-9]/;

/** A test command that ran no test also exits with 0. */
const PASSING_TEST_BY_RUNNER: Record<string, string> = {
	"pytest, jest, vitest, mocha or cargo": String.raw`\b[1-9]\d* (?:tests? )?(?:passed|passing)\b`,
	"node --test": String.raw`^(?:#|ℹ) pass [1-9]`,
	"unittest": String.raw`^Ran [1-9]\d* tests? in`,
	"go test": String.raw`^ok\s+\S+\s+(?:\(cached\)|[\d.]+s)(?!.*no tests to run)`,
	"go test -v": String.raw`^--- PASS: `,
	"maven": String.raw`^Tests run: [1-9]`,
	"rspec": String.raw`\b[1-9]\d* examples?, 0 failures`,
	"phpunit": String.raw`^OK \([1-9]\d* tests?`,
};
const TEST_PASS = new RegExp(Object.values(PASSING_TEST_BY_RUNNER).join("|"), "m");

export function beginWork(s: SessionState): void {
	s.workStartedTurn ??= s.turnIndex;
}

export function onToolResult(s: SessionState, toolName: string, input: Record<string, unknown>, isError: boolean, text: string): void {
	const startWork = () => beginWork(s);
	if (toolName === "bash") {
		const command = String(input.command ?? "");
		// Pi sets isError on a non-zero exit and ends the output with "Command exited with code N".
		const failed = isError || /exit(?:ed)? (?:with )?code[: ]+[1-9]/i.test(text);
		s.failedCommandsInARow = failed ? s.failedCommandsInARow + 1 : 0;
		const writes = shellWrites(command);
		for (const p of writes.paths) s.pathsTouched.add(p);
		s.work.run += 1;
		if (failed) s.work.failed += 1;
		s.work.commands.push({ command: command.replace(/\s+/g, " ").trim().slice(0, 200), failed });
		if (s.work.commands.length > 5) s.work.commands.shift();
		if (writes.edits && !failed) for (const p of writes.paths) s.work.changed.add(p);
		if (writes.edits) {
			startWork();
			if (!failed) {
				s.progressThisTurn = true;
				s.edits += 1;
				s.testsPassedSinceEdit = false;
			}
		}
		if (TEST_COMMAND.test(command)) {
			startWork();
			if (failed || TEST_FAILURE.test(text)) {
				s.failingTestRunsInARow += 1;
				s.testsPassedSinceEdit = false;
				s.failureThisTurn = true;
			}
			else if (TEST_PASS.test(text)) {
				s.failingTestRunsInARow = 0;
				s.progressThisTurn = true;
				s.testsPassedSinceEdit = true;
			}
		}
		if (failed) s.failureThisTurn = true;
		return;
	}
	s.failedCommandsInARow = isError ? s.failedCommandsInARow + 1 : 0;
	const workPath = String(input.path ?? input.file_path ?? "").replace(/^\.\//, "");
	if (toolName === "read" && !isError && workPath) s.work.read.add(workPath);
	if ((toolName === "edit" || toolName === "write") && !isError && workPath) s.work.changed.add(workPath);
	if ((toolName === "edit" || toolName === "write") && !isError) {
		startWork();
		s.progressThisTurn = true;
		s.edits += 1;
		s.testsPassedSinceEdit = false;
		const path = String(input.path ?? input.file_path ?? "");
		const edits = Array.isArray(input.edits) ? (input.edits as Record<string, unknown>[]) : [];
		const anchor = String(edits[0]?.oldText ?? input.oldText ?? input.old_string ?? "").split("\n")[0].trim().slice(0, 60);
		const region = `${path}::${anchor}`;
		const n = (s.editRegions.get(region) ?? 0) + 1;
		s.editRegions.set(region, n);
		if (n > s.maxSameRegionEdits) s.maxSameRegionEdits = n;
	}
	if (isError) s.failureThisTurn = true;
}

export function onToolCall(s: SessionState, input: Record<string, unknown>): void {
	const path = input.path ?? input.file_path;
	if (typeof path === "string" && path.length > 0) s.pathsTouched.add(path.replace(/^\.\//, ""));
}

export function onTurnEnd(s: SessionState): void {
	s.turnIndex += 1;
	s.turnsSinceSwitch += 1;
	s.turnsWithoutProgress = s.workStartedTurn === null || s.progressThisTurn ? 0 : s.turnsWithoutProgress + 1;
	s.greenTurnsInARow = s.progressThisTurn && !s.failureThisTurn ? s.greenTurnsInARow + 1 : 0;
	s.progressThisTurn = false;
	s.failureThisTurn = false;
}
