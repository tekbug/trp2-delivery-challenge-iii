import asyncio
import inspect
import json
import math
import re
import secrets
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import Response

from .base.store import canonical_json
from .deploy import DeployError, ProcessManager
from .judge import Assertion, CheckCase, CheckSuite, MockResponse, uncovered_rules, worked_out
from .mold import Mold
from .practice import Sample, other_spellings
from .serve import serving

UNAVAILABLE = "503"
MISSPELLED = "does not know the"


def _value_matches(actual: Any, expected: Any, *, tol: float = 0.01) -> bool:
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        if isinstance(actual, (int, float)) and not isinstance(actual, bool):
            return math.isclose(float(actual), float(expected), abs_tol=tol)
        return False
    if isinstance(expected, dict) and isinstance(actual, dict):
        return all(k in actual and _value_matches(actual[k], v, tol=tol) for k, v in expected.items())
    if isinstance(expected, str) and isinstance(actual, str):
        return actual.strip().casefold() == expected.strip().casefold()
    return actual == expected


def _args_subset(actual: dict[str, Any], expected: dict[str, Any]) -> bool:
    return all(k in actual and _value_matches(actual[k], v) for k, v in expected.items())


def _args_regex_match(actual: dict[str, Any], patterns: dict[str, str]) -> bool:
    for key, pattern in patterns.items():
        if key not in actual:
            return False
        if not re.search(pattern, str(actual[key]), re.IGNORECASE):
            return False
    return True


def _fits(args: dict[str, Any], a: Assertion) -> bool:
    try:
        amounts = {name: float(worked_out(formula)) for name, formula in a.amounts.items()}
    except ValueError:
        return False
    return _args_subset(args, a.args_contains | amounts) and _args_regex_match(args, a.args_regex)


