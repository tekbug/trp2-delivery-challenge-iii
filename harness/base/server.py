from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from .runtime import ProductRuntime, TokenExpiredError


def create_app(runtime: ProductRuntime) -> Starlette:
    async def health(_: Request) -> JSONResponse:
        ok, body = runtime.health()
        return JSONResponse(body, status_code=200 if ok else 503)

    async def deliver(request: Request) -> JSONResponse:
        try:
            body = await request.json()
        except ValueError:
            return JSONResponse({"error": "request body must be JSON"}, status_code=400)
        if not isinstance(body, dict):
            return JSONResponse({"error": "request body must be a JSON object"}, status_code=400)
        request_id = body.get("request_id")
        kind = body.get("kind")
        virtual_now = body.get("virtual_now")
        payload = body.get("payload")
        if not (isinstance(request_id, str) and request_id and isinstance(kind, str) and kind
                and isinstance(virtual_now, str) and virtual_now and isinstance(payload, dict)):
            return JSONResponse(
                {"error": "request_id, kind, virtual_now (non-empty strings) and payload (object) are required"},
                status_code=400,
            )
        try:
            reply = await runtime.deliver(request_id, kind, virtual_now, payload, to_a_person=request.url.path == "/hand-over")
        except TokenExpiredError as exc:
            return JSONResponse({"error": str(exc)}, status_code=410)
        return JSONResponse({"status": reply.status, "summary": reply.summary})

    async def begun_by(request: Request) -> JSONResponse:
        body = await request.json()
        return JSONResponse({"version": runtime.begun_by(body["kind"], body["payload"])})

    return Starlette(routes=[
        Route("/begun-by", begun_by, methods=["POST"]),
        Route("/health", health, methods=["GET"]),
        Route("/deliver", deliver, methods=["POST"]),
        Route("/hand-over", deliver, methods=["POST"]),
    ])
