#!/bin/sh
export WORK="${WORK:-/work}" OUT="${OUT:-/out}" ROUTER="${ROUTER:-/router}" PI_AGENT="${PI_AGENT:-/pi-agent}"
mkdir -p "$PI_AGENT" "$OUT/router" && cd "$WORK"
node -e '
const fs = require("fs"), { ROUTER, PI_AGENT, GATEWAY } = process.env, models = JSON.parse(fs.readFileSync(`${ROUTER}/models.json`));
models.providers.openrouter.baseUrl = GATEWAY;
for (const m of models.providers.openrouter.models) m.baseUrl = GATEWAY;
fs.writeFileSync(`${PI_AGENT}/models.json`, JSON.stringify(models));
fs.copyFileSync(`${ROUTER}/settings.json`, `${PI_AGENT}/settings.json`);'
export OPENROUTER_API_KEY=held-by-the-gateway ROUTER_TRACE_DIR="$OUT/router" ROUTER_MEMORY="$OUT/models.jsonl" PI_OFFLINE=1 PI_CODING_AGENT_DIR="$PI_AGENT"
timeout "$STAGE_SECONDS" pi --print --mode json --no-session --extension "$ROUTER/src/index.ts" --provider "$PI_PROVIDER" --model "$PI_MODEL" --thinking "$PI_THINKING" \
  < "$OUT/prompt.txt" > "$OUT/pi.jsonl" 2> "$OUT/pi.err"
echo $? > "$OUT/exit"
