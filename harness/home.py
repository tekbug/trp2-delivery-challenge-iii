import asyncio
import base64
import logging
import os
import subprocess
import time
from collections.abc import Awaitable
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit

import httpx2
import jwt

from .orders import OrderRun, without_secrets

log = logging.getLogger("harness.home")
GITHUB_API = "https://api.github.com"
GITHUB = "https://github.com"
MAIN = "HEAD:refs/heads/main"


class HomeError(Exception):
    pass


@dataclass(frozen=True)
class Byline:
    """Who commits, and for which run, order and issue."""

    name: str = "Verified Delivery Harness"
    email: str = "harness@invalid"
    run_id: str = ""
    order_id: str = ""
    issue: int | None = None

    def commit(self, folder: Path, subject: str, stage_id: int = 0) -> str:
        facts = {"Run": self.run_id, "Order": self.order_id, "Stage": stage_id, "Issue": f"#{self.issue}" if self.issue else ""}
        trailers = "\n".join(f"{name}: {value}" for name, value in facts.items() if value)
        _git(folder, "-c", f"user.name={self.name}", "-c", f"user.email={self.email}", "commit", "-qm", f"{subject}\n\n{trailers}".strip())
        return _git(folder, "rev-parse", "HEAD")


class Home:
    """Where a product's repository and issues can be seen. This one is only the folder on this machine, and has no issues."""

    async def prepare(self, product_id: str, about: str) -> Byline:
        return Byline()

    def url(self, product_id: str, repo_path: Path) -> str:
        return f"file://{repo_path}"

    async def push(self, product_id: str, repo_path: Path) -> None:
        return None

    async def open_issue(self, product_id: str, title: str, body: str) -> int | None:
        return None

    async def close_issue(self, product_id: str, number: int, said: str) -> None:
        return None


class RemoteHome(Home):
    """One git remote that takes the product, as the sandbox gives us. `{product}` in its address stands for the product's id."""

    def __init__(self, remote: str):
        self.remote = remote

    def url(self, product_id: str, repo_path: Path) -> str:
        at = urlsplit(self._address(product_id))
        return urlunsplit(at._replace(netloc=at.netloc.rpartition("@")[2]))

    async def push(self, product_id: str, repo_path: Path) -> None:
        try:
            await _push(repo_path, self._address(product_id))
        except HomeError as e:
            # Somebody else's commits are on its main branch. Ours must be in the remote all the same.
            if "rejected" not in str(e):
                raise
            await _push(repo_path, self._address(product_id), onto=f"HEAD:refs/heads/{product_id}")

    def _address(self, product_id: str) -> str:
        return self.remote.replace("{product}", product_id)


class GitHubHome(Home):
    """Repositories and issues made by a GitHub App, so that they carry the harness's own name and need nobody's personal key."""

    def __init__(self, *, app_id: str, private_key: str, owner: str, private: bool = True, api: str = GITHUB_API, git: str = GITHUB):
        self.app_id = app_id
        self.private_key = private_key
        self.owner = owner
        self.private = private
        self.api = api
        self.git = git
        self._token, self._token_ends = "", 0.0

    def url(self, product_id: str, repo_path: Path) -> str:
        return f"{self.git}/{self.owner}/{product_id}"

    async def prepare(self, product_id: str, about: str) -> Byline:
        async with httpx2.AsyncClient(timeout=15) as http:
            if await self._call(http, "GET", f"/repos/{self.owner}/{product_id}", may_miss=True) is None:
                await self._call(http, "POST", f"/orgs/{self.owner}/repos", {"name": product_id, "private": self.private, "description": about, "has_issues": True})
            name = f"{(await self._call(http, 'GET', '/app', as_app=True))['slug']}[bot]"
            bot = await self._call(http, "GET", f"/users/{name}")
        return Byline(name=name, email=f"{bot['id']}+{name}@users.noreply.github.com")

    async def push(self, product_id: str, repo_path: Path) -> None:
        async with httpx2.AsyncClient(timeout=15) as http:
            login = base64.b64encode(f"x-access-token:{await self._installed(http)}".encode()).decode()
        # In the environment and not in the address, so that the token stands in no list of processes and no error text.
        hidden = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"http.{self.git}/.extraheader", "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {login}"}
        await _push(repo_path, f"{self.git}/{self.owner}/{product_id}.git", hidden)

    async def open_issue(self, product_id: str, title: str, body: str) -> int | None:
        async with httpx2.AsyncClient(timeout=15) as http:
            return (await self._call(http, "POST", f"/repos/{self.owner}/{product_id}/issues", {"title": title, "body": body}))["number"]

    async def close_issue(self, product_id: str, number: int, said: str) -> None:
        issue = f"/repos/{self.owner}/{product_id}/issues/{number}"
        async with httpx2.AsyncClient(timeout=15) as http:
            await self._call(http, "POST", f"{issue}/comments", {"body": said})
            await self._call(http, "PATCH", issue, {"state": "closed"})

    async def _installed(self, http: httpx2.AsyncClient) -> str:
        if time.time() > self._token_ends - 300:
            where = await self._call(http, "GET", f"/orgs/{self.owner}/installation", as_app=True)
            made = await self._call(http, "POST", f"/app/installations/{where['id']}/access_tokens", as_app=True)
            self._token, self._token_ends = made["token"], datetime.fromisoformat(made["expires_at"]).timestamp()
        return self._token

    async def _call(self, http: httpx2.AsyncClient, method: str, path: str, body: dict[str, Any] | None = None, *, as_app: bool = False, may_miss: bool = False) -> Any:
        now = int(time.time())
        key = jwt.encode({"iat": now - 60, "exp": now + 540, "iss": self.app_id}, self.private_key, algorithm="RS256") if as_app else await self._installed(http)
        answer = await http.request(method, f"{self.api}{path}", json=body, headers={"Authorization": f"Bearer {key}", "Accept": "application/vnd.github+json"})
        if may_miss and answer.status_code == 404:
            return None
        if answer.status_code >= 300:
            raise HomeError(f"GitHub answered {answer.status_code} to {method} {path}: {answer.text[:200]}")
        return answer.json()


