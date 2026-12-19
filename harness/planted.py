"""Plants small bugs in a released app's rules, one at a time, and writes down which hidden checks catch each.

    python -m harness.planted <product_id> [<version> ...] [--work var/mock/<run>]

It works on a copy, after the run. The answers that the app's model gave without a bug are used again, so a bug costs no model money.
"""

import argparse
import ast
import asyncio
import copy
import hashlib
import json
import os
import tempfile
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from itertools import zip_longest
from pathlib import Path
from typing import Any

import httpx2
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Route

from .gate import ReleaseGate
from .judge import CheckSuite
from .models import Upstream
from .mold import Mold
from .practice import Sample
from .products import export_version
from .serve import serving
from .store import Store

RULES = "rules.py"
MOST_BUGS = 10
EDGES = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}


@dataclass(frozen=True)
class Bug:
    kind: str
    line: int
    was: str
    now: str
    source: str


class Replayed:
    """Gives a question that was asked before the answer it got then, and passes a new one on."""

    def __init__(self, upstream: Upstream):
        self.upstream = upstream
        self.usd = 0.0
        self._answers: dict[str, bytes] = {}
        self._one_at_a_time: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)
        self.app = Starlette(routes=[Route("/chat/completions", self._answer, methods=["POST"])])

    async def _answer(self, request: Request) -> Response:
        asked = await request.body()
        key = hashlib.sha256(asked).hexdigest()
        async with self._one_at_a_time[key]:
            if key not in self._answers:
                async with httpx2.AsyncClient(timeout=60) as http:
                    reply = await http.post(f"{self.upstream.url.rstrip('/')}/chat/completions", content=asked,
                                            headers={"Authorization": f"Bearer {self.upstream.key}", "Content-Type": "application/json"})
                if reply.status_code != 200 or "error" in (said := reply.json()):
                    return Response(reply.content, reply.status_code, media_type="application/json")
                self.usd += (said.get("usage") or {}).get("cost") or 0
                self._answers[key] = reply.content
        return Response(self._answers[key], media_type="application/json")


