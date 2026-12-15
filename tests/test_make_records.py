import json

import pytest

from harness.contract import Release, World
from harness.store import Caps, StageWork, Store
from scripts import make_records
from tests.conftest import NOW, WORLD

RUNS = [{"run_id": "run-1", "name": "shop", "title": "The shop", "by_hand": ["Pressed a button."]}]


@pytest.fixture
def kept(tmp_path):
    store = Store(tmp_path / "var" / "harness.db")
    store.add_order(run_id="run-1", order_id="order-1", kind="new_product", product_id="shop-1", client_name="Shop", request_text="An app.", world=World(**WORLD),
                    virtual_now=NOW, model_gateway=None)
    order = store.order("run-1", "order-1")
    for name, usd, commit in (("discovery", 0.1, ""), ("build", 0.25, "a" * 40)):
        stage_id = store.begin_stage(order, name, "pi", "small", 0.4, Caps())
        store.finish_stage(order, StageWork(cost_usd=usd, commit_sha=commit, stage_id=stage_id))
    store.switch_live(order, Release(product_id="shop-1", version="1", repo_url="https://example.test/shop", commit_sha="b" * 40,
                                     notes="Gate passed (3/3 checks). Nothing checks: M2 (R6)."), "http://127.0.0.1:1")
    store.add_delivery("shop-1", "TK-1", "ticket.created", NOW, {})
    store.close()
    (tmp_path / "records").mkdir()
    (tmp_path / "planning").mkdir()
    (tmp_path / "records" / "runs.json").write_text(json.dumps(RUNS))
    (tmp_path / "records" / "claims.md").write_text("It cost {{shop.usd}}: [RESULTS.md](RESULTS.md)\n<!-- gaps -->\n<!-- by hand -->\n<!-- open -->\n")
    (tmp_path / "planning" / "FAILURES.md").write_text("## Open\n\n| # | What | Cost | Step |\n| --- | --- | --- | --- |\n| F1 | It rains | A wet shop | 2 |\n\n")
    return tmp_path


def test_the_reports_add_up_and_hide_no_gap(kept):
    assert make_records.main(kept, check=False) == 0
    results, claims = (kept / "RESULTS.md").read_text(), (kept / "CLAIMS.md").read_text()
    assert "| **$0.3500** |" in results and "| order-1 | 1 | $0.3500 |" in results
    assert "It cost $0.35" in claims and "Pressed a button." in claims and "| It rains | A wet shop |" in claims
    assert "`bbbbbbb`, and no stage in the ledger made that commit" in claims and "is not in its product's repository" in claims
    assert "no hidden check covers: M2 (R6)." in claims
    assert "TK-1,ticket.created,,not finished," in (kept / "deliveries" / "run-1.csv").read_text()


def test_a_report_changed_by_hand_is_found(kept):
    make_records.main(kept, check=False)
    assert make_records.main(kept, check=True) == 0
    (kept / "RESULTS.md").write_text("All was free.")
    assert make_records.main(kept, check=True) == 1


def test_a_claim_needs_its_number_and_its_file(kept):
    for claim in ("{{shop.score}}", "[proof](nowhere.json)"):
        (kept / "records" / "claims.md").write_text(claim)
        with pytest.raises(SystemExit, match="no value|does not exist"):
            make_records.main(kept, check=False)
