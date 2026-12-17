from typing import Any, Literal, NotRequired, TypedDict

from pydantic import BaseModel, ConfigDict, Field

OrderKind = Literal["new_product", "change"]
OrderState = Literal["queued", "discovering", "building", "testing", "deploying", "live", "failed"]
DeliveryStatus = Literal["handled", "deferred", "rejected"]

ANSWERS: frozenset[str] = frozenset({"handled", "deferred", "rejected"})


class World(BaseModel):
    model_config = ConfigDict(extra="allow")

    mcp_url: str
    factory_token: str = Field(repr=False)
    app_token: str = Field(repr=False)
    expires_at: Any = None


class Described(TypedDict):
    contract_version: str
    name: str
    version: str
    repo_url: str
    harnesses: list[str]
    models: list[str]


class Submitted(TypedDict):
    accepted: bool
    product_id: str
    message: str


class Release(TypedDict):
    product_id: str
    version: str
    repo_url: str
    commit_sha: str
    notes: str


WHAT_ARRIVES = """- `ticket.created`, and other kinds that end in `.created`: `payload` holds only ids, for example `{"ticket_id": "...", "order_id": "..."}`. \
An id is "" when it is not known. Read everything else with the services.
- Events from the client's services, with the event's own data as `payload`. `approval.decided` has `approval_id`, `subject`, `amount`, \
`decision` ("approved" or "rejected") and `by`. Its `approval_id` is the one that the request for approval returned.
- Scheduled jobs: kinds that start with `schedule.`, with at least `job` in `payload`, and often the period it is for, such as `"week": "2026-W51"` \
(an ISO week, Monday to Sunday). Without one, the period follows from `virtual_now`. No customer is waiting, and the same job can come twice.
- Events that no rule speaks of, for example the news that something the app did has now settled, as a kind that ends in `.settled` and with the ids it is about. They are news and no request: do nothing, and answer `handled`.
- The same request can come again later under another `request_id`, and the same event can come twice."""


def for_the_world(release: Release) -> dict[str, Any]:
    """The world refuses an address that is not https, and a product that has only a folder has none to give."""
    return {k: v for k, v in release.items() if k != "repo_url" or str(v).startswith("https://")}


class OrderStatus(TypedDict):
    state: OrderState
    stage: str
    note: str
    release: NotRequired[str]


class ProductRequest(TypedDict):
    request_id: str
    kind: str
    virtual_now: str
    payload: dict[str, Any]


class ProductReply(TypedDict):
    status: DeliveryStatus
    summary: str


class Delivered(TypedDict):
    request_id: str
    status: DeliveryStatus
    served_by_version: str
    summary: str