def bugs_in(source: str, most: int = MOST_BUGS) -> list[Bug]:
    """Bugs of every kind in turn, and those of one kind spread over the whole file."""
    tree = ast.parse(source)
    by_kind: dict[str, list[Bug]] = defaultdict(list)
    for kind, place, at, other in _changes(tree):
        changed = copy.deepcopy(tree)
        node = _at(changed, place)
        was = ast.unparse(node).splitlines()[0]
        other(node)
        by_kind[kind].append(Bug(kind, at, was, ast.unparse(node).splitlines()[0], ast.unparse(changed)))
    share = -(-most // max(len(by_kind), 1))
    spread = [[bugs[int(i * len(bugs) / min(share, len(bugs)))] for i in range(min(share, len(bugs)))] for bugs in by_kind.values()]
    return [bug for turn in zip_longest(*spread) for bug in turn if bug][:most]


def _changes(tree: ast.Module) -> Iterator[tuple[str, int, int, Any]]:
    """Each change as its kind, the number of its node in the tree, the line, and what makes it."""
    top = {id(node) for node in tree.body}
    for place, node in enumerate(ast.walk(tree)):
        if isinstance(node, ast.Compare) and type(node.ops[0]) in EDGES:
            yield "a limit that is off by one", place, node.lineno, lambda n: n.ops.__setitem__(0, EDGES[type(n.ops[0])]())
        if isinstance(node, ast.If) and not node.orelse and isinstance(node.body[-1], (ast.Return, ast.AugAssign, ast.Assign)):
            yield "a rule that never applies", place, node.lineno, lambda n: setattr(n, "test", ast.Constant(False))
        if isinstance(node, ast.BoolOp) and not isinstance(node.values[-1], (ast.Constant, ast.List, ast.Dict)):
            yield "'and' and 'or' mixed up", place, node.lineno, lambda n: setattr(n, "op", ast.Or() if isinstance(n.op, ast.And) else ast.And())
        if id(node) in top and isinstance(node, ast.Assign) and (number := _number(node.value)) is not None:
            yield "a wrong number", place, node.lineno, lambda n, number=number: _renumber(n, number)


def _number(value: ast.expr) -> ast.Constant | None:
    if isinstance(value, ast.Call) and getattr(value.func, "id", "") == "Decimal" and value.args:
        value = value.args[0]
        return value if isinstance(value, ast.Constant) and str(value.value).replace(".", "", 1).isdigit() else None
    return value if isinstance(value, ast.Constant) and isinstance(value.value, (int, float)) and not isinstance(value.value, bool) else None


def _renumber(node: ast.Assign, number: ast.Constant) -> None:
    more = number.value + max(1, number.value // 10) if isinstance(number.value, int) else type(number.value)(round(float(number.value) * 1.1, 4))
    target = node.value.args[0] if isinstance(node.value, ast.Call) else node.value
    target.value = more


def _at(tree: ast.Module, place: int) -> Any:
    return next(node for i, node in enumerate(ast.walk(tree)) if i == place)


async def micro_mutate(*, repo_path: Path, version: str, suite: CheckSuite, gate: ReleaseGate, services: list[dict[str, Any]],
                       mold: Mold, samples: list[Sample], model_url: str, model_key: str, model_names: tuple[str, ...],
                       most: int = 3) -> list[str]:
    """Fast pre-release check of the Judge's money-moving checks against up to `most` AST mutations in `rules.py`.
    Returns ONLY general mutation kinds that survived (never source code, so the Examiner stays strictly black-box)."""
    rules_path = repo_path / RULES
    money_checks = [c for c in suite.checks if c.moves_money]
    if most <= 0 or not rules_path.is_file() or not money_checks:
        return []
    money_suite = suite.model_copy(update={"checks": money_checks})
    try:
        mutants = bugs_in(rules_path.read_text(encoding="utf-8"), most)
    except SyntaxError:
        return []
    if not mutants:
        return []
    survivors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="micro-mutate-") as tmp:
        import shutil
        app = Path(tmp) / "app"
        shutil.copytree(repo_path, app, symlinks=True, ignore=shutil.ignore_patterns(".git"))
        test_gate = ReleaseGate(money_repeats=2, delivery_timeout_s=gate.delivery_timeout_s, at_once=gate.at_once, model_patience_s=gate.model_patience_s)
        async def check_one(bug: Bug) -> str | None:
            (app / RULES).write_text(bug.source, encoding="utf-8")
            report = await test_gate.evaluate(
                suite=money_suite, services=services, repo_path=app, version=version, mold=mold,
                model_url=model_url, model_key=model_key, model_names=model_names, samples=samples,
            )
            if not report.environment_error and report.passed_count == report.total:
                return bug.kind
            return None
        if model_url:
            replayed = Replayed(Upstream(model_url, model_key))
            async with serving(replayed.app) as replay_url:
                model_url, model_key = replay_url, "replayed"
                for bug in mutants:
                    if survived := await check_one(bug):
                        survivors.append(survived)
        else:
            for bug in mutants:
                if survived := await check_one(bug):
                    survivors.append(survived)
    return list(dict.fromkeys(survivors))


async def plant(*, repo_path: Path, commit: str, version: str, suite: CheckSuite, gate: ReleaseGate, upstream: Upstream, model_names: tuple[str, ...],
                most: int = MOST_BUGS, say=print) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        app = export_version(repo_path, commit, Path(tmp) / "app")
        rules = app / RULES
        services, samples = json.loads((app / "services.json").read_text()), [Sample(**s) for s in json.loads((app / "samples.json").read_text())]
        mold = Mold.model_validate_json((app / "mold.json").read_text())
        model = Replayed(upstream)

        async with serving(model.app) as url:
            async def failing() -> dict[str, list[str]] | None:
                report = await gate.evaluate(suite=suite, services=services, repo_path=app, version=version, mold=mold, model_url=url, model_key="replayed",
                                             model_names=model_names, samples=samples)
                return None if report.environment_error else {r.check_id: r.covers_rules for r in report.results if not r.passed}

            before = await failing()
            if before is None:
                raise RuntimeError("the app does not start, so nothing can be learned from it")
            found = []
            for bug in bugs_in(rules.read_text(), most):
                rules.write_text(bug.source)
                failed = await failing()
                caught_by = {check: covers for check, covers in (failed or {}).items() if check not in before}
                found.append({k: v for k, v in asdict(bug).items() if k != "source"} | {"app_started": failed is not None, "caught_by": caught_by})
                say(f"line {bug.line}: {bug.was} -> {bug.now}: {', '.join(caught_by) or ('nothing caught it' if failed is not None else 'the app did not start')}")
    ran = [b for b in found if b["app_started"]]
    return {"product": suite.product_id, "version": version, "commit": commit, "checks": len(suite.checks), "failed_without_a_bug": [*before], "planted": len(ran),
            "caught": sum(bool(b["caught_by"]) for b in ran), "model_usd": round(model.usd, 6), "bugs": found}


async def main(product_id: str, versions: list[str], work: Path | None = None) -> None:
    from .__main__ import OPENROUTER_URL, ROOT, read_env_file
    from .pipeline import DEFAULT_LIVE_MODELS

    read_env_file(ROOT / ".env")
    work = work or ROOT / "var"
    store = Store(work / "harness.db")
    upstream = Upstream(OPENROUTER_URL, os.environ["OPEN_ROUTER_API_KEY"])
    try:
        for released in store.released(product_id):
            if versions and released["version"] not in versions:
                continue
            folder = work / "checks" / product_id / f"v{released['version']}"
            record = await plant(repo_path=work / "repos" / product_id, commit=released["commit_sha"], version=released["version"], gate=ReleaseGate(), upstream=upstream,
                                 suite=CheckSuite.model_validate_json((folder / "suite.json").read_text()), model_names=DEFAULT_LIVE_MODELS)
            (folder / "planted.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
            print(f"version {record['version']}: {record['caught']} of {record['planted']} planted bugs caught, ${record['model_usd']:.4f} of model money")
    finally:
        store.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="python -m harness.planted", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("product_id")
    parser.add_argument("version", nargs="*")
    parser.add_argument("--work", type=Path, help="the folder of another run, such as a rehearsal's")
    chosen = parser.parse_args()
    asyncio.run(main(chosen.product_id, chosen.version, chosen.work))
