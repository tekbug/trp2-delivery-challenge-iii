#!/usr/bin/env python3

import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWN_TESTS = {"harness/stages.py": ["tests/test_stage.py", "tests/test_pipeline.py"], "harness/box/": ["tests/test_stage.py"], "harness/models.py": ["tests/test_discovery.py", "tests/test_gate.py"],
             "harness/mold.py": ["tests/test_discovery.py", "tests/test_change.py"], "harness/discovery.py": ["tests/test_discovery.py", "tests/test_pipeline.py"],
             "harness/world.py": ["tests/test_discovery.py", "tests/test_contact.py"],
             "harness/base/": ["tests/test_base.py", "tests/test_change.py"],
             "harness/change.py": ["tests/test_change.py"], "harness/carry.py": ["tests/test_change.py"],
             "harness/products.py": ["tests/test_pipeline.py", "tests/test_change.py"],
             "harness/deploy.py": ["tests/test_pipeline.py", "tests/test_change.py"],
             "harness/pipeline.py": ["tests/test_pipeline.py", "tests/test_gate.py", "tests/test_change.py"],
             "harness/judge.py": ["tests/test_gate.py"],
             "harness/gate.py": ["tests/test_gate.py"],
             "harness/relay.py": ["tests/test_relay.py"],
             "harness/serve.py": ["tests/test_serve.py"],
             "harness/practice.py": ["tests/test_practice.py", "tests/test_gate.py"]}
TESTS = ["tests/test_door.py", "tests/test_channel.py", "tests/test_contact.py", "tests/test_records.py", "tests/test_memory.py", "tests/test_change.py"]

