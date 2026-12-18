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


def _resolve_routes(albums: list, *, tracks_of: dict[int, list] | None = None) -> Any:
    """A read-only resolve handler: one artist, the given albums, their tracks."""
    tracks_of = tracks_of or {}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET", f"read-only tool wrote: {request.url.path}"
        path = request.url.path
        if path == "/api/v1/artist/lookup":
            return httpx.Response(
                200,
                json=[
                    {
                        "foreignArtistId": "artist-mbid-one",
                        "artistName": "Example Artist",
                    }
                ],
            )
        if path == "/api/v1/album/lookup":
            return httpx.Response(200, json=albums)
        if path == "/api/v1/track":
            album_id = int(request.url.params["albumId"])
            return httpx.Response(200, json=tracks_of.get(album_id, []))
        raise AssertionError(f"unexpected path {path}")

    return handler


def _album(album_id: int, foreign: str, title: str, album_type: str, *, artist: str = "Example Artist") -> dict:
    return {
        "id": album_id,
        "foreignAlbumId": foreign,
        "title": title,
        "albumType": album_type,
        "secondaryTypes": [],
        "releaseDate": "2020-03-01",
        "artist": {"artistName": artist},
    }


_SONG_TRACK = {"id": 900, "title": "Example Song", "trackNumber": "1"}


# spec: CONN-ARR-MCP-SUITE-R016
def test_resolve_prefers_studio_albums_and_reports_ties() -> None:
    albums = [
        _album(11, "album-mbid-studio", "Example Album", "Album"),
        _album(12, "album-mbid-comp", "Example Hits", "Compilation"),
        _album(13, "album-mbid-live", "Example Album Live", "Live"),
        _album(14, "album-mbid-single", "Example Song - Single", "Single"),
        _album(15, "album-mbid-other", "Example Album", "Album", artist="Other Artist"),
        _album(16, "album-mbid-notracks", "Example Album Expanded", "Album"),
    ]
    tracks_of = {album_id: [_SONG_TRACK] for album_id in (11, 12, 13, 14, 15)}
    api = _api(_resolve_routes(albums, tracks_of=tracks_of))

    out = api.resolve_song("Example Song", "Example Artist")
    assert out["result"] == "resolved"
    top = out["candidate"]
    assert top["foreignAlbumId"] == "album-mbid-studio"
    assert top["albumType"] == "Album"
    assert top["year"] == "2020"
    assert top["track"]["title"] == "Example Song"
    assert top["reasons"]
    assert out["candidates"][0]["foreignAlbumId"] == "album-mbid-studio"
    assert {item["foreignAlbumId"] for item in out["excluded"]} == {
        "album-mbid-other",
        "album-mbid-notracks",
    }
    assert any("not a release of" in item["reason"] for item in out["excluded"])
    assert any("no track list" in item["reason"] for item in out["excluded"])

    live = api.resolve_song("Example Song", "Example Artist", version="live")
    assert live["result"] == "resolved"
    assert live["candidate"]["foreignAlbumId"] == "album-mbid-live"

    tied = _api(
        _resolve_routes(
            [
                _album(21, "album-mbid-tie-one", "Example Album", "Album"),
                _album(22, "album-mbid-tie-two", "Example Album", "Album"),
            ],
            tracks_of={21: [_SONG_TRACK], 22: [_SONG_TRACK]},
        )
    )
    ambiguous = tied.resolve_song("Example Song", "Example Artist")
    assert ambiguous["result"] == "ambiguous"
    assert "candidate" not in ambiguous
    assert len(ambiguous["candidates"]) == 2

    empty = _api(_resolve_routes([]))
    assert empty.resolve_song("Example Song", "Example Artist")["result"] == "not_found"

    with pytest.raises(RefusalError) as title_missing:
        _api(_resolve_routes(albums)).resolve_song("", "Example Artist")
    assert title_missing.value.reason == "SONG_TITLE_REQUIRED"
    with pytest.raises(RefusalError) as artist_missing:
        _api(_resolve_routes(albums)).resolve_song("Example Song", "  ")
    assert artist_missing.value.reason == "ARTIST_REQUIRED"