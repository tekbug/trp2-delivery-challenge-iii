#!/bin/sh
# Runs inside the container: one build with the real Pi, the real router and its real settings. $1 = what the models do.
set -e
mkdir -p /work /pi-agent /out/traces && cd /work
echo 'export const add = () => 0;' > add.mjs
printf 'import test from "node:test";\nimport assert from "node:assert";\nimport { add } from "./add.mjs";\ntest("adds", () => assert.equal(add(2, 3), 5));\n' > add.test.mjs
for i in 0 1 2 3 4 5 6 7; do node -e 'for (let i = 0; i < 700; i++) console.log(`Rule ${i}: an item of kind ${i % 17} may be kept ${i % 30} days.`)' > rules$i.txt; done
node /e/fake_models.mjs /out/requests.jsonl "$1" &
sleep 1
node -e '
const fs = require("fs"), read = (f) => JSON.parse(fs.readFileSync(f));
const models = read("/router/models.json"), settings = read("/router/settings.json"), short = Number(process.env.SHORTEN_AT || 0);
models.providers.openrouter.baseUrl = "http://127.0.0.1:8080/v1";
for (const m of models.providers.openrouter.models) m.baseUrl = "http://127.0.0.1:8080/v1";
if (short) settings.compaction.reserveTokens = 200000 - short;
fs.writeFileSync("/pi-agent/models.json", JSON.stringify(models));
fs.writeFileSync("/pi-agent/settings.json", JSON.stringify(settings));'
export OPENROUTER_API_KEY=gateway-key ROUTER_TRACE_DIR=/out/traces ROUTER_MEMORY=/memory/models.jsonl PI_OFFLINE=1 PI_CODING_AGENT_DIR=/pi-agent
echo "Make add() return the sum, then run the tests." |
  timeout 100 pi --print --mode json --no-session --extension /router/src/index.ts --provider router --model auto > /out/pi.jsonl 2> /out/pi.err && echo 0 > /out/exit || echo $? > /out/exit
node --test > /dev/null 2>&1 && echo passed > /out/verdict || echo failed > /out/verdict
