#!/bin/sh
mkdir -p /pi-agent /out/router && cd /work
node -e '
const fs = require("fs"), read = (f) => JSON.parse(fs.readFileSync(f)), models = read("/router/models.json"), url = process.env.GATEWAY;
models.providers.openrouter.baseUrl = url;
for (const m of models.providers.openrouter.models) m.baseUrl = url;
fs.writeFileSync("/pi-agent/models.json", JSON.stringify(models));
fs.copyFileSync("/router/settings.json", "/pi-agent/settings.json");'
export OPENROUTER_API_KEY=held-by-the-gateway ROUTER_TRACE_DIR=/out/router ROUTER_MEMORY=/out/models.jsonl PI_OFFLINE=1 PI_CODING_AGENT_DIR=/pi-agent
timeout "$STAGE_SECONDS" pi --print --mode json --no-session --extension /router/src/index.ts --provider "$PI_PROVIDER" --model "$PI_MODEL" --thinking "$PI_THINKING" \
  < /out/prompt.txt > /out/pi.jsonl 2> /out/pi.err
echo $? > /out/exit
