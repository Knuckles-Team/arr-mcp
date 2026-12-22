"""Seerr override rules are written with their fields (CONN-ARR-MCP-SUITE-R019).

The stand-in server assigns every field from the body, as the real one does.
"""

from __future__ import annotations

import json
import secrets
from typing import Any

import httpx
import pytest
from scion_sdk.exceptions import RefusalError

from arr_mcp.api.api_client_seerr import Api

pytestmark = pytest.mark.spec("CONN-ARR-MCP-SUITE-R019")

BASE = "http://arr.test:5055"
FIELDS = (
    "users",
    "genre",
    "language",
    "keywords",
    "profileId",
    "rootFolder",
    "tags",
    "radarrServiceId",
    "sonarrServiceId",
)
RULE = {
    "id": 7,
    "users": "1,2",
    "genre": "16",
    "language": "ja",
    "keywords": "210024",
    "profileId": 4,
    "rootFolder": "/anime",
    "tags": "3",
    "radarrServiceId": None,
    "sonarrServiceId": 1,
    "createdAt": "2026-01-01T00:00:00Z",
}


class Server:
    def __init__(self) -> None:
        self.rules: dict[int, dict[str, Any]] = {7: dict(RULE), 8: {**RULE, "id": 8}}
        self.writes: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, json=list(self.rules.values()))
        self.writes.append(f"{request.method} {request.url.path}")
        body = json.loads(request.content or b"{}")
        rule_id = (
            9 if request.method == "POST" else int(request.url.path.split("/")[-1])
        )
        rule = {**self.rules.get(rule_id, {"id": rule_id}), **dict.fromkeys(FIELDS)}
        rule.update({field: body.get(field) for field in FIELDS})
        self.rules[rule_id] = rule
        return httpx.Response(200, json=rule)


@pytest.fixture
def server() -> Server:
    return Server()


@pytest.fixture
def api(server: Server) -> Api:
    api = Api(base_url=BASE, api_key=secrets.token_hex(8))
    api._session = httpx.Client(base_url=BASE, transport=httpx.MockTransport(server))
    return api


# spec: CONN-ARR-MCP-SUITE-R019
def test_an_update_keeps_the_fields_it_does_not_name(api: Api, server: Server) -> None:
    api.put_override_rule_rule_id(rule_id=7, profile_id=6, clear=["tags"])
    assert server.rules[7] == {**RULE, "profileId": 6, "tags": None}
    assert server.rules[8] == {**RULE, "id": 8}
    assert server.writes == ["PUT /api/v1/overrideRule/7"]


# spec: CONN-ARR-MCP-SUITE-R019
def test_a_new_rule_carries_its_fields(api: Api, server: Server) -> None:
    api.post_override_rule(genre="16", root_folder="/anime", sonarr_service_id=1)
    stored = {k: v for k, v in server.rules[9].items() if v is not None}
    assert stored == {
        "id": 9,
        "genre": "16",
        "rootFolder": "/anime",
        "sonarrServiceId": 1,
    }


# spec: CONN-ARR-MCP-SUITE-R019
def test_a_call_without_fields_or_for_an_unknown_rule_writes_nothing(
    api: Api, server: Server
) -> None:
    for reason, call in (
        ("OVERRIDE_RULE_EMPTY", lambda: api.post_override_rule()),
        ("OVERRIDE_RULE_EMPTY", lambda: api.put_override_rule_rule_id(rule_id=7)),
        (
            "OVERRIDE_RULE_UNKNOWN",
            lambda: api.put_override_rule_rule_id(rule_id=99, tags="1"),
        ),
    ):
        with pytest.raises(RefusalError) as refused:
            call()
        assert refused.value.reason == reason
    assert server.writes == []
