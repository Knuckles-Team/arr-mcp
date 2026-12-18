"""Lidarr music request composites (CONN-ARR-MCP-SUITE-R015 to R018).

Mocked HTTP only: every test builds the Lidarr client with an
``httpx.MockTransport`` and never calls a live service.
"""

from __future__ import annotations

import os
from typing import Any

import httpx
import pytest
from scion_sdk.exceptions import RefusalError

from arr_mcp.api.api_client_lidarr import Api as LidarrApi

BASE = "http://arr.test:8989"


def _api(handler: Any) -> LidarrApi:
    api = LidarrApi(base_url=BASE, token=os.environ.get("TEST_ARR_KEY", "test"))
    api._session = httpx.Client(
        base_url=BASE, transport=httpx.MockTransport(handler)
    )
    return api


def _readiness_routes(
    *,
    root_folders: list | None = None,
    quality_profiles: list | None = None,
    metadata_profiles: list | None = None,
    indexers: list | None = None,
    download_clients: list | None = None,
    methods: set[str] | None = None,
) -> Any:
    """A read-only readiness handler; any other method or path fails the test."""
    routes = {
        "/api/v1/rootfolder": root_folders if root_folders is not None else [{"id": 1, "path": "/music"}],
        "/api/v1/qualityprofile": quality_profiles if quality_profiles is not None else [{"id": 1, "name": "MP3-320"}],
        "/api/v1/metadataprofile": metadata_profiles if metadata_profiles is not None else [{"id": 1, "name": "Standard"}],
        "/api/v1/indexer": indexers if indexers is not None else [{"id": 1, "name": "one-indexer", "enableAutomaticSearch": True}],
        "/api/v1/downloadclient": download_clients if download_clients is not None else [{"id": 1, "name": "one-client", "enable": True}],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method in (methods or {"GET"}), f"read-only tool wrote: {request.method} {request.url.path}"
        path = request.url.path
        assert path in routes, f"unexpected path {path}"
        return httpx.Response(200, json=routes[path])

    return handler


# spec: CONN-ARR-MCP-SUITE-R015
def test_readiness_reports_each_missing_source(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LIDARR_DEFAULT_ROOT_FOLDER", "/music")
    monkeypatch.setenv("LIDARR_DEFAULT_QUALITY_PROFILE", "1")
    monkeypatch.setenv("LIDARR_DEFAULT_METADATA_PROFILE", "1")

    ready = _api(_readiness_routes()).get_acquisition_readiness()
    assert ready["verdict"] == "ready"
    assert ready["reasons"] == []
    assert ready["rootFolders"] == ["/music"]
    assert ready["qualityProfiles"] == [{"id": 1, "name": "MP3-320"}]
    assert ready["metadataProfiles"] == [{"id": 1, "name": "Standard"}]
    assert ready["indexers"] == [{"id": 1, "name": "one-indexer"}]
    assert ready["downloadClients"] == [{"id": 1, "name": "one-client"}]
    assert ready["defaults"] == {
        "rootFolder": "/music",
        "qualityProfile": "1",
        "metadataProfile": "1",
    }

    missing = _api(
        _readiness_routes(
            root_folders=[],
            quality_profiles=[],
            metadata_profiles=[],
            indexers=[{"id": 2, "name": "off-indexer", "enableAutomaticSearch": False, "enableRss": False, "enableInteractiveSearch": False}],
            download_clients=[{"id": 2, "name": "off-client", "enable": False}],
        )
    ).get_acquisition_readiness()
    assert missing["verdict"] == "not_ready"
    assert {reason["code"] for reason in missing["reasons"]} == {
        "no-root-folders",
        "no-quality-profiles",
        "no-metadata-profiles",
        "no-indexers",
        "no-download-clients",
    }
    assert {reason["part"] for reason in missing["reasons"]} == {
        "root folders",
        "quality profiles",
        "metadata profiles",
        "indexers",
        "download clients",
    }

    def unreachable(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    with pytest.raises(RefusalError) as excinfo:
        _api(unreachable).get_acquisition_readiness()
    assert excinfo.value.reason == "LIDARR_UNREACHABLE"