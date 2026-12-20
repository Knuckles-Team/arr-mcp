"""The served-effect enumeration of the whole tool surface.

Row: CONN-ARR-MCP-CONNECTOR-CONTENT-R006. The bound proof enumerates the
SERVED surface: the connector is built offline and every tool is listed,
then checked against the one declared mechanism of ``arr_mcp.tool_effects``
— a tool is served destructive exactly when its Api method or served
function carries the explicit ``destructive_operation`` declaration, the
write-verb loop declared every POST/PUT/PATCH/DELETE method, the explicit
tables name every gate-forced, value-bearing, hand-written and ingest
tool, and every closed configuration read serves its closed named model
and narrows the upstream body to that allowlist. Completeness is checked
in both directions, so a tool renamed or dropped without an entry fails
the enumeration, and removing one declaration fails the bound tests.
"""

from __future__ import annotations

import asyncio
import json
import re
import secrets
from typing import Any

import pytest
from scion_sdk.connector import build_server
from scion_sdk.mcp.destructive import is_declared_destructive
from scion_sdk.mcp.method_tools import operation_verb

from arr_mcp import tool_effects
from arr_mcp.api.api_client_bazarr import Api as BazarrApi
from arr_mcp.api.api_client_chaptarr import Api as ChaptarrApi
from arr_mcp.api.api_client_lidarr import Api as LidarrApi
from arr_mcp.api.api_client_prowlarr import Api as ProwlarrApi
from arr_mcp.api.api_client_radarr import Api as RadarrApi
from arr_mcp.api.api_client_seerr import Api as SeerrApi
from arr_mcp.api.api_client_sonarr import Api as SonarrApi

PACKAGE = "arr_mcp"

#: The HTTP verbs the import-time loop declares destructive.
WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

#: The generated clients, keyed by the served-name prefix of their tools.
CLIENTS: dict[str, type] = {
    "bazarr": BazarrApi,
    "chaptarr": ChaptarrApi,
    "lidarr": LidarrApi,
    "prowlarr": ProwlarrApi,
    "radarr": RadarrApi,
    "seerr": SeerrApi,
    "sonarr": SonarrApi,
}

#: The fleet gate's name-token classification (rca4/effect-check.py), used
#: to recompute the gate-forced set independently of the declaration table.
GATE_WRITE_TOKENS = frozenset(
    {
        "reconcile",
        "link",
        "unlink",
        "login",
        "init",
        "seal",
        "unseal",
        "join",
        "sign",
        "create",
        "update",
        "delete",
        "remove",
        "set",
        "add",
        "ensure",
        "grant",
        "revoke",
        "send",
        "map",
        "unmap",
        "request",
        "enable",
        "disable",
        "logout",
        "reset",
        "write",
        "put",
        "post",
        "patch",
        "invite",
        "assign",
        "unassign",
        "rotate",
        "reveal",
        "approve",
        "merge",
        "block",
        "unblock",
        "activate",
        "deactivate",
        "sync",
        "import",
        "run",
        "trigger",
        "start",
        "stop",
        "restart",
        "kill",
        "cancel",
        "upload",
        "move",
        "rename",
        "archive",
        "unarchive",
    }
)
GATE_READ_HINTS = frozenset({"status", "lookup", "list", "health", "metadata"})

#: The field names a closed configuration model must never carry.
SECRET_SHAPED_FIELD = re.compile(
    r"(token|secret|passw|api_?key|credential|cookie)", re.IGNORECASE
)

#: The gate's hollow-model field set.
HOLLOW_FIELDS = {"id", "name", "uid", "uuid", "title", "label"}


