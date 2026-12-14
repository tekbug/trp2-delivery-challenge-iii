"""What may come back from a build into the harness's memory of the models."""

import json
import time

from harness.memory import ModelMemory

GLM = "openrouter/z-ai/glm-5.3"


def line(**fact) -> str:
    return json.dumps(fact, separators=(",", ":"))


def now() -> int:
    return int(time.time() * 1000)


def test_a_lesson_travels_from_one_build_to_the_next(tmp_path):
    memory = ModelMemory(tmp_path / "var" / "models.jsonl", [GLM])
    for name in ("first", "second"):
        (tmp_path / name).mkdir()
    lent_at = time.time() - 1
    copy = memory.lend(tmp_path / "first")
    lesson = line(at=now(), model=GLM, why="busy", s=1.2)
    copy.write_text(lesson + "\n")
    assert memory.take_back(copy, lent_at) == 1
    again = memory.lend(tmp_path / "second")
    assert again.read_text() == lesson + "\n"
    assert memory.take_back(again, time.time()) == 0, "what was lent is not added twice"
    assert memory.path.read_text() == lesson + "\n"


def test_nothing_but_facts_about_our_models_comes_back(tmp_path):
    memory = ModelMemory(tmp_path / "models.jsonl", [GLM])
    (tmp_path / "build").mkdir()
    copy = memory.lend(tmp_path / "build")
    good = line(at=now(), model=GLM, could=900, cached=800, s=2)
    copy.write_text("\n".join([
        "a customer's phone number",
        line(at=now(), model="openrouter/some/other"),
        line(at=now(), model=GLM, why="the client is called X"),
        line(at=now(), model=GLM, note="the client is called X"),
        line(at=now(), model=GLM, s="the client is called X"),
        line(at=now() + 10**9, model=GLM, why="missing"),
        line(model=GLM, why="missing"),
        f'{{"at":{now()},"model":"{GLM}","s":NaN}}',
        good.replace(",", ",  "),
        "[]",
        good,
    ]) + "\n")
    assert memory.take_back(copy, time.time() - 1) == 1
    assert memory.path.read_text() == good + "\n"