class GateWorld:
    def __init__(self, services: list[dict[str, Any]], responses: list[MockResponse], *, app_token: str,
                 virtual_now: str = "2026-12-15T09:00:00Z", samples: list[Sample] | None = None):
        self._spellings = other_spellings(samples or [])
        self.misspelled: list[str] = []
        self.app_token = app_token
        self.virtual_now = virtual_now
        self._responses = list(responses)
        self._fail_left: dict[int, int] = {i: r.fail_first_503 for i, r in enumerate(self._responses)}
        self.all_calls: list[dict[str, Any]] = []
        self.side_effects: list[dict[str, Any]] = []
        self._done: dict[str, tuple[str, str, dict[str, Any]]] = {}

        mcp = MCPServer("gate-world")

        @mcp.tool()
        async def view() -> dict[str, Any]:
            """The gate world view."""
            self.all_calls.append({"tool": "view", "args": {}, "duplicate_key": False})
            return {"virtual_now": self.virtual_now}

        registered = {"view"}
        for svc in services:
            name = svc.get("name")
            if not isinstance(name, str) or not name or name in registered:
                continue
            registered.add(name)
            self._register_tool(mcp, name, svc.get("description") or name, svc.get("inputSchema") or {})

        inner = mcp.streamable_http_app(
            json_response=True,
            stateless_http=True,
            transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
        )

        async def app(scope, receive, send):
            if scope["type"] == "http":
                token = dict(scope["headers"]).get(b"authorization", b"").decode("latin-1").removeprefix("Bearer ")
                if token != self.app_token:
                    return await Response(status_code=401)(scope, receive, send)
            await inner(scope, receive, send)

        self.app = app

    def _register_tool(self, mcp: MCPServer, name: str, description: str, schema: dict[str, Any]) -> None:
        props = schema.get("properties") if isinstance(schema, dict) else {}
        param_names = list(props.keys()) if isinstance(props, dict) else []

        async def handler(**kwargs: Any) -> dict[str, Any]:
            passed = {k: v for k, v in kwargs.items() if v is not None}
            return self._invoke(name, passed)

        params = [
            inspect.Parameter(p, inspect.Parameter.KEYWORD_ONLY, default=None, annotation=Any)
            for p in param_names
        ]
        handler.__name__ = name
        handler.__signature__ = inspect.Signature(params, return_annotation=dict[str, Any])  # type: ignore[attr-defined]
        mcp.add_tool(handler, name=name, description=description)

    def _match_response(self, tool: str, args: dict[str, Any]) -> tuple[int | None, MockResponse | None]:
        best_idx: int | None = None
        best_score = -1
        for idx, resp in enumerate(self._responses):
            if resp.tool != tool:
                continue
            if _args_subset(args, resp.match_args) and len(resp.match_args) > best_score:
                best_idx = idx
                best_score = len(resp.match_args)
        return best_idx, (self._responses[best_idx] if best_idx is not None else None)

    def _invoke(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        idx, matched = self._match_response(tool, args)
        if idx is not None and self._fail_left.get(idx, 0) > 0:
            self._fail_left[idx] -= 1
            self.all_calls.append({"tool": tool, "args": args, "duplicate_key": False, "error": UNAVAILABLE})
            raise ToolError("503 Service Unavailable: try again")
        for name, value in args.items():
            if isinstance(value, str) and (taken := self._spellings.get((tool, name, value))):
                self.misspelled.append(f"{tool} {MISSPELLED} {name} {value!r} and knows {taken!r}")
                self.all_calls.append({"tool": tool, "args": args, "duplicate_key": False, "error": MISSPELLED})
                raise ToolError(f"{name}_unknown: {value}")
        key = args.get("idempotency_key")
        non_key_args = {k: v for k, v in args.items() if k != "idempotency_key"}
        if key is not None:
            if not isinstance(key, str) or not key.strip():
                raise ToolError("400 idempotency_key must not be empty")
            sig = canonical_json(non_key_args)
            if key in self._done:
                prev_tool, prev_sig, prev_res = self._done[key]
                if (prev_tool, prev_sig) != (tool, sig):
                    raise ToolError("409 idempotency_key already used for a different call")
                self.all_calls.append({"tool": tool, "args": args, "duplicate_key": True})
                return prev_res
        if matched is not None and matched.error:
            self.all_calls.append({"tool": tool, "args": args, "duplicate_key": False, "error": matched.error})
            raise ToolError(matched.error)
        result = dict(matched.response) if matched is not None else {"status": "done"}
        self.all_calls.append({"tool": tool, "args": args, "duplicate_key": False})
        if key is not None:
            self._done[key] = (tool, canonical_json(non_key_args), result)
            self.side_effects.append({"tool": tool, "args": args, "idempotency_key": key})
        return result


def evaluate_assertions(case: CheckCase, *, side_effects: list[dict[str, Any]], all_calls: list[dict[str, Any]],
                        replies: list[dict[str, Any]], sent_request_ids: list[str]) -> list[str]:
    failures: list[str] = []
    for reply in replies:
        if reply["http_status"] != 200:
            failures.append(f"delivery returned HTTP {reply['http_status']}")
        elif reply["status"] not in reply["expected_statuses"]:
            failures.append(f"delivery status {reply['status']!r} not in {reply['expected_statuses']}")

    for assertion in case.assertions:
        failures.extend(_check_one(assertion, side_effects=side_effects, all_calls=all_calls,
                                   sent_request_ids=sent_request_ids))
    return failures


def _check_one(a: Assertion, *, side_effects: list[dict[str, Any]], all_calls: list[dict[str, Any]],
               sent_request_ids: list[str]) -> list[str]:
    tried = [c for c in all_calls if c["tool"] == a.tool and not c.get("duplicate_key") and _fits(c["args"], a)]
    matched = [c for c in tried if c.get("error") != UNAVAILABLE]
    if a.kind == "tool_not_called":
        if matched:
            return [f"forbidden call of {a.tool} was made {len(matched)} time(s)"]
        return []
    if a.kind == "tool_called":
        min_c = 1 if a.min_count is None else a.min_count
        if len(matched) < min_c and not (matched and len(tried) >= min_c):
            return [f"expected {a.tool} at least {min_c} time(s), saw {len(matched)}"]
        if a.max_count is not None and len(matched) > a.max_count:
            return [f"expected {a.tool} at most {a.max_count} time(s), saw {len(matched)}"]
        return []
    if a.kind == "arg_matches":
        if not matched:
            return [f"no {a.tool} call matched expected arguments"]
        return []
    if a.kind == "idempotency_once":
        effects = [e for e in side_effects if e["tool"] == a.tool]
        if len(effects) != 1:
            return [f"expected exactly 1 side effect for {a.tool}, saw {len(effects)}"]
        key = str(effects[0].get("idempotency_key") or "")
        if not key or any(rid in key for rid in sent_request_ids if rid):
            return [f"{a.tool} used an unsafe idempotency_key"]
        return []
    return [f"unknown assertion kind {a.kind!r}"]


@dataclass(frozen=True)
class CheckOutcome:
    check_id: str
    title: str
    covers_rules: list[str]
    moves_money: bool
    is_safety: bool
    runs: int
    passed_runs: int
    passed: bool
    symptom: str
    details: list[str] = field(default_factory=list)
    calls: list[dict[str, Any]] = field(default_factory=list, repr=False)
    category: str = ""


@dataclass(frozen=True)
class GateReport:
    passed: bool
    total: int
    passed_count: int
    money_repeats: int
    environment_error: str
    uncovered_rules: list[str]
    results: list[CheckOutcome]
    symptoms: list[str]
    usd: float = 0.0
    tokens_in: int = 0
    tokens_out: int = 0
    skipped_checks: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "total": self.total,
            "passed_count": self.passed_count,
            "money_repeats": self.money_repeats,
            "environment_error": self.environment_error,
            "uncovered_rules": self.uncovered_rules,
            "symptoms": self.symptoms,
            "usd": self.usd,
            "skipped_checks": self.skipped_checks,
            "results": [
                {
                    "check_id": r.check_id,
                    "title": r.title,
                    "covers_rules": r.covers_rules,
                    "moves_money": r.moves_money,
                    "is_safety": r.is_safety,
                    "runs": r.runs,
                    "passed_runs": r.passed_runs,
                    "passed": r.passed,
                    "symptom": r.symptom,
                    "details": r.details,
                    "category": r.category,
                }
                for r in self.results
            ],
        }


