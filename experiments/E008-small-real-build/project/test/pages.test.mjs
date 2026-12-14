import assert from "node:assert/strict";
import { test } from "node:test";
import { handle } from "../src/server.mjs";

test("the home page counts the tools", () => assert.match(handle("/").html, /\d+ tools, \d+ of them out/));
test("the tools page says where a tool is", () => assert.match(handle("/tools").html, /In the shed/));
test("an unknown page is not found", () => assert.equal(handle("/nothing").status, 404));
test("a day that does not exist is refused", () => assert.equal(handle("/?today=2026-02-30").status, 400));
