import subprocess
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from harness.contract import Release, World
from harness.home import GitHubHome, Home, OrderHome, RemoteHome, home_from_env
from harness.orders import OrderRun
from harness.products import prepare_product_repo
from harness.publish import publish
from harness.serve import serving
from harness.store import Caps, Store
from tests.conftest import WORLD
from tests.test_pipeline import _sample_mold

pytestmark = pytest.mark.anyio
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048).private_bytes(
    serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()


class FakeGitHub:
    def __init__(self, shelf: Path, broken: bool = False):
        self.shelf = shelf
        self.broken = broken
        self.issues: dict[int, dict] = {}
        self.created: list[dict] = []
        self.app = Starlette(routes=[Route("/{path:path}", self._answer, methods=["GET", "POST", "PATCH"])])

    async def _answer(self, request):
        body = await request.json() if await request.body() else {}
        if self.broken:
            return JSONResponse({"message": "down"}, 503)
        match request.method, request.path_params["path"].split("/"):
            case "GET", ["app"]:
                return JSONResponse({"slug": "our-harness"})
            case "GET", ["users", name]:
                return JSONResponse({"id": 77, "login": name})
            case "GET", ["orgs", "acme", "installation"]:
                return JSONResponse({"id": 5})
            case "POST", ["app", "installations", "5", "access_tokens"]:
                return JSONResponse({"token": "t-1", "expires_at": "2099-01-01T00:00:00Z"}, 201)
            case "GET", ["repos", "acme", name]:
                there = (self.shelf / "acme" / f"{name}.git").exists()
                return JSONResponse({"name": name} if there else {"message": "Not Found"}, 200 if there else 404)
            case "POST", ["orgs", "acme", "repos"]:
                self.created.append(body)
                subprocess.run(["git", "init", "-q", "--bare", self.shelf / "acme" / f"{body['name']}.git"], check=True)
                return JSONResponse({}, 201)
            case "POST", ["repos", "acme", _, "issues"]:
                self.issues[number := len(self.issues) + 1] = body | {"state": "open", "said": []}
                return JSONResponse({"number": number}, 201)
            case "POST", ["repos", "acme", _, "issues", number, "comments"]:
                self.issues[int(number)]["said"].append(body["body"])
                return JSONResponse({}, 201)
            case "PATCH", ["repos", "acme", _, "issues", number]:
                self.issues[int(number)] |= body
                return JSONResponse({})
        return JSONResponse({"message": "not here"}, 404)


def _run(store: Store) -> OrderRun:
    store.add_order(run_id="run-1", order_id="order-1", kind="new_product", product_id="p-1", client_name="Tool Library", request_text="We lend tools.",
                    world=World(**WORLD), virtual_now="2026-12-18T09:00:00Z", model_gateway=None)
    return OrderRun(store.order("run-1", "order-1"), store, Caps())


def _log(repo: Path, what: str) -> str:
    return subprocess.run(["git", "log", f"--format={what}", "main" if repo.suffix == ".git" else "HEAD"], cwd=repo, capture_output=True, text=True, check=True).stdout


async def test_a_product_gets_its_repository_issues_and_commits_that_name_them(tmp_path):
    github, store, repo = FakeGitHub(tmp_path / "shelf"), Store(tmp_path / "h.db"), tmp_path / "repos" / "p-1"
    async with serving(github.app) as api:
        ours = GitHubHome(app_id="1", private_key=KEY, owner="acme", api=api, git=f"file://{tmp_path / 'shelf'}")
        home = OrderHome(ours, _run(store), repo)
        await home.begin()
        await OrderHome(ours, home.run, repo).begin()
        assert len(github.created) == len(github.issues) == 1 and github.created[0]["private"], "a restart makes nothing twice"

        prepare_product_repo(repo, mold=_sample_mold(), services=[], byline=home.byline())
        await home.found("Version 1, try 1: 1 of 9 hidden checks failed", ["The late fee is wrong."])
        (repo / "app.py").write_text("x = 1\n")
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        fix = home.byline().commit(repo, "build-2: correct what the hidden checks found", 12)
        await home.fixed("Every hidden check passes.")
        assert await home.push() == f"file://{tmp_path / 'shelf'}/acme/p-1"
        await home.finished("Version 1 is live.")

    there = tmp_path / "shelf" / "acme" / "p-1.git"
    assert _log(there, "%H").split()[0] == fix
    assert "Run: run-1\nOrder: order-1\nStage: 12\nIssue: #2" in _log(there, "%b") and "Issue: #1" in _log(there, "%b")
    assert set(_log(there, "%an <%ae>").splitlines()) == {"our-harness[bot] <77+our-harness[bot]@users.noreply.github.com>"}
    assert [(i["state"], len(i["said"])) for i in github.issues.values()] == [("closed", 1), ("closed", 1)]
    assert "The late fee is wrong." in github.issues[2]["body"] and "We lend tools." in github.issues[1]["body"]
    store.close()


async def test_the_checks_go_to_a_repository_of_their_own_after_the_run(tmp_path):
    github, store = FakeGitHub(tmp_path / "shelf"), Store(tmp_path / "h.db")
    run, made = _run(store), prepare_product_repo(tmp_path / "repos" / "p-1", mold=_sample_mold(), services=[])
    run.go_live(Release(product_id="p-1", version="1", repo_url="file:///here", commit_sha=made, notes=""), "http://127.0.0.1:1")
    (tmp_path / "checks" / "p-1" / "v1").mkdir(parents=True)
    (tmp_path / "checks" / "p-1" / "v1" / "suite.json").write_text("{}")
    async with serving(github.app) as api:
        ours = GitHubHome(app_id="1", private_key=KEY, owner="acme", api=api, git=f"file://{tmp_path / 'shelf'}")
        for _ in range(2):
            await publish(store, ours, tmp_path, ["p-1"])
    there = tmp_path / "shelf" / "acme"
    assert _log(there / "p-1.git", "%H").strip() == made and store.released("p-1")[0]["repo_url"].endswith("/acme/p-1")
    assert _log(there / "hidden-checks.git", "%s|%b").strip().endswith("Run: run-1\nOrder: order-1") and len(_log(there / "hidden-checks.git", "%H").split()) == 1
    store.close()


async def test_github_being_down_stops_nothing_and_is_written_down(tmp_path):
    store, repo = Store(tmp_path / "h.db"), tmp_path / "repos" / "p-1"
    async with serving(FakeGitHub(tmp_path / "shelf", broken=True).app) as api:
        home = OrderHome(GitHubHome(app_id="1", private_key=KEY, owner="acme", api=api), _run(store), repo)
        await home.begin()
        prepare_product_repo(repo, mold=_sample_mold(), services=[], byline=home.byline())
        assert await home.push() == f"file://{repo}"
        await home.finished("Version 1 is live.")
    assert _log(repo, "%an").strip() == "Verified Delivery Harness" and "Run: run-1" in _log(repo, "%b")
    assert any("503" in p for p in home.run.kept("home")["problems"])
    store.close()


async def test_the_sandbox_remote_gets_every_commit_and_its_login_is_never_shown(tmp_path):
    subprocess.run(["git", "init", "-q", "--bare", tmp_path / "remote.git"], check=True)
    store, repo = Store(tmp_path / "h.db"), tmp_path / "repos" / "p-1"
    home = OrderHome(home_from_env({"SIMHOURS_GIT_REMOTE": str(tmp_path / "remote.git"), "GITHUB_APP_ID": "1"}), _run(store), repo)
    await home.begin()
    sha = prepare_product_repo(repo, mold=_sample_mold(), services=[], byline=home.byline())
    await home.push()
    assert _log(tmp_path / "remote.git", "%H").strip() == sha
    assert RemoteHome("https://me:hunter2@git.test/{product}.git").url("p-1", repo) == "https://git.test/p-1.git"

    home.home = RemoteHome("http://me:hunter2@127.0.0.1:9/x.git")
    assert await home.push() == f"file://{repo}"
    assert home.state["problems"] and "hunter2" not in str(home.state)
    assert type(home_from_env({})) is Home
    store.close()
