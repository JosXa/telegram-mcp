"""A Telegram disconnect cancels pending requests; the MCP server must outlive it."""

import asyncio

import anyio
import pytest
from mcp.shared.memory import create_connected_server_and_client_session

from telegram_mcp.runtime import mcp


@pytest.fixture
def telegram_request():
    pending = {}

    async def pending_telegram_request() -> str:
        pending["response"] = asyncio.get_running_loop().create_future()
        pending["started"].set()
        return await pending["response"]

    mcp.add_tool(pending_telegram_request)
    yield pending
    mcp.remove_tool("pending_telegram_request")


@pytest.mark.asyncio
@pytest.mark.parametrize("tool_timeout", ["55", "0"])
async def test_server_survives_disconnect_during_a_request(
    telegram_request, monkeypatch, tool_timeout
):
    monkeypatch.setenv("TELEGRAM_TOOL_TIMEOUT_SECONDS", tool_timeout)
    telegram_request["started"] = anyio.Event()
    results = []

    with anyio.fail_after(5):
        async with create_connected_server_and_client_session(mcp._mcp_server) as session:

            async def call():
                results.append(await session.call_tool("pending_telegram_request", {}))

            async with anyio.create_task_group() as calls:
                calls.start_soon(call)
                await telegram_request["started"].wait()
                telegram_request["response"].cancel()

            await session.send_ping()

    assert results[0].isError
    assert "GEN-DISCONNECTED" in results[0].content[0].text