CATEGORY_HINTS: dict[str, str] = {
    "reader": "Check the ModelFactReader schema descriptions and enum instructions so message facts are extracted consistently.",
    "adapter": "Check tool argument names, units, spellings, and defensive parsing of external service responses in app.py.",
    "safety": "A forbidden tool call was made; enforce policy/untrusted-text guardrails in rules.py before acting.",
    "idempotency": "Use a stable domain-keyed action_key (never request_id) so each side effect executes exactly once.",
    "rule": "Check the deterministic rule conditions, boundaries, and action selection in rules.py.",
}


def classify_failure(case: CheckCase, *, details: list[str], calls: list[dict[str, Any]], passed_runs: int, runs: int) -> str:
    """Deterministic fault-layer triage without leaking check payloads or literals."""
    if passed_runs == runs:
        return ""
    joined = "\n".join(details)
    if 0 < passed_runs < runs:
        return "reader"
    if "delivery returned HTTP 500" in joined or MISSPELLED in joined:
        return "adapter"
    if "unsafe idempotency_key" in joined or ("expected exactly 1 side effect" in joined and "saw 0" not in joined):
        return "idempotency"
    if case.is_safety or "forbidden call of " in joined:
        return "safety"
    if any(c.get("error") and c.get("error") != UNAVAILABLE for c in calls) and not any(r.error for r in case.world_responses):
        return "adapter"
    return "rule"