BUGS = [
    ("bearer secret not checked", "harness/signature.py",
     'if not hmac.compare_digest(headers.get("authorization", "").encode(), f"Bearer {secret}".encode()):', "if False:"),
    ("signature not checked", "harness/signature.py",
     'return hmac.compare_digest(expected.encode(), parts.get("v1", "").encode())', "return True"),
    ("old calls accepted", "harness/signature.py", "abs(now - int(stamp)) <= MAX_AGE_S", "True"),
    ("body size not limited", "harness/signature.py", "if len(body) > MAX_BODY_BYTES:", "if False:"),
    ("unknown hostnames refused", "harness/door.py", "enable_dns_rebinding_protection=False", "enable_dns_rebinding_protection=True"),
    ("a repeated order starts again", "harness/door.py", "if is_new:\n", "if True:\n"),
    ("runs share a product", "harness/door.py", "f'{run_id}/{order_id}'", "f'{order_id}'"),
    ("a change to an unknown product is accepted", "harness/door.py",
     "if not product_id or not self.store.has_product(product_id):", "if False:"),
    ("a change does not wait for the first build", "harness/orders.py", "async with self._turn[order.product_id]:", "if True:"),
    ("tokens shown in the failure note", "harness/orders.py", 'text = text.replace(secret, "[hidden]")', "pass"),
    ("unfinished orders forgotten on restart", "harness/door.py", "        self.orders.resume()\n", ""),
    ("finished orders started again on restart", "harness/store.py", '("live", "failed")\n', '("failed",)\n'),
    ("the stored answer is ignored", "harness/channel.py", 'if row["first_answer"]:', "if False:"),
    ("each caller starts its own work", "harness/channel.py", "if key not in self._working:", "if True:"),
    ("the deadline is ignored", "harness/channel.py", "timeout=self.answer_within_s if is_live else min(self.answer_within_s, self.answer_without_version_s))", "timeout=None)"),
    ("the first answer can change", "harness/store.py", ' and first_answer is null",', '",'),
    ("a failing product is not tried again", "harness/channel.py", "if time.monotonic() + pause > give_up_at:", "if True:"),
    ("unfinished deliveries forgotten on restart", "harness/door.py", "        self.channel.resume()\n", ""),
    ("the live version is read once", "harness/channel.py",
     "live = await self._release_for(product_id, row) or live", "pass"),
    ("an order that goes live again is switched off", "harness/store.py",
     'on conflict (product_id, run_id, order_id) do update set live = 1', 'on conflict do nothing --'),
    ("the old version stays live after a switch", "harness/store.py",
     'self.db.execute("update releases set live = 0 where product_id = ?", (release["product_id"],))', "pass"),
]
BUGS += [
    ("the real cause of a failure is hidden", "harness/orders.py", "if isinstance(e, BaseExceptionGroup):", "if False:"),
    ("the world's HTTP status is lost", "harness/world.py", "refusals.append(response.status_code)", "pass"),
    ("tokens written to the contact record", "harness/contact.py",
     "without_secrets(json.dumps(seen, indent=2, ensure_ascii=False), order)", "json.dumps([seen, order.world.model_dump()])"),
    ("the stand-in claims it handled the request", "harness/contact.py", '"status": "deferred"', '"status": "handled"'),
    ("the stand-in is released as a product", "harness/contact.py", "Contract check only. No product was built: this", "This"),
    ("look does not wait", "harness/contact.py", "await asyncio.Event().wait()", "return"),
    ("a change is reported as a new build", "harness/contact.py", "            if is_change:\n", "            if False:\n"),
]
BUGS += [
    ("an order may pass its cap", "harness/store.py", "if left is not None and most_usd > left:", "if False:"),
    ("a stage that hides its cost is free", "harness/store.py", "coalesce(cost_usd, most_usd)", "coalesce(cost_usd, 0)"),
    ("the run's budget is ignored", "harness/store.py", '("run", caps.run_usd, (order.run_id,))', '("run", None, (order.run_id,))'),
    ("a failed stage is recorded as passed", "harness/orders.py", 'work.outcome, work.note = "failed", work.note or type(e).__name__', "pass"),
    ("secrets written to the trace", "harness/trace.py", 'line = line.replace(secret, "[hidden]")', "pass"),
    ("secrets forgotten after a restart", "harness/store.py", "            self.trace.hide(*secrets_of(self._order(row)))\n", "            pass\n"),
    ("failed attempts left out of the trace", "harness/store.py", "        if error:\n", "        if False:\n"),
    ("a client's name inside the harness", "harness/channel.py", "import asyncio\n", "import asyncio\nCLIENT = 'Halden Trail'\n"),
]
BUGS += [
    ("a build may teach about any model", "harness/memory.py", 'fact.get("model") not in self.models', "False"),
    ("a build may write words into the memory", "harness/memory.py", 'if not fact.keys() <= {"model", "why", *NUMBERS} or', "if"),
    ("a build may name its own reasons", "harness/memory.py", 'fact.get("why", WHY[0]) not in WHY', "False"),
    ("a build may make a model rest for ever", "harness/memory.py", " <= time.time() * 1000", ""),
    ("the same lesson is learned twice", "harness/memory.py", "lent_at_s * 1000 <= ", "0 < "),
]
BUGS += [
    ("a failed call is a finished stage", "harness/stages.py", 'if last.get("stopReason") != "stop":', "if False:"),
    ("a stage that changed nothing passes", "harness/stages.py", "if not evidence.changed:", "if False:"),
    ("the gateway's money refusal is ignored", "harness/stages.py", 'any(c.get("status") == 402 for c in evidence.calls) or ', ""),
    ("the router's money stop is ignored", "harness/stages.py", ' or any(r.get("kind") == "stopped" for r in evidence.records)', ""),
    ("the kill switch stops nothing", "harness/stages.py", 'if self.stop_file.exists():\n                    await _docker("kill"', 'if False:\n                    await _docker("kill"'),
    ("the kill switch lets a new stage start", "harness/stages.py", "            if self.stop_file.exists():\n                work.outcome", "            if False:\n                work.outcome"),
    ("a hung stage runs for ever", "harness/stages.py", "if time.monotonic() > give_up_at:", "if False:"),
    ("both of a box's deadlines are gone", "harness/box/build.sh", 'timeout "$STAGE_SECONDS" pi', "pi"),
    ("a failed stage leaves its changes", "harness/stages.py", '_git(product, "reset", "-q", "--hard", base)', "pass"),
    ("the builder can reach the internet", "harness/stages.py", '"--network", name, "-e", "GATEWAY', '"--network", "bridge", "-e", "GATEWAY'),
    ("the gateway has no limit", "harness/box/gateway.mjs", "if (spent >= Number(limit)) {", "if (false) {"),
    ("the gateway allows any model", "harness/box/gateway.mjs", "if (!models.includes(body.model))", "if (false)"),
    ("the stage's cost is not recorded", "harness/stages.py", "work.cost_usd = evidence.usd", "pass"),
    ("a model may write more than the money left", "harness/models.py", 'if left_usd <= 0 or body["max_tokens"] < least:\n            raise OutOfMoney(f"${left_usd:.4f} is too little for {purpose}")\n        call: dict[str, Any] = {"purpose": purpose, "model": self.offer.model,', 'if False:\n            raise OutOfMoney(f"${left_usd:.4f} is too little for {purpose}")\n        call: dict[str, Any] = {"purpose": purpose, "model": self.offer.model,'),
    ("a call with no answer costs nothing", "harness/models.py", '"usd": round(prompt_usd + body["max_tokens"] * self._usd["output"], 6)}', '"usd": 0.0}'),
    ("the half-price offer is planned at full price", "harness/models.py", "price * offer.share_of_list_price / 1_000_000", "price / 1_000_000"),
    ("a cut-off reply is taken as whole", "harness/models.py", 'if choice.get("finish_reason") == "length":', "if False:"),
    ("a reply the money cut off is paid for again", "harness/models.py",
     "                raise CutOff(f\"{purpose} was {call['problem']}, all that the money allowed\", call[\"cut_off\"])\n            return \"\",", "                pass\n            return \"\","),
    ("an unreadable reply is not tried again", "harness/models.py", 'return shape.model_validate_json(text)\n                except ValidationError as e:', 'return shape.model_validate_json(text)\n                except ZeroDivisionError as e:'),
    ("our default passes as the client's word", "harness/mold.py", "return not self.said", "return False"),
    ("a source nobody said is hidden", "harness/mold.py", "return [ref for ref in draft.said_in if ref not in said]", "return []"),
    ("a number nobody said passes", "harness/mold.py", "sorted(numbers(draft.text) - numbers(spoken), key=float) if cited else []", "[]"),
    ("what was said and left out is forgotten", "harness/mold.py", "return list(left.values())", "return []"),
    ("a refusal counts as an answer", "harness/mold.py", "enumerate(sentences(a.answer) if not a.refused else [], 1)", "enumerate(sentences(a.answer), 1)"),
    ("a gap in the client's numbering is missed", "harness/mold.py", "LEAST_FOR_A_NUMBERING = 3", "LEAST_FOR_A_NUMBERING = 99"),
    ("the rule after the last one is never asked for", "harness/discovery.py", "[*names_never_explained(told), *names_after_the_last(told)]", "names_never_explained(told)"),
    ("what someone says again is a new source", "harness/mold.py", "first.setdefault((a.persona_id, words), said)", "said"),
    ("enough is believed at once", "harness/discovery.py", "            if closed:\n", "            if True:\n"),
    ("nobody is asked what success is", "harness/discovery.py", 'await self._ask_everyone(world, OPENING_QUESTION, "what success means")', "pass"),
    ("a default is never asked about", "harness/discovery.py", "if s.is_default and s.confirm_question and s.confirm_with:", "if False:"),
    ("a subject nobody could answer is closed", "harness/discovery.py", "if not a.refused and a.subject in SUBJECTS:", "if a.subject in SUBJECTS:"),
    ("F18: a subject asked of one person is not flagged", "harness/discovery.py", "if len(self.talk.people) > 1 and (only_one := [", "if False and (only_one := ["),
    ("the interview spends the mold's money", "harness/discovery.py", "keep_usd=self.stage.mold_usd, models=self.askers)", "keep_usd=0.0, models=self.askers)"),
    ("a round of questions has no limit", "harness/discovery.py", "most_tokens=MOST_TOKENS_A_ROUND,", "most_tokens=16_000,"),
    ("a model that is down is not replaced", "harness/models.py", "if len(self.models) == 1:", "if True:"),
    ("no question is left to confirm a default", "harness/discovery.py", "KEPT_TO_CONFIRM_DEFAULTS = 12", "KEPT_TO_CONFIRM_DEFAULTS = 0"),
    ("a question too long is sent", "harness/discovery.py", "if not 0 < len(question) <= QUESTION_CHARACTERS:", "if False:"),
    ("the kill switch does not reach discovery", "harness/discovery.py", "if self.stage.stop_file.exists():", "if False:"),
    ("a restart asks everything again", "harness/discovery.py", "{}, run.answers())", "{}, [])"),
    ("a finished mold is written again", "harness/discovery.py", "if mold := run.mold():", "if mold := None:"),
    ("a change order gets a fresh mold", "harness/discovery.py", 'if run.order.kind != "new_product" and interview is None:', "if False:"),
    ("a mold of guesses when nobody answered", "harness/discovery.py", "if not any(not a.refused and not a.is_page for a in self.talk.answered):", "if False:"),
    ("a token is kept with the conversation", "harness/discovery.py", "write_text(without_secrets(text, run.order))", "write_text(text)"),
    ("the real error is lost in the client's group", "harness/world.py", "                except Exception as e:\n                    raised_inside = e\n", "                except ZeroDivisionError as e:\n                    raised_inside = e\n"),
]
BUGS += [
    ("base: action key built from request_id allowed", "harness/base/runtime.py", "if _uses_request_id(key, self.request_id):", "if False:"),
    ("base: action key parts can be empty", "harness/base/runtime.py", "if not text:", "if False:"),
    ("base: slash collision in action_key", "harness/base/runtime.py", 'text.replace("%", "%25").replace("/", "%2F")', "text"),
    ("base: completed action runs again", "harness/base/store.py", 'if row["state"] == "done":', "if False:"),
    ("base: conflicting action key args allowed", "harness/base/store.py", 'if row["tool"] != tool or row["args_json"] != args_text:', "if False:"),
    ("base: concurrent busy action runs twice", "harness/base/store.py", 'if row["state"] == "pending" and row["owner_id"] != owner_id and (now - row["updated_at"]) < stale_after_s:', "if False:"),
    ("base: completed delivery runs again", "harness/base/runtime.py", "if not (done := self.store.finished_delivery(request_id)) and", "if not (done := None) and"),
    ("base: transient world errors not retried", "harness/base/runtime.py", "if attempt >= policy.max_attempts or time.monotonic() + pause > deadline:", "if True:"),
    ("base: permanent world errors retried", "harness/base/runtime.py", "except PermanentWorldError:\n                raise", "except ZeroDivisionError:\n                raise"),
    ("base: 422 treated as transient", "harness/base/runtime.py", "if PERMANENT_CODES.search(lower):\n        return False", "if False:\n        return False"),
    ("base: secrets leak in product store", "harness/base/store.py", 'text = text.replace(secret, "[hidden]")', "pass"),
    ("base: claim_once succeeds twice", "harness/base/store.py", "insert or ignore into state", "insert or replace into state"),
    ("base: health check always returns 200", "harness/base/server.py", "status_code=200 if ok else 503", "status_code=200"),
    ("base: deliver accepts malformed body", "harness/base/server.py", "if not (isinstance(request_id, str) and request_id", "if False and (isinstance(request_id, str) and request_id"),
    ("base: mcp world treats 401 as transient", "harness/base/world.py", "if status in TRANSIENT_HTTP or (status is None and is_transient_error(message)):", "if True:"),
    ("base: untrusted tag breakout not escaped", "harness/base/reader.py", 'untrusted_text.replace("</untrusted_message>", "[/untrusted_message]")', "untrusted_text"),
    ("base: schema validation skipped in reader", "harness/base/reader.py", "jsonschema.validate(instance=data, schema=schema)", "pass"),
    ("base: non-retryable 404 retried on same model", "harness/base/reader.py", "if not exc.retryable:\n                            break", "if False:\n                            break"),
    ("base: policy_version dropped on save_state", "harness/base/runtime.py", "chosen = self.version if policy_version is None else policy_version", 'chosen = ""'),
    ("base: idempotency_key omitted from world act", "harness/base/runtime.py", '{**call_args, "idempotency_key": key}', "call_args"),
    ("base: in-process action lock bypassed", "harness/base/runtime.py", "        async with lock:\n", "        if True:\n"),
]
BUGS += [
    ("3.4: zero product tests counts as pass", "harness/products.py", 'if ran < 1 or not TEST_OK.search(combined) or "skipped=" in combined:', "if False:"),
    ("3.4: host secrets leak into product tests", "harness/products.py", 'env={"PATH": "/usr/bin:/bin:/usr/local/bin", "PYTHONPATH": str(repo_path), "PYTHONDONTWRITEBYTECODE": "1"},', "env=None,"),
    ("3.4: health check skipped on deploy", "harness/deploy.py", "await self._check_health(url, version)", "pass"),
    ("3.4: builder tampering with base/ allowed", "harness/pipeline.py", "if base_digest(repo_path) != expected_base:", "if False:"),
    ("3.4: build retry ignores spent budget", "harness/pipeline.py", "left_usd = round(min(self.config.build_usd, run.left_usd()), 6)", "left_usd = self.config.build_usd"),
    ("3.4: factory tools leaked into services.json", "harness/pipeline.py", 'return [t for t in tools if t["name"] not in FACTORY_ONLY]', "return tools"),
    ("F17: leftover containers not removed on startup", "harness/stages.py", 'await _docker("rm", "-f", *containers, check=False)', "pass"),
]
BUGS += [
    ("3.5: examiner allowed to share builder model", "harness/judge.py", "if bare_model(builder) == judge_bare:", "if False:"),
    ("3.5: checks_dir allowed inside products_dir", "harness/pipeline.py", "if _path_inside(examiner.checks_dir, config.products_dir):", "if False:"),
    ("3.5: uncovered mold rules ignored", "harness/judge.py", "if covered.isdisjoint(keys):", "if False:"),
    ("3.5: examiner skips coverage follow-up", "harness/judge.py", "if wrong and not self.stop_file.exists():", "if False:"),
    ("3.5: money check allowed to run once", "harness/gate.py", "if money_repeats < 2:", "if False:"),
    ("3.5: money check not repeated", "harness/gate.py", "self.money_repeats if case.moves_money else 1 for case", "1 for case"),
    ("3.5: forbidden tool check bypassed", "harness/gate.py", 'if a.kind == "tool_not_called":\n        if matched:', 'if a.kind == "tool_not_called":\n        if False:'),
    ("3.5: idempotency_once accepts multiple effects", "harness/gate.py", "if len(effects) != 1:", "if len(effects) == 0:"),
    ("3.5: symptoms leak check_id to builder", "harness/gate.py", 'line = f"{tag} ({rules}): {text}"', 'line = f"{outcome.check_id}: {text}"'),
    ("3.5: gate allows release when checks fail", "harness/gate.py", "passed = not env_error and not gaps and passed_count == len(suite.checks)", "passed = True"),
    ("3.6: a Standard Webhooks signature is not checked", "harness/signature.py",
     'return any(hmac.compare_digest(expected, sent.encode()) for sent in headers["webhook-signature"].split())', "return True"),
    ("3.6: a call waits for a version that does not exist", "harness/channel.py",
     "self.answer_within_s if is_live else min(self.answer_within_s, self.answer_without_version_s)", "self.answer_within_s"),
    ("3.6: an item offered again is done again", "harness/relay.py", "if message_id not in self._answers:", "if True:"),
    ("3.6: a reply is lost with the connection", "harness/relay.py", "while time.monotonic() < give_up_at:", "for _ in range(1):"),
    ("3.6: an item's values are kept", "harness/relay.py", "return type(value).__name__", "return value"),
    ("3.6: the MCP client's cleanup ends the relay", 'harness/relay.py', '            connection = asyncio.create_task(self._connection())\n            try:\n                await asyncio.wait([connection])', '            connection = asyncio.current_task()\n            try:\n                await self._connection()'),
    ('3.6: overlapping servers keep Ctrl-C', 'harness/serve.py', 'server = _Quiet(', 'server = uvicorn.Server('),
    ('3.6: a refused call was never made', 'harness/gate.py', 'c.get("error") != UNAVAILABLE', 'not c.get("error")'),
    ('3.6: a call that met a 503 was made', 'harness/gate.py', ' and c.get("error") != UNAVAILABLE', ''),
    ('3.6: a formula is not compared', 'harness/gate.py', '_args_subset(args, a.args_contains | amounts)', '_args_subset(args, a.args_contains)'),
    ("3.6: the examiner's own sums are believed", 'harness/judge.py', 'if unexplained := numbers_out_of_nowhere(checks):', 'if unexplained := {}:'),
    ('3.6: halves round to even', 'harness/judge.py', 'return value(of).quantize(Decimal(1), ROUND_HALF_UP)', 'return value(of).quantize(Decimal(1))'),
    ('3.6: work is lost when the money runs out', 'harness/stages.py', 'if work.outcome == "passed" or (diff and work.note.startswith(RAN_OUT)):', 'if work.outcome == "passed":'),
    ('3.6: work kept without money is not checked', 'harness/pipeline.py', '            if not work.commit_sha:\n', '            if True:\n'),
    ('3.6: a case nobody settled is not asked about', 'harness/discovery.py', '            if not c.said_in:\n                await self._settle(world, c)', '            pass'),
    ('3.6: a person who does not know is the last one asked', 'harness/discovery.py', ' and not DOES_NOT_KNOW.search(self.talk.answered[-1].answer):\n                return', ':\n                return'),
    ('3.6: a case keeps its old end', 'harness/discovery.py', '[*draft.cases, *corrections.cases]', '[*corrections.cases, *draft.cases]'),
    ('3.6: the mold hides that nobody settled a case', 'harness/mold.py', "'' if c.said_in else ' **Our default: nobody said what happens first.**'", "''"),
    ('3.6: a marked name is not tried without its mark', 'harness/practice.py', 'if (other := without_marks(samples[-1])) and', 'if (other := None) and'),
    ('3.6: the gate takes a name the service refused', 'harness/gate.py', 'self._spellings = other_spellings(samples or [])', 'self._spellings = {}'),
    ('3.6: the builder is not told the right spelling', 'harness/gate.py', 'if misspelled := {', 'if misspelled := set() and {'),
    ("3.6: a lost relay connection is the end", "harness/relay.py", "            await asyncio.sleep(pause)\n            pause = min(pause * 2, self.longest_pause_s)", "            return"),
    ("3.6: the product gets the harness's keys", "harness/deploy.py", "**{name: os.environ[name] for name in PASSED_ON if name in os.environ},", "**os.environ,"),
    ("3.6: the practice copy is left changed", "harness/practice.py", '                    finally:\n                        await world.call("practice_reset")', "                    finally:\n                        pass"),
    ("3.6: the kill switch does not reach practice", "harness/practice.py", "if self.stop_file.exists():", "if False:"),
    ("3.6: a restart tries the services again", "harness/practice.py", "if kept.exists():", "if False:"),
    ("3.6: a busy practice service counts as a refusal", "harness/practice.py", "if not UNAVAILABLE.search(error):", "if True:"),
    ("3.6: a field nobody ever saw is accepted", "harness/practice.py", "if path not in seen | empty and not any(", "if False and not any("),
    ("3.6: an invented field is not sent back", "harness/judge.py", "if invented := invented_fields(checks, samples):", "if invented := {}:"),
    ("3.6: the cached part is asked at the full price", "harness/models.py", 'self._usd["cacheRead" if is_cached else "cacheWrite"]', 'self._usd["cacheWrite"]'),
    ("3.6: a page counts as a question", "harness/discovery.py", "return QUESTIONS_PER_ORDER - sum(not a.is_page for a in self.talk.answered)", "return QUESTIONS_PER_ORDER - len(self.talk.answered)"),
    ("3.6: a page counts as someone who answered", "harness/discovery.py", "if not any(not a.refused and not a.is_page for a in self.talk.answered):", "if not any(not a.refused for a in self.talk.answered):"),
    ("3.6: every call of a tool is forbidden", "harness/gate.py", 'if a.kind == "tool_not_called":\n        if matched:', 'if a.kind == "tool_not_called":\n        if effective:'),
    ("3.6: the evidence of a gate run is thrown away", "harness/gate.py", "if keep_dir is not None:\n                self._keep_evidence", "if False:\n                self._keep_evidence"),
    ("3.6: the reader never sees the schema", "harness/base/reader.py", 'f"{instructions.strip()}\\n\\nThe JSON schema of your answer:\\n{json.dumps(schema)}"', "instructions"),
    ("3.6: what was read is not recorded", "harness/base/runtime.py", ", facts=result.facts)", ")"),
    ("3.6: the same ticket is worked on twice", "harness/base/runtime.py", "and happens_once and (done :=", "and False and (done :="),
    ("3.6: a daily job runs once ever", "harness/base/runtime.py", "happens_once = bool(payload) and kind.endswith(HAPPENS_ONCE)", "happens_once = bool(payload)"),
    ("3.6: the same text is paid for twice", "harness/base/runtime.py", "if known := self.load_state(FACTS, asked):", "if known := None:"),
    ("3.5: anthropic client ignores budget cap", "harness/models.py",
     'raise OutOfMoney(f"${left_usd:.4f} is too little for {purpose}")\n        call: dict[str, Any] = {\n            "prefix"', 'pass\n        call: dict[str, Any] = {\n            "prefix"'),
]
ROUTER_BUGS = [
    ("3.6: one cheap call is believed", "router/src/memory.ts", "const CALLS_TO_TRUST_PRICE = 2;", "const CALLS_TO_TRUST_PRICE = 1;"),
    ("3.6: the cheapest of the last calls is planned with", "router/src/memory.ts", "Math.max(...shares)", "Math.min(...shares)"),
    ('3.6: effort goes up without the money for it', 'router/src/index.ts', '!replyTokensFor(cold).enough && replyTokensFor(stayNow).enough', 'false'),
    ("3.6: the reply is planned at list price", "router/src/index.ts", " * (memory?.priceShare(call.model) ?? 1);", ";"),
    ("3.6: the prompt is planned at list price", "router/src/index.ts", "usd: call.usd * (memory?.priceShare(id) ?? 1)", "usd: call.usd"),
    ("R1: a failure goes past the backup", "router/src/index.ts", "(memory ? m.tier >= tier : m.tier > tier)", "m.tier > tier"),
    ("R2: failures are forgotten between tasks", "router/src/memory.ts", "if (!file || !existsSync(file)) return;", "return;"),
    ("R2: a resting model is asked anyway", "router/src/index.ts", "const creds = awake(all, now);", "const creds = all;"),
    ("R2: rest may lower a floor", "router/src/index.ts", "models.filter((m) => !resting(m.id, now) || !models.some((o) => o.id !== m.id && o.tier >= m.tier && !resting(o.id, now)))", "models.filter((m) => !resting(m.id, now))"),
    ("R2: rest never grows", "router/src/memory.ts", "first_s * 2 ** (k.inARow - 1)", "first_s"),
    ("R2: rest has no limit", "router/src/memory.ts", "Math.min(first_s * 2 ** (k.inARow - 1), most_s)", "first_s * 2 ** (k.inARow - 1)"),
    ("R2: a success does not end the rest", "router/src/memory.ts", "{ inARow: 0, restUntil: 0, why: null }", "{}"),
    ("R2: lines from the future are believed", "router/src/memory.ts", "if (e.at <= now) this.learn(e);", "this.learn(e);"),
    ("R2: slow models are never rested", "router/src/index.ts", "s.slowCallsInARow >= policy.rest.after_slow_calls", "false"),
    ("R2: the cache is taken to be perfect", "router/src/index.ts", "Math.round(prefixTokens * (memory?.cacheShare(id) ?? 1))", "prefixTokens"),
    ("R3: a missing model ends the session", "router/src/index.ts", 'if (memory && why === "missing" &&', "if (false &&"),
    ("R3: a refused key rests the model", "router/src/index.ts", r"!/\b40[123]\b|", "!/"),
    ("R4: a clean exit counts as a pass", "router/src/state.ts", "else if (TEST_PASS.test(text)) {", "else {"),
    ("R4: no tests to run counts as a pass", "router/src/state.ts", "(?!.*no tests to run)", ""),
    ("R5: the build goes on past its ceiling", "router/src/index.ts", 'if (policy.limits?.at_ceiling !== "stop") return null;', "return null;"),
    ("R5: replies have no limit", "router/src/index.ts", "Math.min(payload[key] ?? Number.POSITIVE_INFINITY, replyLimitTokens)", "payload[key]"),
    ("R5: a useless reply is paid for", "router/src/index.ts", "const least = limit.least_reply_tokens ?? 1;", "const least = 1;"),
    ("R5: Pi retries after the stop", "router/src/index.ts", "`out of budget: LIMIT-COST-CEILING, ", "`LIMIT-COST-CEILING, "),
    ("R5: the order's share is ignored", "router/src/index.ts", "Math.min(policy.limits.cost_ceiling_per_task_usd, Number(share))", "policy.limits.cost_ceiling_per_task_usd"),
    ("R5: the order's share can raise the ceiling", "router/src/index.ts", "Math.min(policy.limits.cost_ceiling_per_task_usd, Number(share))", "Number(share)"),
    ("R5: a handed-over build has no limit", "router/src/subtask.ts", "r.usage.usd >= opts.maxUsd", "false"),
    ("R5: a refusal is counted as a call", "router/src/index.ts", ' || m.provider === "router") return;', ") return;"),
    ("R6: effort goes back down", "router/src/policy.ts", "} else if (p.effort?.sticky &&", "} else if (false &&"),
    ("R6: the lost cache is not priced", "router/src/index.ts", "prices[d.model]?.cache.lost_on_effort_change === true", "false"),
    ("R7: a model writes the summary", "router/src/index.ts", 'if (policy.compaction?.summary !== "facts" ||', "if (true ||"),
    ("R7: later requests are lost", "router/src/subtask.ts", 'asked: texts("user").join("\\n\\n")', 'asked: texts("user")[0]'),
    ("R7: failing tests are lost", "router/src/index.ts", "commandsFailed: s.work.failed };", "commandsFailed: 0, commands: [] };"),
    ("R9: the reading model makes the first change", "router/src/index.ts", 'if (policy.first_change !== "strongest" ||', "if (true ||"),
    ("R9: the refused model is asked again", "router/src/index.ts", "beginWork(s);", ""),
    ("R8: the judge may build", "router/src/policy.ts", "if (builder) throw", "if (false) throw"),
    ("R8: the judge hides behind another name", "router/src/policy.ts", "return bare(a) === bare(b);", "return a === b;"),
]
BUGS += [
    ("change: the old version takes new work", "harness/store.py", "return next((made[key] for o in orders[begun[-1]:]", "return next((made[key] for o in reversed(orders)"),
    ("change: rules hold from when a request arrives", "harness/store.py", "if i == 0 or moment(o.virtual_now) <= moment(virtual_now)]", "]"),
    ("change: old work moves to the new version", "harness/channel.py", "if live is None or len(self.store.orders_of(product_id)) == 1:", "if True:"),
    ("change: waiting uses up the tries", "harness/channel.py", "if waited_for != (waited_for := self._waits_for(product_id)):", "self.store.note_attempt(product_id, request_id, 'waits')\n            if False:"),
    ("change: two tickets about one order are one", "harness/base/runtime.py", "for key in own[:1] or [k for k, v in payload.items() if k.endswith(\"_id\") and v]:", "for key in [k for k, v in payload.items() if k.endswith(\"_id\") and v]:"),
    ("change: a service's own ids are not known", "harness/base/store.py", '("actions", "coalesce(result_json, \'\')", "updated_at")', '("actions", "args_json", "updated_at")'),
    ("change: what was saved is not known", "harness/base/store.py", "where item_key = ? and policy_version != ''", "where item_key = ? and 1 = 0"),
    ("change: an older statement loses its sources", "harness/change.py", "for w in [*before.said, *now.said]}", "for w in now.said}"),
    ("change: an older statement loses its name", "harness/change.py", '"name": now.name or before.name', '"name": now.name'),
    ("change: old numbers stay behind", "harness/change.py", "if text_id not in touched and (stale :=", "if False and (stale :="),
    ("change: part of the change is not used", "harness/change.py", "if left := [w for w in new.unused", "if False and [w for w in new.unused"),
    ("change: the second answer wipes the first", "harness/change.py", "statements=[*kept, *again.statements]", "statements=again.statements"),
    ("change: built from nothing", "harness/pipeline.py", "first_prompt = CHANGE_PROMPT if mold.changed else BUILD_PROMPT", "first_prompt = BUILD_PROMPT"),
    ("change: the checks start from nothing", "harness/pipeline.py", 'earlier = run.kept_before("suite") if mold.changed else None', "earlier = None"),
    ("change: the build waits for the checks", "harness/pipeline.py", "            if not is_change:\n                await writing", "            await writing"),
    ("a first build does not wait for its checks", "harness/pipeline.py", "            if not is_change:\n                await writing", "            pass"),
    ("a gap that moves money goes live", "harness/pipeline.py", "any(r.moves_money or r.is_safety for r in report.results if not r.passed)", "False"),
    ("no gap may go live", "harness/pipeline.py", "if state.good_enough and self.config.release_with_gaps:", "if False:"),
    ("versions share one folder", "harness/pipeline.py", 'product_id / f"v{version}"', 'product_id / "app"'),
    ("a restart writes the checks again", "harness/pipeline.py", 'if kept := run.kept("suite"):', "if False:"),
    ("a restart builds again", "harness/pipeline.py", 'state = BuildState(**(run.kept("build") or {"prompt": first_prompt}))', "state = BuildState(prompt=first_prompt)"),
    ("products stay down after a restart", "harness/pipeline.py", "for release in store.releases(product_id):", "for release in []:"),
    ("an app that stops stays down", "harness/deploy.py", "for n in range(self.restarts):", "for n in range(0):"),
    ("an app comes back somewhere else", "harness/deploy.py", "                self._running[key] = await launch(port)", "                self._running[key] = await launch(0)"),
    ("compiled code is committed", "harness/products.py", '(repo_path / ".gitignore").write_text("__pycache__/\\n")', "pass"),
    ("a quiet model is waited for", "harness/box/gateway.mjs", "timer = setTimeout(() => quiet.abort(), quietMs);", ""),
    ("a comment counts as an answer", "harness/box/gateway.mjs", 'if (!said.startsWith(":") || said.includes("data:")) {', "if (true) {"),
    ("a call that was cut off costs nothing", "harness/box/gateway.mjs", "const usd = atMost(body.model, text.length, received);", "const usd = 0;"),
    ("a stage goes on when its work is of no use", "harness/stages.py", "                if is_off():", "                if False:"),
    ("a build goes on when its checks failed", "harness/pipeline.py", "return writing.done() and (writing.cancelled() or writing.exception() is not None)", "return False"),
    ("change: a check nobody looked at runs on", "harness/judge.py", "now = {i: old[i] for i in sent.still_right if i in old}", "now = dict(old)"),
    ("change: a difference is made to a difference", "harness/judge.py", "varied((now | old)[variant.like], variant)", "varied((old | now)[variant.like], variant)"),
    ("change: a difference that fits nowhere is forgotten", "harness/judge.py", "                if problems:\n", "                if False:\n"),
    ("change: items move while they are counted", "harness/judge.py", "                at[int(last)] = None\n", "                del at[int(last)]\n"),
    ("a reply that was cut off is lost", "harness/judge.py", "                    sent = what_stands_whole(cut, shape)\n                    wrong", "                    raise\n                    wrong"),
    ("half a check is taken for a whole one", "harness/judge.py", "        sent[[*sent][-1]].pop()\n", ""),
    ("the examiner pays for the rules twice", "harness/judge.py", "for s in mold.statements if s.id not in changed]", "for s in mold.statements]"),
    ("what was cut off cannot be read", "harness/models.py", 'call["cut_off"] = choice["message"].get("content") or ""', 'call["cut_off"] = ""'),
    ("a rehearsal forgets what was wrong", "harness/carry.py", 'if build := store.kept(before, "build"):', "if build := None:"),
]
ALSO = {"change: rules hold from when a request arrives": ("harness/channel.py", "if live is None or len(self.store.orders_of(product_id)) == 1:", "if True:"),
        "change: the old version takes new work": ("harness/store.py", "if (key := (o.run_id, o.order_id)) in made), None) if begun else None", "if (key := (o.run_id, o.order_id)) in made), None)"),
        "both of a box's deadlines are gone": ("harness/box/gateway.mjs", "if (process.env.LIFETIME_S)", "if (false)")}