@pytest.fixture(scope="module")
def served() -> dict[str, Any]:
    """The tools the connector serves, by served name, from an offline build."""

    async def _listed():
        _, mcp = build_server(
            PACKAGE, command_args=["--transport", "stdio", "--auth-type", "none"]
        )
        return {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(_listed())


def _method_of(tool_name: str):
    """The Api method one served tool dispatches to, or ``None``."""
    prefix, _, rest = tool_name.partition("_")
    cls = CLIENTS.get(prefix)
    if cls is None or not rest:
        return None
    member = getattr(cls, rest, None)
    return member if callable(member) else None


def _write_verb_tool_names() -> set[str]:
    """Every served tool name whose Api method declares a write verb."""
    names: set[str] = set()
    for prefix, cls in CLIENTS.items():
        for method_name, member in vars(cls).items():
            if method_name.startswith("_") or not callable(member):
                continue
            if operation_verb(member) in WRITE_VERBS:
                names.add(f"{prefix}_{method_name}")
    return names


def _declared_effect(name: str, tool: Any) -> bool:
    """Whether one served tool's declaration says destructive."""
    method = _method_of(name)
    if method is not None:
        return is_declared_destructive(method)
    served_fn = getattr(tool, "fn", None)
    return served_fn is not None and is_declared_destructive(served_fn)


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_every_served_tool_matches_its_declared_effect(
    served: dict[str, Any],
) -> None:
    """The whole-surface enumeration: served effect follows declaration."""
    expected_destructive = (
        tool_effects._GATE_FORCED_DESTRUCTIVE_TOOLS
        | tool_effects._VALUE_BEARING_DESTRUCTIVE_TOOLS
        | tool_effects._HAND_WRITTEN_WRITE_TOOLS
        | tool_effects._INGEST_TOOLS
        | _write_verb_tool_names()
    )
    assert expected_destructive <= set(served), (
        "a declared tool the connector no longer serves"
    )
    for name, tool in sorted(served.items()):
        declared = _declared_effect(name, tool)
        expected = name in expected_destructive
        assert declared is expected, f"{name}: the declaration and the tables disagree"
        annotations = tool.annotations
        assert annotations is not None, f"{name}: no served annotations"
        assert annotations.destructive_hint is expected, (
            f"{name}: served effect does not follow its declaration"
        )
        assert annotations.read_only_hint is not expected, (
            f"{name}: a read must be served read-only"
        )


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_no_tool_is_served_destructive_without_a_declaration_basis(
    served: dict[str, Any],
) -> None:
    """The served name never overrides the declaration."""
    for name, tool in sorted(served.items()):
        if tool.annotations.destructive_hint is True:
            assert _declared_effect(name, tool) is True, (
                f"{name}: served destructive without a declaration"
            )


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_every_write_verb_api_method_is_declared_destructive() -> None:
    """The import-time loop declared every POST/PUT/PATCH/DELETE method."""
    for prefix, cls in sorted(CLIENTS.items()):
        for method_name, member in vars(cls).items():
            if method_name.startswith("_") or not callable(member):
                continue
            if operation_verb(member) in WRITE_VERBS:
                assert is_declared_destructive(member), (
                    f"{prefix}_{method_name}: a write verb without the declaration"
                )


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_the_gate_forced_reads_are_declared_and_served_destructive(
    served: dict[str, Any],
) -> None:
    """The name-write GET reads carry the declaration the gate forces."""
    recomputed = set()
    for name in served:
        method = _method_of(name)
        if method is None or operation_verb(method) != "GET":
            continue
        words = set(name.casefold().split("_"))
        if (words & GATE_WRITE_TOKENS) and not (words & GATE_READ_HINTS):
            recomputed.add(name)
    assert tool_effects._GATE_FORCED_DESTRUCTIVE_TOOLS == recomputed, (
        "the gate-forced table and the served surface disagree"
    )
    for name in sorted(tool_effects._GATE_FORCED_DESTRUCTIVE_TOOLS):
        method = _method_of(name)
        assert method is not None and operation_verb(method) == "GET", name
        assert is_declared_destructive(method), name
        assert served[name].annotations.destructive_hint is True, name


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_every_value_bearing_read_is_declared_and_served_destructive(
    served: dict[str, Any],
) -> None:
    """The credential-capable reads are destructive with their real content."""
    for name in sorted(tool_effects._VALUE_BEARING_DESTRUCTIVE_TOOLS):
        assert name in served, name
        method = _method_of(name)
        assert method is not None, name
        assert is_declared_destructive(method), name
        assert served[name].annotations.destructive_hint is True, name
        assert served[name].annotations.read_only_hint is False, name


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_the_hand_written_writes_carry_their_declaration() -> None:
    """The composite writes and the KG ingest tool are declared."""
    assert is_declared_destructive(RadarrApi.add_movie)
    assert is_declared_destructive(SonarrApi.add_series)
    assert is_declared_destructive(LidarrApi.request_album)


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_the_kg_ingest_tool_is_declared_on_its_served_function(
    served: dict[str, Any],
) -> None:
    """The ingest tool dispatches to no Api method; its function carries it."""
    tool = served["arr_ingest_library"]
    assert _method_of("arr_ingest_library") is None
    assert is_declared_destructive(tool.fn)
    assert tool.annotations.destructive_hint is True
    assert tool.annotations.read_only_hint is False


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_the_verb_less_reads_are_served_read_only(
    served: dict[str, Any],
) -> None:
    """The hand-written reads without a verb line are served read-only."""
    for name in sorted(tool_effects._VERB_LESS_READ_TOOLS):
        assert name in served, name
        assert is_declared_destructive(_method_of(name)) is False, name
        assert served[name].annotations.read_only_hint is True, name
        assert served[name].annotations.destructive_hint is False, name


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_every_closed_configuration_read_serves_its_closed_model(
    served: dict[str, Any],
) -> None:
    """Every modeled read serves the closed envelope of its named model."""
    for tool_name, (model, shape) in sorted(tool_effects._CLOSED_OUTPUT_MODELS.items()):
        tool = served[tool_name]
        assert tool.annotations.read_only_hint is True, tool_name
        schema = tool.output_schema
        assert schema is not None, tool_name
        assert schema.get("additionalProperties") is False, tool_name
        properties = schema.get("properties") or {}
        assert properties, tool_name
        assert set(schema.get("required") or []) <= set(properties), tool_name
        if shape == "object":
            assert set(properties) == set(model.model_fields), tool_name
        elif shape == "wrapped-array":
            assert set(properties) == {"result"}, tool_name
            assert schema.get("x-fastmcp-wrap-result") is True, tool_name
            items = properties["result"].get("items") or {}
            assert set(items.get("properties") or {}) == set(model.model_fields), (
                tool_name
            )
        else:
            assert shape == "data-array", tool_name
            assert set(properties) == {"data"}, tool_name
            items = properties["data"].get("items") or {}
            assert set(items.get("properties") or {}) == set(model.model_fields), (
                tool_name
            )
        model_fields = set(model.model_fields)
        assert not (model_fields and model_fields <= HOLLOW_FIELDS), (
            f"{tool_name}: a read model with only id or name fields is a defect"
        )


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_no_closed_model_carries_a_secret_shaped_field() -> None:
    """The credential-capable reads are destructive, never quietly modeled."""
    seen: set[type] = set()

    def visit(model: type) -> None:
        if model in seen:
            return
        seen.add(model)
        for field in model.model_fields:
            assert not SECRET_SHAPED_FIELD.search(field), (
                f"{model.__name__}.{field}: a secret-shaped field in a closed model"
            )
        for field in model.model_fields.values():
            nested = tool_effects._nested_model(field.annotation)
            if nested is not None:
                visit(nested)

    for _tool_name, (model, _shape) in sorted(
        tool_effects._CLOSED_OUTPUT_MODELS.items()
    ):
        visit(model)


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_a_modeled_read_narrows_the_upstream_body_to_its_allowlist() -> None:
    """A run-time-minted secret-shaped key never leaves the connector."""
    poison = secrets.token_hex(16)
    model = tool_effects.SonarrNamingConfig
    spec = tool_effects._allowlist_of(model)
    raw = {field: 1 for field in model.model_fields if field != "id"}
    raw["id"] = 7
    raw["apiKey"] = poison
    raw["x-upstream-new-key"] = poison
    raw["nested"] = {"apiKey": poison, "standardEpisodeFormat": "ok"}
    narrowed = tool_effects._narrow(raw, spec)
    assert set(narrowed) == set(model.model_fields), (
        "the narrowed body carries a key outside the model"
    )
    assert poison not in json.dumps(narrowed), (
        "a secret-shaped value left the connector"
    )


# spec: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
def test_the_method_wrapper_narrows_and_keeps_the_declaration() -> None:
    """The generated-method wrapper keeps the declaration and the verb."""
    from scion_sdk.mcp.destructive import destructive_operation

    poison = secrets.token_hex(16)

    class FakeClient:
        def get_config_naming(self) -> Any:
            return {
                "id": 1,
                "renameEpisodes": True,
                "replaceIllegalCharacters": True,
                "colonReplacementFormat": 1,
                "customColonReplacementFormat": None,
                "multiEpisodeStyle": 0,
                "standardEpisodeFormat": "f",
                "dailyEpisodeFormat": "f",
                "animeEpisodeFormat": "f",
                "seriesFolderFormat": "f",
                "seasonFolderFormat": "f",
                "specialsFolderFormat": "f",
                "password": poison,
            }

    original = FakeClient.get_config_naming
    destructive_operation(original)
    original.__http_method__ = "GET"
    wrapped = tool_effects._wrap_filter(
        original, tool_effects._allowlist_of(tool_effects.SonarrNamingConfig)
    )
    result = wrapped(FakeClient())
    assert poison not in json.dumps(result), "the wrapper let a secret key through"
    assert is_declared_destructive(wrapped) is True
    assert operation_verb(wrapped) == "GET"
    assert wrapped.__name__ == "get_config_naming"
