"""Effect declarations of the music-request tools (CONN-ARR-MCP-SUITE-R016).

The bound proof enumerates the SERVED tools: the connector is built offline
and every tool the branch's music-request composites serve is listed, then
checked against the effect table below — each read served read-only, the
write served destructive and declared destructive on its method. The table
is keyed by served name and completeness is checked in both directions, so a
tool renamed or dropped without an entry fails the enumeration. The reads'
read-only declaration is explicit on the method (the verb the composite
sends), never left to the SDK's name-token classifier.
"""

from __future__ import annotations

import asyncio

import pytest
from scion_sdk.connector import build_server
from scion_sdk.mcp.destructive import is_declared_destructive

from arr_mcp.api.api_client_lidarr import Api as LidarrApi

PACKAGE = "arr_mcp"

#: The effect every served music-request tool must carry, by served name:
#: a read is served read-only, the write is served destructive and its
#: method carries the explicit destructive declaration.
EFFECTS: dict[str, str] = {
    "lidarr_get_acquisition_readiness": "read",
    "lidarr_resolve_song": "read",
    "lidarr_request_album": "write",
    "lidarr_get_album_progress": "read",
}


@pytest.fixture(scope="module")
def served() -> dict[str, object]:
    """The tools the connector serves, by served name, from an offline build."""

    async def _listed():
        _, mcp = build_server(
            PACKAGE, command_args=["--transport", "stdio", "--auth-type", "none"]
        )
        return {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(_listed())


def _served_music_request_tools(served: dict[str, object]) -> set[str]:
    """The served names of the tools backed by the music-request methods."""
    methods = {name.removeprefix("lidarr_") for name in EFFECTS}
    return {
        name
        for name in served
        if any(name == method or name.endswith("_" + method) for method in methods)
    }


# spec: CONN-ARR-MCP-SUITE-R016
def test_every_served_music_request_tool_carries_its_declared_effect(
    served: dict[str, object],
) -> None:
    assert _served_music_request_tools(served) == set(EFFECTS)
    for name, effect in sorted(EFFECTS.items()):
        annotations = served[name].annotations
        if effect == "read":
            assert annotations.read_only_hint is True
            assert annotations.destructive_hint is False
        else:
            assert annotations.destructive_hint is True
            method = getattr(LidarrApi, name.removeprefix("lidarr_"))
            assert is_declared_destructive(method) is True


# spec: CONN-ARR-MCP-SUITE-R016
def test_every_music_request_read_declares_its_read_only_verb_explicitly() -> None:
    for name, effect in sorted(EFFECTS.items()):
        if effect != "read":
            continue
        method = getattr(LidarrApi, name.removeprefix("lidarr_"))
        assert getattr(method, "__http_method__", "") == "GET"
