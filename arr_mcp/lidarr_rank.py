"""Pure ranking of Lidarr song-resolution candidates (CONN-ARR-MCP-SUITE-R016).

No I/O lives here: the Lidarr client looks the artist, the artist's albums
and their tracks up, then calls :func:`rank_song_candidates` with the joined
data. The same candidates, version and margin always give the same ranking.
"""

from __future__ import annotations

from typing import Any

#: Base rank by album type (the MusicBrainz primary type, casefolded). A
#: studio album outranks a compilation, a live album or a single.
TYPE_SCORES = {
    "album": 10,
    "ep": 6,
    "compilation": 5,
    "live": 5,
    "single": 4,
}
DEFAULT_SCORE = 3
#: A candidate whose own type or title names the wanted version outranks the rest.
VERSION_BONUS = 8
#: The studio original is preferred when the version asks for "original".
ORIGINAL_BONUS = 6
#: Type labels for the ranking reasons.
TYPE_LABELS = {
    "album": "studio album",
    "ep": "EP",
    "compilation": "compilation",
    "live": "live album",
    "single": "single",
}
#: Markers that make a release not the studio original.
ORIGINAL_MARKERS = ("live", "remaster", "remastered", "acoustic", "dj-mix", "mixtape")


def normalize_text(value: Any) -> str:
    """One comparable form: casefolded, whitespace collapsed."""
    return " ".join(str(value or "").casefold().split())


def pick_artist(artists: list, wanted: str) -> dict | None:
    """The artist a lookup answers for: an exact name match, else the first."""
    items = [item for item in artists or [] if isinstance(item, dict)]
    if not items:
        return None
    wanted_norm = normalize_text(wanted)
    for item in items:
        if normalize_text(item.get("artistName")) == wanted_norm:
            return item
    return items[0]


def _year(release_date: Any) -> str | None:
    text = str(release_date or "").strip()
    return text[:4] if len(text) >= 4 and text[:4].isdigit() else None


def _secondary_names(album: dict) -> list[str]:
    names = []
    for item in album.get("secondaryTypes") or []:
        if isinstance(item, dict):
            names.append(str(item.get("name") or ""))
        elif item:
            names.append(str(item))
    return [name for name in names if name]


def _candidate_artist(album: dict) -> str | None:
    artist = album.get("artist")
    if isinstance(artist, dict):
        name = artist.get("artistName")
        if name:
            return str(name)
    return None


def _base_rank(album: dict) -> tuple[int, list[str]]:
    album_type = normalize_text(album.get("albumType"))
    score = TYPE_SCORES.get(album_type, DEFAULT_SCORE)
    label = TYPE_LABELS.get(album_type)
    if label is None:
        label = f"album type '{album.get('albumType') or 'unknown'}'"
    return score, [label]


def _version_rank(album: dict, version: str | None) -> tuple[int, list[str]]:
    if not version or not str(version).strip():
        return 0, []
    wanted = normalize_text(version)
    album_type = normalize_text(album.get("albumType"))
    secondary = [normalize_text(name) for name in _secondary_names(album)]
    title = normalize_text(album.get("title"))
    if wanted == "original":
        everything = " ".join([album_type, title, *secondary])
        if album_type == "album" and not any(
            marker in everything for marker in ORIGINAL_MARKERS
        ):
            return ORIGINAL_BONUS, [
                "the studio original, not live, remaster or acoustic"
            ]
        return 0, []
    for needle in wanted.split():
        if needle and needle in album_type:
            return VERSION_BONUS, [
                f"version '{version}' matches the album type '{album.get('albumType')}'"
            ]
        if any(needle in name for name in secondary):
            return VERSION_BONUS, [f"version '{version}' matches a secondary type"]
        if needle and needle in title:
            return VERSION_BONUS, [f"version '{version}' matches the album title"]
    return 0, []


def _matched_track(album: dict, title: str) -> dict | None:
    wanted = normalize_text(title)
    if not wanted:
        return None
    tracks = [track for track in album.get("tracks") or [] if isinstance(track, dict)]
    for track in tracks:
        if normalize_text(track.get("title")) == wanted:
            return track
    for track in tracks:
        track_title = normalize_text(track.get("title"))
        if track_title and wanted in track_title:
            return track
    return None


def rank_song_candidates(
    candidates: list[dict],
    *,
    title: str,
    artist: str,
    version: str | None = None,
    margin: float = 2.0,
) -> dict[str, Any]:
    """Rank the confirmed song candidates and verdict the resolution.

    A release of a different artist never qualifies. A candidate whose tracks
    do not carry the song is left out with a reason. A studio album outranks a
    compilation, a live album or a single unless the version asks for it. Two
    candidates within ``margin`` make the result ``ambiguous`` and no
    candidate is picked; none make it ``not_found``.
    """
    ranked: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    for album in candidates:
        if not isinstance(album, dict):
            continue
        entry = {
            "foreignAlbumId": album.get("foreignAlbumId"),
            "albumId": album.get("albumId"),
            "title": album.get("title"),
            "year": _year(album.get("releaseDate")),
            "albumType": album.get("albumType"),
            "secondaryTypes": _secondary_names(album),
        }
        candidate_artist = _candidate_artist(album)
        if candidate_artist is not None and normalize_text(
            candidate_artist
        ) != normalize_text(artist):
            excluded.append(
                {
                    **entry,
                    "reason": f"a release of '{candidate_artist}' is not a release of '{artist}'",
                }
            )
            continue
        track = _matched_track(album, title)
        if track is None:
            reason = (
                "no track list to confirm the song"
                if not album.get("tracks")
                else f"no track of the album carries '{title}'"
            )
            excluded.append({**entry, "reason": reason})
            continue
        score, reasons = _base_rank(album)
        version_score, version_reasons = _version_rank(album, version)
        score += version_score
        reasons += version_reasons
        reasons.append(f"track '{track.get('title')}' carries the song title")
        ranked.append(
            {
                **entry,
                "track": {
                    "id": track.get("id"),
                    "title": track.get("title"),
                    "trackNumber": track.get("trackNumber"),
                },
                "score": score,
                "reasons": reasons,
            }
        )

    ranked.sort(key=lambda item: (-item["score"], str(item["foreignAlbumId"] or "")))
    result: dict[str, Any] = {
        "result": "not_found",
        "title": title,
        "artist": artist,
        "version": version,
        "candidates": ranked,
        "excluded": excluded,
    }
    if not ranked:
        return result
    top = ranked[0]
    rivals = [rival for rival in ranked[1:] if top["score"] - rival["score"] <= margin]
    if rivals:
        result["result"] = "ambiguous"
        return result
    result["result"] = "resolved"
    result["candidate"] = top
    return result
