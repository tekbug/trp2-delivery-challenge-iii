"""One model call: the corrections of a mold we already paid for, to see what a change of the review does.

    PYTHONPATH=. python experiments/E014-a-change-while-live/correct_again.py <folder with conversation.jsonl and mold.json> <output folder>
"""

import asyncio
import json
import os
import sys
from pathlib import Path

from harness.__main__ import read_env_file
from harness.contract import World as WorldAccess
from harness.discovery import FACTORY_ONLY, Discovery, Interview, people_in
from harness.models import Purse, Upstream
from harness.mold import Answered, Draft, DraftStatement, Mold, unused
from harness.orders import OrderRun
from harness.serve import serving
from harness.store import Caps, Store
from harness.world import entering
from twin.desk import Desk
from twin.halden import TEN_EXAMPLES
from twin.server import World

ROOT = Path(__file__).resolve().parents[2]
FACTORY, APP = "mock-factory-token", "mock-app-token"


async def main(kept: Path, out: Path) -> None:
    read_env_file(ROOT / ".env")
    out.mkdir(parents=True, exist_ok=True)
    seed, purse = TEN_EXAMPLES.practice, Purse(0.06)
    store = Store(out / "h.db")
    async with serving(World(TEN_EXAMPLES, Desk(seed), Desk(seed), FACTORY, APP).app) as url:
        store.add_order(run_id="r", order_id="o-1", kind="new_product", product_id="p-1", client_name=TEN_EXAMPLES.client_name,
                        request_text=TEN_EXAMPLES.request_text, virtual_now=TEN_EXAMPLES.starts_at.isoformat(), model_gateway=None,
                        world=WorldAccess(mcp_url=f"{url}/mcp", factory_token=FACTORY, app_token=APP))
        run = OrderRun(store.order("r", "o-1"), store, Caps())
        for line in (kept / "conversation.jsonl").read_text().splitlines():
            run.keep_answer(Answered(**json.loads(line)))
        stage = Discovery(upstream=Upstream("https://openrouter.ai/api/v1", os.environ["OPEN_ROUTER_API_KEY"]), prices=ROOT / "router" / "prices.json",
                          keep=out, stop_file=ROOT / "var" / "STOP")
        asked = Interview(stage, run, purse)
        async with entering(f"{url}/mcp", FACTORY) as world:
            asked.talk.people |= people_in(await world.call("view"))
            tools = [t for t in await world.tools() if t["name"] not in FACTORY_ONLY]
        asked.setting = "\n".join([f"The client: {TEN_EXAMPLES.client_name}", "", "Their people:", *(f"- {p}: {who}" for p, who in asked.talk.people.items()),
                                   "", "The services the app may use:", *(f"- {t['name']}: {t.get('description') or ''}" for t in tools)])
        old = Mold.model_validate_json((kept / "mold.json").read_text())
        draft = Draft(purpose=old.purpose, cases=old.cases, statements=[
            DraftStatement(kind=s.kind, name=s.name, text=s.text, said_in=[w.ref for w in s.said], why=s.why, confirm_with="", confirm_question="") for s in old.statements])
        try:
            async with entering(f"{url}/mcp", FACTORY) as world:
                statements, cases, note = await asked._review(world, draft, old.statements)
            mold = old.model_copy(update={"statements": statements, "cases": cases, "unused": unused(asked.talk.said(), statements)})
            (out / "mold.json").write_text(mold.as_json())
            (out / "MOLD.md").write_text(mold.as_markdown())
            print(note or "corrected")
        finally:
            (out / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in purse.calls))
            print(purse.spent_usd, [(c["status"], c.get("output"), c.get("seconds")) for c in purse.calls])
    store.close()


asyncio.run(main(*map(Path, sys.argv[1:])))
