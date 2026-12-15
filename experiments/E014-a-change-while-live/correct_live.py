"""The correction step of discovery, again, for an order whose corrections were cut off. The harness must not be running."""

import asyncio
import os
import sys

from harness.__main__ import ROOT, read_env_file
from harness.discovery import FACTORY_ONLY, Discovery, Interview, people_in
from harness.models import Purse, Upstream
from harness.mold import Draft, DraftStatement, unused
from harness.orders import OrderRun
from harness.store import Caps, Store
from harness.world import entering


async def main(order_id: str) -> None:
    read_env_file(ROOT / ".env")
    store, purse = Store(ROOT / "var" / "harness.db", ROOT / "traces" / "live"), Purse(0.07)
    order = store.latest_order(order_id)
    run = OrderRun(order, store, Caps())
    old = run.mold()
    stage = Discovery(upstream=Upstream("https://openrouter.ai/api/v1", os.environ["OPEN_ROUTER_API_KEY"]), prices=ROOT / "router" / "prices.json",
                      keep=ROOT / "conversations", stop_file=ROOT / "var" / "STOP")
    asked = Interview(stage, run, purse)
    draft = Draft(purpose=old.purpose, cases=old.cases, statements=[
        DraftStatement(kind=s.kind, name=s.name, text=s.text, said_in=[w.ref for w in s.said], why=s.why, confirm_with="", confirm_question="") for s in old.statements])
    async with entering(order.world.mcp_url, order.world.factory_token) as world:
        asked.talk.people |= people_in(await world.call("view"))
        tools = [t for t in await world.tools() if t["name"] not in FACTORY_ONLY]
        asked.setting = "\n".join([f"The client: {order.client_name}", "", "Their people:", *(f"- {p}: {who}" for p, who in asked.talk.people.items()),
                                   "", "The services the app may use:", *(f"- {t['name']}: {t.get('description') or ''}" for t in tools)])
        statements, cases, note = await asked._review(world, draft, old.statements)
    statements = [s.model_copy(update={"id": f"M{i}"}) for i, s in enumerate(statements, 1)]
    mold = old.model_copy(update={"statements": statements, "cases": cases, "unused": unused(asked.talk.said(), statements)})
    print(note or "corrected", f"${purse.spent_usd:.4f}", len(run.answers()), "answers")
    if not note:
        store.db.execute("update molds set mold = ? where run_id = ? and order_id = ?", (mold.model_dump_json(), order.run_id, order.order_id))
        folder = ROOT / "conversations" / order.product_id / order.order_id
        (folder / "mold.json").write_text(mold.as_json())
        (folder / "MOLD.md").write_text(mold.as_markdown())
        before, told = {c.case: c for c in old.cases}, {s.id: s.text for s in old.statements}
        for c in cases:
            if before.get(c.case) != c:
                print("\nCASE", c.case, "\n  FIRST:", c.first, "\n  ELSE:", c.if_not_possible, "| ENDS:", c.ends)
        for s in statements:
            if told.get(s.id) != s.text:
                print("\n", s.id, s.name, s.kind, s.text)
    store.close()


asyncio.run(main(sys.argv[1]))
