from typing import Any, Literal, TypedDict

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


class OrderStatus(TypedDict):
    state: OrderState
    stage: str
    note: str
    release: Release | None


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
