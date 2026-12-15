"""One model call: the first draft of the mold, written again from an interview we already paid for, to see what a change of the writer's prompt does.

    PYTHONPATH=. python experiments/E014-a-change-while-live/draft_again.py <conversation.jsonl> <output folder>
"""

import asyncio
import json
import os
import sys
from pathlib import Path

from harness.__main__ import read_env_file
from harness.contract import World as WorldAccess
from harness.discovery import FACTORY_ONLY, WRITER, Discovery, Interview, people_in
from harness.models import Purse, Upstream
from harness.mold import Answered, Draft
from harness.orders import OrderRun
from harness.serve import serving
from harness.store import Caps, Store
from harness.world import entering
from twin.desk import Desk
from twin.halden import TEN_EXAMPLES
from twin.server import World

ROOT = Path(__file__).resolve().parents[2]
FACTORY, APP = "mock-factory-token", "mock-app-token"


async def main(interview: Path, out: Path) -> None:
    read_env_file(ROOT / ".env")
    out.mkdir(parents=True, exist_ok=True)
    seed, purse = TEN_EXAMPLES.practice, Purse(0.14)
    store = Store(out / "h.db")
    async with serving(World(TEN_EXAMPLES, Desk(seed), Desk(seed), FACTORY, APP).app) as url:
        store.add_order(run_id="r", order_id="o-1", kind="new_product", product_id="p-1", client_name=TEN_EXAMPLES.client_name,
                        request_text=TEN_EXAMPLES.request_text, virtual_now=TEN_EXAMPLES.starts_at.isoformat(), model_gateway=None,
                        world=WorldAccess(mcp_url=f"{url}/mcp", factory_token=FACTORY, app_token=APP))
        run = OrderRun(store.order("r", "o-1"), store, Caps())
        for line in interview.read_text().splitlines():
            run.keep_answer(Answered(**json.loads(line)))
        stage = Discovery(upstream=Upstream("https://openrouter.ai/api/v1", os.environ["OPEN_ROUTER_API_KEY"]), prices=ROOT / "router" / "prices.json",
                          keep=out, stop_file=ROOT / "var" / "STOP")
        asked = Interview(stage, run, purse)
        async with entering(f"{url}/mcp", FACTORY) as world:
            asked.talk.people |= people_in(await world.call("view"))
            tools = [t for t in await world.tools() if t["name"] not in FACTORY_ONLY]
        asked.setting = "\n".join([f"The client: {TEN_EXAMPLES.client_name}", "", "Their people:", *(f"- {p}: {who}" for p, who in asked.talk.people.items()),
                                   "", "The services the app may use:", *(f"- {t['name']}: {t.get('description') or ''}" for t in tools)])
        try:
            draft = await asked._write(WRITER, "Write the mold.", Draft, "the mold", least_tokens=4000)
            (out / "draft.json").write_text(draft.model_dump_json(indent=1))
        finally:
            (out / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in purse.calls))
            print(purse.spent_usd, [(c["status"], c.get("output"), c.get("seconds")) for c in purse.calls])
    store.close()


asyncio.run(main(*map(Path, sys.argv[1:])))
