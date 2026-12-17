import argparse
import asyncio
import importlib
import os
import socket
import sys
from pathlib import Path

import uvicorn

from .reader import ModelFactReader, parse_model_spec
from .runtime import DeliveryHandler, ProductRuntime
from .server import create_app
from .store import ProductStore
from .world import McpWorld


def load_hand_over(spec: str) -> DeliveryHandler | None:
    return getattr(importlib.import_module(spec.partition(":")[0]), "hand_over", None)


def load_handler(spec: str) -> DeliveryHandler:
    module_name, sep, attr = spec.partition(":")
    if not sep or not module_name or not attr:
        raise ValueError(f"handler must be module:callable, not {spec!r}")
    module = importlib.import_module(module_name)
    handler = getattr(module, attr)
    if not callable(handler):
        raise ValueError(f"{spec!r} is not callable")
    return handler


def reader_from_env() -> ModelFactReader | None:
    url = os.environ.get("PRODUCT_MODEL_URL", "").strip()
    key = os.environ.get("PRODUCT_MODEL_KEY", "").strip()
    raw_models = os.environ.get("PRODUCT_MODELS", "").strip()
    if not url or not raw_models:
        return None
    specs = tuple(parse_model_spec(m) for m in raw_models.split(",") if m.strip())
    if not specs:
        return None
    patience = os.environ.get("PRODUCT_MODEL_PATIENCE_S", "").strip()
    return ModelFactReader(base_url=url, api_key=key, models=specs, **({"patience_s": float(patience)} if patience else {}))


async def run_server(args: argparse.Namespace) -> None:
    world_url = os.environ.get("WORLD_MCP_URL", "").strip()
    app_token = os.environ.get("APP_TOKEN", "").strip()
    if not world_url or not app_token:
        sys.exit("WORLD_MCP_URL and APP_TOKEN must be set in the environment.")
    store = ProductStore(args.db, trace_path=args.trace or None)
    store.hide(app_token, os.environ.get("PRODUCT_MODEL_KEY", ""))
    runtime = ProductRuntime(
        handler=load_handler(args.app),
        hand_over=load_hand_over(args.app),
        store=store,
        world=McpWorld(world_url, app_token),
        version=args.version,
        product_id=args.product_id,
        reader=reader_from_env(),
    )
    app = create_app(runtime)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((args.host, args.port))
    bound_port = sock.getsockname()[1]
    url = f"http://{args.host}:{bound_port}"
    server = uvicorn.Server(uvicorn.Config(app, host=args.host, port=bound_port, log_level="warning"))
    task = asyncio.create_task(server.serve(sockets=[sock]))
    try:
        while not server.started:
            if task.done():
                task.result()
            await asyncio.sleep(0.01)
        if args.ready_file:
            Path(args.ready_file).write_text(url + "\n", encoding="utf-8")
        print(f"READY {url}", flush=True)
        await task
    finally:
        sock.close()
        store.close()


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m base")
    parser.add_argument("--app", required=True, help="module:callable handling DeliveryContext -> Reply")
    parser.add_argument("--db", required=True, help="path to shared SQLite product database")
    parser.add_argument("--version", required=True, help="version label for this process")
    parser.add_argument("--product-id", default="", help="product identifier reported by /health")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--trace", default="", help="optional JSONL step trace path")
    parser.add_argument("--ready-file", default="", help="optional file to write the listening URL into")
    asyncio.run(run_server(parser.parse_args()))


if __name__ == "__main__":
    main()