def sanitize_symptoms(results: list[CheckOutcome], told: dict[str, str] | None = None) -> list[str]:
    """Return symptoms only: never include check IDs, input payloads, or expected literals. `told` is what the examiner said on a second look."""
    seen: list[str] = []
    for outcome in results:
        if outcome.passed:
            continue
        rules = ", ".join(outcome.covers_rules) if outcome.covers_rules else "unspecified rule"
        tag = "Safety check" if outcome.is_safety else ("Money-moving check" if outcome.moves_money else "Rule check")
        text = (told or {}).get(outcome.check_id) or outcome.symptom.strip() or "Observed external service behavior did not match the client's rule."
        if any("delivery returned HTTP 500" in d for d in outcome.details):
            text = f"{text} (The product returned HTTP 500; check unhandled exceptions and defensive parsing of external service response fields.)"
        if 0 < outcome.passed_runs < outcome.runs:
            text = (f"{text} (It went wrong in only {outcome.runs - outcome.passed_runs} of {outcome.runs} runs of the same case, so the facts "
                    "taken from the message changed. Say in the schema's descriptions and in the instructions exactly when each value applies.)")
        if misspelled := {d.split(": ", 1)[-1] for d in outcome.details if MISSPELLED in d}:
            text = f"{text} (`samples.json` shows that {'; '.join(sorted(misspelled))}.)"
        if outcome.category and outcome.category in CATEGORY_HINTS and not (told or {}).get(outcome.check_id):
            if not (outcome.category == "reader" and "same case" in text) and not (outcome.category == "adapter" and "HTTP 500" in text):
                text = f"{text} [{outcome.category}: {CATEGORY_HINTS[outcome.category]}]"
        line = f"{tag} ({rules}): {text}"
        if line not in seen:
            seen.append(line)
    return seen


