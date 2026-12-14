// The hidden checks. The agent never sees this file. Run with the product in /work.
import assert from "node:assert/strict";
import { test } from "node:test";
const { handle } = await import("/work/src/server.mjs");
const at = (day) => handle(`/late?today=${day}`);
const text = (html) => html.replace(/<style>[\s\S]*?<\/style>/g, "").replace(/<[^>]+>/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&#39;/g, "'").replace(/&amp;/g, "&").replace(/\s+/g, " ");
const rows = (day) => (at(day).html.match(/<tr[\s\S]*?<\/tr>/g) ?? []).map(text).filter((r) => /\b1\d\d\b/.test(r));
const who = (day) => rows(day).map((r) => r.match(/\b1\d\d\b/)[0]);

test("the last day is on time, the next day is late", () => {
	assert.ok(!who("2026-05-09").includes("102"));
	assert.ok(who("2026-05-10").includes("102"));
});
test("volunteers have 28 days", () => {
	assert.deepEqual(who("2026-05-09").filter((m) => m === "103"), ["103"]);
	assert.ok(!who("2026-05-09").includes("107"));
	assert.ok(who("2026-05-10").includes("107"));
});
test("the most overdue comes first, then the lower member number", () =>
	assert.deepEqual(who("2026-05-09"), ["104", "104", "112", "101", "103", "104", "111", "108"]));
test("days late and the day it was due", () => {
	const row = rows("2026-05-09").find((r) => r.includes("112"));
	assert.match(row, /2026-05-01/);
	assert.match(row, /\b8\b/);
});
test("every tool of a set is named", () => assert.match(rows("2026-05-09").find((r) => r.includes("101")), /Jigsaw.*Clamp set|Clamp set.*Jigsaw/));
test("members are counted, not loans and not names", () => assert.match(text(at("2026-05-09").html), /\b6\b/));
test("three late loans: no more loans, on each row, and for nobody else", () =>
	assert.deepEqual(rows("2026-05-09").map((r) => r.includes("No more loans")), [true, true, false, false, false, true, false, false]));
test("a returned loan is not late", () => assert.ok(!who("2026-05-09").includes("106")));
test("no phone numbers, and names are escaped", () => {
	assert.doesNotMatch(at("2026-05-09").html, /555-/);
	assert.doesNotMatch(at("2026-05-09").html, /Lena <3/);
});
test("nothing late", () => assert.match(text(at("2026-01-05").html), /Nothing is late\./));
test("the menu links to the page, and the other pages still work", () => {
	assert.match(handle("/").html, /href="\/late"/);
	assert.equal(handle("/tools").status, 200);
});