def run_tests(edits: list[tuple[str, str, str]], router: bool = False) -> str | None:
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".venv", "var", "docs", ".env", "__pycache__", ".pytest_cache"))
        for file, old, new in edits:
            source = (copy / file).read_text()
            if source.count(old) != 1:
                sys.exit(f"the line to change is in {file} {source.count(old)} times, not once: {old}")
            (copy / file).write_text(source.replace(old, new))
        for file in {file for file, _, _ in edits if file.endswith(".py")}:
            compile((copy / file).read_text(), file, "exec")
        own = sorted({test for file, _, _ in edits for prefix, tests in OWN_TESTS.items() if file.startswith(prefix) for test in tests})
        command, where = [sys.executable, "-m", "pytest", "-x", "-p", "no:cacheprovider", *(own or TESTS)], copy
        if router or any(file.startswith("router/") for file, _, _ in edits):
            own = []
            command, where = ["sh", "-c", "node --test test/*.test.ts"], copy / "router"
        try:
            run = subprocess.run(command, cwd=where, capture_output=True, text=True, timeout=400 if own else 240)
        except subprocess.TimeoutExpired:
            return "(the tests never finished)"
        if run.returncode == 0:
            return None
        failed = next((line for line in run.stdout.splitlines() if line.startswith(("FAILED", "✖"))), "(no test named)")
        return failed.split(" - ")[0].removeprefix("FAILED ").removeprefix("✖ ")[:90]


def try_bug(bug: tuple[str, str, str, str]) -> str | None:
    name, file, right, wrong = bug
    return run_tests([(file, right, wrong)] + ([ALSO[name]] if name in ALSO else []))


def main() -> int:
    bugs = [b for b in BUGS + ROUTER_BUGS if b[1].startswith(tuple(sys.argv[1:]) or "")]
    if failed := run_tests([]) or run_tests([], router=True):
        print(f"The unchanged copy fails too, so nothing can be learned: {failed}")
        return 1
    print("control   the unchanged copy passes")
    with ThreadPoolExecutor(4) as pool:
        results = list(zip(bugs, pool.map(try_bug, bugs)))
    for (name, *_), caught_by in results:
        print(f"{'caught  ' if caught_by else 'SURVIVED'}  {name:46} {caught_by or ''}")
    caught = sum(bool(by) for _, by in results)
    print(f"\n{caught} of {len(results)} planted bugs caught")
    return 0 if caught == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