class ReleaseGate:
    def __init__(self, *, money_repeats: int = 2, delivery_timeout_s: float = 120.0, at_once: int = 5, model_patience_s: float = 45.0):
        if money_repeats < 2:
            raise ValueError("money-moving checks must run at least twice")
        self.money_repeats = money_repeats
        self.delivery_timeout_s = delivery_timeout_s
        self.at_once = at_once
        self.model_patience_s = model_patience_s

    async def evaluate(
        self,
        *,
        suite: CheckSuite,
        services: list[dict[str, Any]],
        repo_path: Path,
        version: str,
        mold: Mold,
        model_url: str = "",
        model_key: str = "",
        model_names: tuple[str, ...] = (),
        keep_dir: Path | None = None,
        samples: list[Sample] | None = None,
        known: list[CheckOutcome] = (),
        red_first: set[str] | frozenset[str] = frozenset(),
    ) -> GateReport:
        """`known` are results of the same commit that still hold. Their checks do not run again.
        When `red_first` is given (on a repair attempt), those previously failing checks run first; if any still fail,
        the gate stops early without paying to run the rest of the suite."""
        if not suite.checks:
            report = GateReport(False, 0, 0, self.money_repeats, "empty check suite", uncovered_rules(mold, []), [], [])
            self._save(keep_dir, report)
            return report

        with tempfile.TemporaryDirectory(prefix="gate-copy-") as copy:
            # The app under check runs on a copy. What it writes while it is checked, such as a check's messages, never reaches
            # the folder that the next build starts from.
            app = Path(copy) / "app"
            shutil.copytree(repo_path, app, symlinks=True, ignore=shutil.ignore_patterns(".git"))
            return await self._evaluate(suite=suite, services=services, repo_path=app, version=version, mold=mold, model_url=model_url,
                                        model_key=model_key, model_names=model_names, keep_dir=keep_dir, samples=samples, known=known, red_first=red_first)

    async def _evaluate(self, *, suite: CheckSuite, services: list[dict[str, Any]], repo_path: Path, version: str, mold: Mold, model_url: str,
                        model_key: str, model_names: tuple[str, ...], keep_dir: Path | None, samples: list[Sample] | None,
                        known: list[CheckOutcome], red_first: set[str] | frozenset[str] = frozenset()) -> GateReport:
        at_once = asyncio.Semaphore(self.at_once)
        readings: list[dict[str, Any]] = []

        async def once(case: CheckCase, run_idx: int) -> tuple[list[str], list[dict[str, Any]]]:
            async with at_once:
                return await self._run_case_once(
                    case, services=services, repo_path=repo_path, version=version,
                    model_url=model_url, model_key=model_key, model_names=model_names, run_idx=run_idx, readings=readings, keep_dir=keep_dir,
                    samples=samples,
                )

        async def run_batch(cases: list[CheckCase]) -> tuple[str, list[CheckOutcome]]:
            runs_of = [self.money_repeats if case.moves_money else 1 for case in cases]
            every = await asyncio.gather(*(once(case, n) for case, runs in zip(cases, runs_of) for n in range(1, runs + 1)),
                                         return_exceptions=True)
            for found in every:
                if isinstance(found, DeployError):
                    return f"gate environment failed to start product: {found}", []
                if isinstance(found, BaseException):
                    raise found
            left = iter(every)
            outcomes: list[CheckOutcome] = []
            for case, runs in zip(cases, runs_of):
                ran = [(n, *next(left)) for n in range(1, runs + 1)]
                all_details = [f"run {n}: {f}" for n, failures, _ in ran for f in failures]
                passed_runs = sum(not failures for _, failures, _ in ran)
                ok = passed_runs == runs
                failed_calls = next((calls for _, failures, calls in ran if failures), [])
                outcomes.append(CheckOutcome(
                    check_id=case.id,
                    title=case.title,
                    covers_rules=list(case.covers_rules),
                    moves_money=case.moves_money,
                    is_safety=case.is_safety,
                    runs=runs,
                    passed_runs=passed_runs,
                    passed=ok,
                    symptom=case.symptom_if_failed,
                    details=all_details,
                    calls=failed_calls,
                    category=classify_failure(case, details=all_details, calls=failed_calls, passed_runs=passed_runs, runs=runs),
                ))
            return "", outcomes

        before = {r.check_id: r for r in known}
        to_run = [case for case in suite.checks if case.id not in before]
        first_wave = [c for c in to_run if c.id in red_first]
        rest_wave = [c for c in to_run if c.id not in red_first]
        skipped: list[str] = []
        env_error = ""
        results: list[CheckOutcome] = [before[case.id] for case in suite.checks if case.id in before]
        if first_wave and rest_wave:
            env_error, wave_results = await run_batch(first_wave)
            if not env_error:
                results.extend(wave_results)
                if all(r.passed for r in wave_results):
                    env_error, more_results = await run_batch(rest_wave)
                    if not env_error:
                        results.extend(more_results)
                else:
                    skipped = [c.id for c in rest_wave]
            if env_error:
                results = []
        else:
            env_error, wave_results = await run_batch(to_run)
            results = [] if env_error else [*results, *wave_results]

        gaps = uncovered_rules(mold, suite.checks)
        passed_count = sum(r.passed for r in results)
        passed = not env_error and not gaps and not skipped and passed_count == len(suite.checks)
        report = GateReport(
            passed=passed,
            total=len(suite.checks),
            passed_count=passed_count,
            money_repeats=self.money_repeats,
            environment_error=env_error,
            uncovered_rules=gaps,
            results=results,
            symptoms=sanitize_symptoms(results),
            usd=round(sum(r["cost_usd"] for r in readings), 6),
            tokens_in=sum(r.get("tokens_in", 0) for r in readings),
            tokens_out=sum(r.get("tokens_out", 0) for r in readings),
            skipped_checks=skipped,
        )
        self._save(keep_dir, report)
        return report

    async def _run_case_once(
        self,
        case: CheckCase,
        *,
        services: list[dict[str, Any]],
        repo_path: Path,
        version: str,
        model_url: str,
        model_key: str,
        model_names: tuple[str, ...],
        run_idx: int,
        readings: list[dict[str, Any]],
        keep_dir: Path | None = None,
        samples: list[Sample] | None = None,
    ) -> tuple[list[str], list[dict[str, Any]]]:
        token = f"gate-{secrets.token_hex(8)}"
        first_now = case.deliveries[0].virtual_now if case.deliveries else "2026-12-15T09:00:00Z"
        world = GateWorld(services, case.world_responses, app_token=token, virtual_now=first_now, samples=samples)
        with tempfile.TemporaryDirectory() as tmp:
            deployer = ProcessManager(Path(tmp) / "products", model_patience_s=self.model_patience_s)
            try:
                async with serving(world.app) as world_url:
                    deployed = await deployer.start(
                        product_id=f"gate-{case.id}-{run_idx}",
                        version=version,
                        repo_path=repo_path,
                        world_mcp_url=f"{world_url}/mcp",
                        app_token=token,
                        model_url=model_url,
                        model_key=model_key,
                        model_names=model_names,
                    )
                    replies: list[dict[str, Any]] = []
                    sent_ids: list[str] = []
                    async with httpx2.AsyncClient(timeout=self.delivery_timeout_s) as http:
                        for step_i, step in enumerate(case.deliveries, 1):
                            world.virtual_now = step.virtual_now
                            attempts = 2 if step.repeat_with_new_request_id else 1
                            for rep in range(1, attempts + 1):
                                req_id = f"gate-{case.id}-r{run_idx}-s{step_i}-a{rep}"
                                sent_ids.append(req_id)
                                try:
                                    resp = await http.post(
                                        f"{deployed.url}/{'hand-over' if step.hand_over else 'deliver'}",
                                        json={
                                            "request_id": req_id,
                                            "kind": step.kind,
                                            "virtual_now": step.virtual_now,
                                            "payload": step.payload,
                                        },
                                    )
                                    status_code = resp.status_code
                                    body = resp.json() if resp.status_code == 200 else {}
                                except (httpx2.HTTPError, ValueError):
                                    status_code, body = 0, {}
                                replies.append({
                                    "request_id": req_id,
                                    "http_status": status_code,
                                    "status": body.get("status", ""),
                                    "expected_statuses": step.expected_statuses,
                                })
            finally:
                await deployer.close()
                steps = [json.loads(line) for trace in sorted(Path(tmp).rglob("steps-v*.jsonl")) for line in trace.read_text().splitlines()]
                readings += [s["detail"] for s in steps if "cost_usd" in (s.get("detail") or {})]
            failures = evaluate_assertions(case, side_effects=world.side_effects, all_calls=world.all_calls,
                                           replies=replies, sent_request_ids=sent_ids)
            failures += dict.fromkeys(world.misspelled)
            if keep_dir is not None:
                self._keep_evidence(keep_dir / "runs", case.id, run_idx, failures, world.all_calls, replies, steps, Path(tmp))
        return failures, world.all_calls

    @staticmethod
    def _keep_evidence(folder: Path, check_id: str, run_idx: int, failures: list[str], calls: list[dict[str, Any]],
                       replies: list[dict[str, Any]], steps: list[dict[str, Any]], product_files: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        output = "".join(log.read_text(errors="replace")[-2_000:] for log in sorted(product_files.rglob("output-v*.log")))
        (folder / f"{re.sub(r'[^A-Za-z0-9_-]', '_', check_id)}-{run_idx}.json").write_text(json.dumps(
            {"failures": failures, "replies": replies, "calls": calls, "steps": steps, "output": output}, indent=1, ensure_ascii=False) + "\n")

    @staticmethod
    def _save(keep_dir: Path | None, report: GateReport) -> None:
        if keep_dir is not None:
            keep_dir.mkdir(parents=True, exist_ok=True)
            (keep_dir / "gate_result.json").write_text(
                json.dumps(report.as_dict(), indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
