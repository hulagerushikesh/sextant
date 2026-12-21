"""What the server tells a client about each tool, and the check prompt.

A client (Claude Desktop, a directory such as Glama) reads a tool's title and
its hints to show it and to decide whether to ask before running it. The
hints must agree with the read/write split the web host enforces
(`scope.READ_TOOLS`, `scope.WRITE_TOOLS`): a tool that writes but says it only
reads would be run without the user being asked.
"""

from __future__ import annotations

import pytest
from mcp.types import GetPromptResult, TextContent

from sextant.mcp_server.scope import READ_TOOLS, WRITE_TOOLS
from sextant.vector_db import server


@pytest.fixture
async def tools():
    return {tool.name: tool for tool in await server.mcp.list_tools()}


async def test_every_tool_has_a_title_and_hints(tools):
    for name, tool in tools.items():
        assert tool.title, f"{name} has no title"
        assert tool.annotations is not None, f"{name} has no hints"
        assert tool.annotations.open_world_hint is False, f"{name} claims to reach outside"


async def test_the_hints_agree_with_the_read_write_split(tools):
    for name, tool in tools.items():
        assert name in READ_TOOLS | WRITE_TOOLS, f"{name} is on neither side"
        reads_only = tool.annotations.read_only_hint
        assert reads_only is (name in READ_TOOLS), f"{name} says read_only={reads_only}"
        if name in WRITE_TOOLS:
            assert tool.annotations.destructive_hint is True, f"{name} can overwrite"


def test_the_removal_tool_is_labelled_as_a_write():
    """`kb_forget` is registered only under the web host, so it is checked here."""
    assert server._WRITES.read_only_hint is False and server._WRITES.destructive_hint is True
    assert "kb_forget" in WRITE_TOOLS


async def test_the_check_prompt_is_offered_and_names_real_tools(tools):
    (prompt,) = await server.mcp.list_prompts()
    assert prompt.name == "check-sextant" and prompt.title
    assert prompt.arguments == []
    got = await server.mcp.get_prompt("check-sextant")
    assert isinstance(got, GetPromptResult)
    (message,) = got.messages
    assert message.role == "user" and isinstance(message.content, TextContent)
    words = message.content.text.split()
    named = {word.strip(",.") for word in words if word.startswith("kb_")}
    assert named and named <= set(tools), f"the prompt names tools that do not exist: {named}"
