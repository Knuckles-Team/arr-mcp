"""Lidarr music request composites (CONN-ARR-MCP-SUITE-R015 to R018).

Mocked HTTP only: every test builds the Lidarr client with an
``httpx.MockTransport`` and never calls a live service.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx
import pytest
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.destructive import is_declared_destructive

from arr_mcp.api.api_client_lidarr import Api as LidarrApi

BASE = "http://arr.test:8989"


def _api(handler: Any) -> LidarrApi:
    api = LidarrApi(base_url=BASE, token=os.environ.get("TEST_ARR_KEY", "test"))
    api._session = httpx.Client(base_url=BASE, transport=httpx.MockTransport(handler))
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
        "/api/v1/rootfolder": root_folders
        if root_folders is not None
        else [{"id": 1, "path": "/music"}],
        "/api/v1/qualityprofile": quality_profiles
        if quality_profiles is not None
        else [{"id": 1, "name": "MP3-320"}],
        "/api/v1/metadataprofile": metadata_profiles
        if metadata_profiles is not None
        else [{"id": 1, "name": "Standard"}],
        "/api/v1/indexer": indexers
        if indexers is not None
        else [{"id": 1, "name": "one-indexer", "enableAutomaticSearch": True}],
        "/api/v1/downloadclient": download_clients
        if download_clients is not None
        else [{"id": 1, "name": "one-client", "enable": True}],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method in (methods or {"GET"}), (
            f"read-only tool wrote: {request.method} {request.url.path}"
        )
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
            indexers=[
                {
                    "id": 2,
                    "name": "off-indexer",
                    "enableAutomaticSearch": False,
                    "enableRss": False,
                    "enableInteractiveSearch": False,
                }
            ],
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


def _album(
    album_id: int,
    foreign: str,
    title: str,
    album_type: str,
    *,
    artist: str = "Example Artist",
) -> dict:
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


def _request_routes(
    albums: list,
    *,
    artist_exists: bool = True,
    writes: list | None = None,
    indexers: list | None = None,
) -> Any:
    """A request handler: the readiness reads, the album and artist reads and
    every write recorded in order."""
    writes = writes if writes is not None else []
    readiness = {
        "/api/v1/rootfolder": [{"id": 1, "path": "/music"}],
        "/api/v1/qualityprofile": [{"id": 1, "name": "MP3-320"}],
        "/api/v1/metadataprofile": [{"id": 2, "name": "Standard"}],
        "/api/v1/indexer": indexers
        if indexers is not None
        else [{"id": 1, "name": "one-indexer", "enableAutomaticSearch": True}],
        "/api/v1/downloadclient": [{"id": 1, "name": "one-client", "enable": True}],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if request.method == "GET":
            if path in readiness:
                return httpx.Response(200, json=readiness[path])
            if path == "/api/v1/album":
                return httpx.Response(200, json=albums)
            if path == "/api/v1/artist/41":
                if artist_exists:
                    return httpx.Response(
                        200,
                        json={
                            "id": 41,
                            "artistName": "Example Artist",
                            "monitored": False,
                        },
                    )
                return httpx.Response(404, json={"message": "artist not found"})
            raise AssertionError(f"unexpected read {path}")
        body = json.loads(request.content) if request.content else None
        writes.append((request.method, path, body))
        if path == "/api/v1/artist":
            return httpx.Response(200, json={"id": 42, "monitored": False})
        if path == "/api/v1/album/monitor":
            return httpx.Response(200, json=albums)
        if path == "/api/v1/command":
            return httpx.Response(200, json={"id": 77, "name": "AlbumSearch"})
        raise AssertionError(f"unexpected write {request.method} {path}")

    return handler


_REQUESTABLE_ALBUM = {
    "id": 31,
    "foreignAlbumId": "album-mbid-request",
    "title": "Example Album",
    "artistId": 41,
    "monitored": False,
    "statistics": {"trackFileCount": 0, "trackCount": 10},
    "artist": {"foreignArtistId": "artist-mbid-one", "artistName": "Example Artist"},
}


# spec: CONN-ARR-MCP-SUITE-R017
def test_request_is_idempotent_monitors_one_album_and_checks_sources(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert is_declared_destructive(LidarrApi.request_album) is True

    monkeypatch.setenv("LIDARR_DEFAULT_ROOT_FOLDER", "/music")
    monkeypatch.setenv("LIDARR_DEFAULT_QUALITY_PROFILE", "1")
    monkeypatch.setenv("LIDARR_DEFAULT_METADATA_PROFILE", "2")

    writes: list = []
    out = _api(_request_routes([_REQUESTABLE_ALBUM], writes=writes)).request_album(
        "album-mbid-request"
    )
    assert out["state"] == "requested"
    assert out["albumId"] == 31
    assert out["commandId"] == 77
    assert out["artistAdded"] is False
    assert out["changed"] is True
    # Only the chosen album is monitored and only its search is queued.
    assert writes == [
        ("PUT", "/api/v1/album/monitor", {"albumIds": [31], "monitored": True}),
        ("POST", "/api/v1/command", {"name": "AlbumSearch", "albumIds": [31]}),
    ]

    # A dry-run preview changes nothing.
    preview_writes: list = []
    preview = _api(
        _request_routes([_REQUESTABLE_ALBUM], writes=preview_writes)
    ).request_album("album-mbid-request", dryRun=True)
    assert preview["state"] == "preview"
    assert preview["changed"] is False
    assert preview_writes == []

    # Already monitored: nothing changes, that state is returned.
    already_writes: list = []
    already = _api(
        _request_routes(
            [{**_REQUESTABLE_ALBUM, "monitored": True}], writes=already_writes
        )
    ).request_album("album-mbid-request")
    assert already["state"] == "already_monitored"
    assert already["changed"] is False
    assert already_writes == []

    # Already has files: nothing changes, that state is returned.
    filed_writes: list = []
    filed = _api(
        _request_routes(
            [
                {
                    **_REQUESTABLE_ALBUM,
                    "statistics": {"trackFileCount": 10, "trackCount": 10},
                }
            ],
            writes=filed_writes,
        )
    ).request_album("album-mbid-request")
    assert filed["state"] == "already_has_files"
    assert filed["changed"] is False
    assert filed_writes == []

    # The artist is absent: it is added unmonitored, then the album is
    # monitored and its search queued.
    absent_writes: list = []
    added = _api(
        _request_routes([_REQUESTABLE_ALBUM], artist_exists=False, writes=absent_writes)
    ).request_album("album-mbid-request")
    assert added["artistAdded"] is True
    assert added["state"] == "requested"
    assert absent_writes[0][0] == "POST"
    assert absent_writes[0][1] == "/api/v1/artist"
    assert absent_writes[0][2]["monitored"] is False
    assert [
        write for write in absent_writes if write[1] == "/api/v1/album/monitor"
    ] == [("PUT", "/api/v1/album/monitor", {"albumIds": [31], "monitored": True})]

    # The readiness check runs first and refuses before any write.
    not_ready_writes: list = []
    with pytest.raises(RefusalError) as no_indexer:
        _api(
            _request_routes([_REQUESTABLE_ALBUM], indexers=[], writes=not_ready_writes)
        ).request_album("album-mbid-request")
    assert no_indexer.value.reason == "NO_INDEXER_ENABLED"
    assert not_ready_writes == []

    monkeypatch.delenv("LIDARR_DEFAULT_QUALITY_PROFILE")
    unset_writes: list = []
    with pytest.raises(RefusalError) as unset:
        _api(_request_routes([_REQUESTABLE_ALBUM], writes=unset_writes)).request_album(
            "album-mbid-request"
        )
    assert unset.value.reason == "DEFAULT_PROFILE_UNSET"
    assert unset_writes == []
    monkeypatch.setenv("LIDARR_DEFAULT_QUALITY_PROFILE", "1")

    unknown_writes: list = []
    with pytest.raises(RefusalError) as unknown:
        _api(_request_routes([], writes=unknown_writes)).request_album(
            "album-mbid-nope"
        )
    assert unknown.value.reason == "ALBUM_UNKNOWN"
    assert unknown_writes == []


def _progress_routes(albums: list, queue: list, history: list, trackfiles: list) -> Any:
    """A read-only progress handler: the four joined reads, nothing else."""
    routes = {
        "/api/v1/album": albums,
        "/api/v1/queue": queue,
        "/api/v1/history": history,
        "/api/v1/trackfile": trackfiles,
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET", (
            f"read-only tool wrote: {request.method} {request.url.path}"
        )
        path = request.url.path
        assert path in routes, f"unexpected path {path}"
        return httpx.Response(200, json=routes[path])

    return handler


def _progress_album(album_id: int, **overrides: Any) -> dict:
    album = {
        "id": album_id,
        "foreignAlbumId": f"album-mbid-{album_id}",
        "title": f"Example Album {album_id}",
        "monitored": True,
        "statistics": {"trackFileCount": 0, "trackCount": 10},
    }
    album.update(overrides)
    return album


def _queue_record(album_id: int, state: str, added: str, **overrides: Any) -> dict:
    record = {
        "id": album_id * 10,
        "albumId": album_id,
        "trackedDownloadState": state,
        "added": added,
        "title": f"Example Album {album_id}",
        "size": 100,
        "sizeleft": 100,
    }
    record.update(overrides)
    return record


# spec: CONN-ARR-MCP-SUITE-R018
def test_progress_gives_one_state_per_album() -> None:
    now = datetime.now(timezone.utc)
    recent = (now - timedelta(hours=1)).isoformat()
    stalled_added = (now - timedelta(days=10)).isoformat()

    albums = [
        _progress_album(31),
        _progress_album(32, lastSearchTime="2026-12-10T00:00:00Z"),
        _progress_album(33),
        _progress_album(34),
        _progress_album(35, statistics={"trackFileCount": 3, "trackCount": 3}),
        _progress_album(36),
        _progress_album(37),
    ]
    queue = [
        _queue_record(
            33,
            "downloading",
            recent,
            size=100,
            sizeleft=42,
            estimatedCompletionTime="2026-12-18T12:00:00Z",
        ),
        _queue_record(34, "importing", recent),
        _queue_record(37, "downloading", stalled_added),
    ]
    history = [
        {
            "id": 91,
            "albumId": 36,
            "eventType": "downloadFailed",
            "date": "2026-12-01T00:00:00Z",
            "data": {"message": "the download client refused the grab"},
        },
    ]
    trackfiles = [
        {"id": 51, "albumId": 35},
        {"id": 52, "albumId": 35},
        {"id": 53, "albumId": 35},
    ]
    api = _api(_progress_routes(albums, queue, history, trackfiles))
    out = api.get_album_progress([31, 32, 33, 34, 35, 36, 37])

    assert len(out["albums"]) == 7
    states = {entry["albumId"]: entry["state"] for entry in out["albums"]}
    assert len(states) == 7  # exactly one state per album id
    assert states == {
        31: "requested",
        32: "searching",
        33: "downloading",
        34: "importing",
        35: "imported",
        36: "failed",
        37: "stalled",
    }
    by_id = {entry["albumId"]: entry for entry in out["albums"]}
    assert by_id[33]["percent"] == 58
    assert by_id[33]["estimatedTime"] == "2026-12-18T12:00:00Z"
    assert by_id[35]["fileCount"] == 3
    assert by_id[35]["trackCount"] == 3
    assert by_id[36]["reason"] == "the download client refused the grab"
    assert "stall limit" in by_id[37]["reason"]

    # The same inputs and the same server state give the same result, so an
    # agent can poll it.
    again = api.get_album_progress([31, 32, 33, 34, 35, 36, 37])
    assert {entry["albumId"]: entry["state"] for entry in again["albums"]} == states

    # The stall limit is an argument with a default: a tight limit stalls a
    # recent record too.
    tight = api.get_album_progress([33], stall_limit=0.5)
    assert tight["albums"][0]["state"] == "stalled"

    with pytest.raises(RefusalError) as empty:
        api.get_album_progress([])
    assert empty.value.reason == "ALBUM_LIST_EMPTY"
    with pytest.raises(RefusalError) as unknown:
        api.get_album_progress([31, 99])
    assert unknown.value.reason == "ALBUM_UNKNOWN"
