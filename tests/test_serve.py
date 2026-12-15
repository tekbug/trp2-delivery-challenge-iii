import asyncio
import signal

import pytest
from starlette.applications import Starlette

from harness.serve import serving

pytestmark = pytest.mark.anyio


async def test_servers_that_overlap_leave_ctrl_c_alone():
    """E013: two gate runs side by side put back each other's handlers, and the harness could not be stopped any more."""
    before = [signal.getsignal(s) for s in (signal.SIGINT, signal.SIGTERM)]
    first_ends = asyncio.Event()

    async def first():
        async with serving(Starlette()):
            await first_ends.wait()

    running = asyncio.create_task(first())
    await asyncio.sleep(0.2)
    async with serving(Starlette()):
        assert [signal.getsignal(s) for s in (signal.SIGINT, signal.SIGTERM)] == before
        first_ends.set()
        await running
    assert [signal.getsignal(s) for s in (signal.SIGINT, signal.SIGTERM)] == before
