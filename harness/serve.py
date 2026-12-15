import asyncio
import socket
from contextlib import asynccontextmanager, nullcontext

import uvicorn


class _Quiet(uvicorn.Server):
    """Leaves Ctrl-C to the program. Two servers that overlap would put back each other's handlers, and the program could not be stopped."""

    def capture_signals(self):
        return nullcontext()


@asynccontextmanager
async def serving(app):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = _Quiet(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    task = asyncio.create_task(server.serve())
    while not server.started:
        if task.done():
            task.result()
        await asyncio.sleep(0.01)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        await task
