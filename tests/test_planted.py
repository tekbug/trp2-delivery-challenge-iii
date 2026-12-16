import subprocess

import pytest

from harness.gate import ReleaseGate
from harness.home import Byline
from harness.models import Upstream
from harness.planted import bugs_in, plant
from harness.products import prepare_product_repo
from tests.test_gate import REFERENCE_APP, SERVICES, _mold, _suite

pytestmark = pytest.mark.anyio

RULES = """from decimal import Decimal

FEE = 10
RATE = Decimal("0.9")


def payout(paid: float, blocked: bool) -> float:
    if blocked:
        return 0
    if paid > 5000 and not blocked:
        return 5000
    return paid - FEE
"""
APP = REFERENCE_APP.replace("from base import", "from rules import payout\nfrom base import").replace('float(case["paid"]) - 10.0', 'payout(float(case["paid"]), False)')


def test_the_bugs_are_of_every_kind_and_each_changes_one_place():
    bugs = bugs_in(RULES)
    assert {(b.kind, b.was, b.now) for b in bugs} >= {
        ("a wrong number", "FEE = 10", "FEE = 11"), ("a wrong number", "RATE = Decimal('0.9')", "RATE = Decimal('0.99')"),
        ("a limit that is off by one", "paid > 5000", "paid >= 5000"), ("a rule that never applies", "if blocked:", "if False:"),
        ("'and' and 'or' mixed up", "paid > 5000 and (not blocked)", "paid > 5000 or not blocked")}
    assert len({b.source for b in bugs}) == len(bugs) and len(bugs_in(RULES, 2)) == 2


async def test_the_record_says_which_check_caught_which_bug(tmp_path):
    repo = tmp_path / "repos" / "p-1"
    prepare_product_repo(repo, mold=_mold(), services=SERVICES)
    (repo / "app.py").write_text(APP)
    (repo / "rules.py").write_text(RULES)
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    commit = Byline().commit(repo, "build: the app", 1)
    record = await plant(repo_path=repo, commit=commit, version="1", suite=_suite(), gate=ReleaseGate(), upstream=Upstream("http://127.0.0.1:9", "k"), model_names=("m",), say=lambda _: None)
    caught = {b["was"]: [*b["caught_by"]] for b in record["bugs"]}
    assert caught["FEE = 10"] == ["CHK-PAY"] and caught["RATE = Decimal('0.9')"] == [], "no check looks at a number that nothing uses"
    assert record["failed_without_a_bug"] == [] and record["planted"] == len(record["bugs"]) and record["caught"] == sum(map(bool, caught.values()))
    assert (repo / "rules.py").read_text() == RULES, "only a copy was changed"
