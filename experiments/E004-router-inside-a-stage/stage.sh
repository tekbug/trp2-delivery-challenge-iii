#!/bin/sh
# Runs inside the container: one stage, as the harness would start it. $1 = the model Pi is given, $2 = a model the service does not offer.
set -e
mkdir -p /work /pi-agent /out/traces && cd /work
echo 'export const add = () => 0;' > add.mjs
printf 'import test from "node:test";\nimport assert from "node:assert";\nimport { add } from "./add.mjs";\ntest("adds", () => assert.equal(add(2, 3), 5));\n' > add.test.mjs
node /e/fake_models.mjs /out/requests.jsonl "$2" &
sleep 1
export SIMHOURS_MODEL_OPENAI_BASE_URL=http://127.0.0.1:8080/openai/v1 SIMHOURS_MODEL_ANTHROPIC_BASE_URL=http://127.0.0.1:8080/anthropic
cat > /pi-agent/models.json <<JSON
{"providers": {"anthropic": {"baseUrl": "$SIMHOURS_MODEL_ANTHROPIC_BASE_URL"}, "openrouter": {"baseUrl": "$SIMHOURS_MODEL_OPENAI_BASE_URL"}}}
JSON
export ANTHROPIC_API_KEY=gateway-key OPENROUTER_API_KEY=gateway-key ROUTER_POLICY=/out/policy.yaml ROUTER_TRACE_DIR=/out/traces PI_OFFLINE=1
echo "Make add() return the sum, then run the tests." |
  timeout 100 pi --print --mode json --no-session --extension /router/src/index.ts --provider "${1%%/*}" --model "${1#*/}" > /out/pi.jsonl 2> /out/pi.err && echo 0 > /out/exit || echo $? > /out/exit
node --test > /out/tests.txt 2>&1 && echo passed > /out/verdict || echo failed > /out/verdict