class OrderHome:
    """A product's home as one order uses it. What goes wrong there is kept and never stops the order."""

    def __init__(self, home: Home, run: OrderRun, repo_path: Path, *, most_s: float = 30.0):
        self.home = home
        self.run = run
        self.repo_path = repo_path
        self.most_s = most_s
        self.product_id = run.order.product_id
        self.state: dict[str, Any] = {"order_issue": None, "open_issue": None, "by": {}, "problems": []} | (run.kept("home") or {})

    async def begin(self) -> None:
        order = self.run.order
        if not self.state["by"]:
            by = await self._try("prepare the repository", self.home.prepare(self.product_id, f"An app for {order.client_name}, built by the Verified Delivery Harness"))
            self._keep(by={"name": by.name, "email": by.email} if by else {})
        if self.state["order_issue"] is None:
            asked = "\n".join(f"> {line}" for line in order.request_text.splitlines())
            title = f"Change the app: {order.client_name}" if order.kind == "change" else f"Build the app: {order.client_name}"
            body = f"{asked}\n\nOrder `{order.order_id}` of run `{order.run_id}`.\n\nDone when every hidden check passes and the new version answers the client's traffic."
            self._keep(order_issue=await self._try("open the order's issue", self.home.open_issue(self.product_id, title, without_secrets(body, order))))

    def byline(self) -> Byline:
        issue = self.state["open_issue"] or self.state["order_issue"]
        return replace(Byline(**self.state["by"]), run_id=self.run.order.run_id, order_id=self.run.order.order_id, issue=issue)

    async def found(self, title: str, symptoms: list[str]) -> None:
        """What the checks found, in the words the builder gets."""
        await self.fixed("Another try follows, with what the checks found this time.")
        self._keep(open_issue=await self._try("open an issue", self.home.open_issue(self.product_id, title, "\n".join(f"- {s}" for s in symptoms))))

    async def fixed(self, said: str) -> None:
        if number := self.state["open_issue"]:
            await self._try("close an issue", self.home.close_issue(self.product_id, number, said))
            self._keep(open_issue=None)

    async def push(self) -> str:
        """The address of the product, where the newest commit can be found."""
        at = self.home.url(self.product_id, self.repo_path)
        return at if await self._try("push", self._pushed()) else Home().url(self.product_id, self.repo_path)

    async def finished(self, said: str) -> None:
        if number := self.state["order_issue"]:
            await self._try("close the order's issue", self.home.close_issue(self.product_id, number, said))

    async def _pushed(self) -> bool:
        await self.home.push(self.product_id, self.repo_path)
        return True

    async def _try(self, what: str, doing: Awaitable[Any]) -> Any:
        try:
            async with asyncio.timeout(self.most_s):
                return await doing
        except (HomeError, httpx2.HTTPError, TimeoutError, KeyError, ValueError, jwt.PyJWTError) as e:
            problem = without_secrets(f"could not {what}: {type(e).__name__} {e}"[:300], self.run.order)
            log.warning("%s: %s", self.product_id, problem)
            self._keep(problems=[*self.state["problems"], problem])
            return None

    def _keep(self, **changes: Any) -> None:
        self.state |= changes
        self.run.keep("home", self.state)


def home_from_env(env: dict[str, str]) -> Home:
    if remote := env.get("SIMHOURS_GIT_REMOTE", "").strip():
        return RemoteHome(remote)
    if not (app_id := env.get("GITHUB_APP_ID", "").strip()):
        return Home()
    return GitHubHome(app_id=app_id, private_key=Path(env["GITHUB_APP_KEY_FILE"]).expanduser().read_text(), owner=env["GITHUB_OWNER"].strip(),
                      private=env.get("GITHUB_PUBLIC", "").strip() != "1")


async def _push(repo_path: Path, address: str, env: dict[str, str] | None = None, onto: str = MAIN) -> None:
    process = await asyncio.create_subprocess_exec("git", "push", "-q", address, onto, cwd=repo_path, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
                                                   env={**os.environ, "GIT_TERMINAL_PROMPT": "0", **(env or {})})
    try:
        said, _ = await process.communicate()
    except asyncio.CancelledError:
        process.kill()
        raise
    if process.returncode != 0:
        login = urlsplit(address).netloc.rpartition("@")[0]
        text = said.decode(errors="replace").strip()[-200:]
        raise HomeError(f"git push: {text.replace(login, '[hidden]') if login else text}")


def _git(folder: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True, check=True).stdout.strip()
