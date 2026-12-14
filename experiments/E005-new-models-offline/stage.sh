#!/bin/sh
# Runs inside the container: the build stage with this week's settings. $1 = folder with models.json to use.
set -e
mkdir -p /work /pi-agent /out/traces && cd /work
echo 'export const add = () => 0;' > add.mjs
printf 'import test from "node:test";\nimport assert from "node:assert";\nimport { add } from "./add.mjs";\ntest("adds", () => assert.equal(add(2, 3), 5));\n' > add.test.mjs
node /e/fake_models.mjs /out/requests.jsonl &
sleep 1
node -e '
const c = JSON.parse(require("fs").readFileSync(process.argv[1]));
c.providers.openrouter = { baseUrl: "http://127.0.0.1:8080/v1", ...c.providers.openrouter };
require("fs").writeFileSync("/pi-agent/models.json", JSON.stringify(c));' "$1"
export OPENROUTER_API_KEY=gateway-key ROUTER_POLICY=/routing/policy.yaml ROUTER_PRICES=/routing/prices.json ROUTER_TRACE_DIR=/out/traces PI_OFFLINE=1
echo "Make add() return the sum, then run the tests." |
  timeout 100 pi --print --mode json --no-session --extension /router/src/index.ts --provider router --model auto > /out/pi.jsonl 2> /out/pi.err && echo 0 > /out/exit || echo $? > /out/exit
node --test > /dev/null 2>&1 && echo passed > /out/verdict || echo failed > /out/verdict
