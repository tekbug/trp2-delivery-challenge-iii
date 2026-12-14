#!/bin/sh
# Runs inside the container: one real build. $1 = provider, $2 = model, $3 = effort. The key is not here: the gateway outside holds it.
mkdir -p /pi-agent /out/router && cd /work
node -e '
const fs = require("fs"), read = (f) => JSON.parse(fs.readFileSync(f)), models = read("/router/models.json"), url = process.env.GATEWAY;
models.providers.openrouter.baseUrl = url;
for (const m of models.providers.openrouter.models) m.baseUrl = url;
fs.writeFileSync("/pi-agent/models.json", JSON.stringify(models));
fs.copyFileSync("/router/settings.json", "/pi-agent/settings.json");'
export OPENROUTER_API_KEY=held-by-the-gateway ROUTER_TRACE_DIR=/out/router ROUTER_MEMORY=/out/models.jsonl PI_OFFLINE=1 PI_CODING_AGENT_DIR=/pi-agent
timeout 900 pi --print --mode json --no-session --extension /router/src/index.ts --provider "$1" --model "$2" --thinking "$3" < /e/order.txt > /out/pi.jsonl 2> /out/pi.err
echo $? > /out/exit
