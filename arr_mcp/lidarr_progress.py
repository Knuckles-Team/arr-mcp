"""Pure album-progress states for the Lidarr music request (CONN-ARR-MCP-SUITE-R018).

No I/O lives here: the Lidarr client reads the album, the queue, the
history and the track files, then calls :func:`album_state` with the joined
records. The same inputs and the same server state give the same result, so
an agent can poll until every album is imported or failed.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

#: The history event types that mark the album failed.
FAILURE_EVENT_TYPES = frozenset({"downloadFailed", "albumImportIncomplete"})
#: The queue tracked-download states that mark the album failed.
FAILURE_QUEUE_STATES = frozenset(
    {"downloadFailed", "downloadFailedPending", "importFailed"}
)
#: The queue state that means the import waits on something, not on time.
BLOCKED_QUEUE_STATE = "importBlocked"
#: The default stall limit in hours: a queue record older than this with no
#: progress is stalled.
DEFAULT_STALL_LIMIT_HOURS = 48.0


def utc_now() -> datetime:
    """The one clock the state function reads; tests replace it."""
    return datetime.now(UTC)


def _parse_time(value: Any) -> datetime | None:
    """One timestamp as an aware datetime, or None when it is not one."""
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=UTC)
    text = str(value or "").strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def _failure_reason(record: dict) -> str:
    """The manager's own reason for a failure, or the event label."""
    data = record.get("data")
    if isinstance(data, dict):
        for key in ("message", "errorMessage", "reason"):
            value = data.get(key)
            if value:
                return str(value)
    message = record.get("errorMessage")
    if message:
        return str(message)
    return str(
        record.get("eventType")
        or record.get("trackedDownloadState")
        or "unknown failure"
    )


def _percent(record: dict) -> int | None:
    """How much of the download is done, from size and sizeleft."""
    size = record.get("size")
    sizeleft = record.get("sizeleft")
    if not isinstance(size, (int, float)) or size <= 0:
        return None
    remaining = sizeleft if isinstance(sizeleft, (int, float)) else size
    done = max(size - remaining, 0)
    return min(int(round(done / size * 100)), 100)


def _estimated_time(record: dict) -> Any:
    """The manager's own estimate: its completion time, else its seconds left."""
    completion = record.get("estimatedCompletionTime")
    if completion:
        return completion
    timeleft = record.get("timeleft")
    if isinstance(timeleft, (int, float)):
        return timeleft
    return None


def album_state(
    album: dict,
    queue_records: list,
    history_records: list,
    track_file_count: int,
    *,
    now: datetime | None = None,
    stall_limit: float = DEFAULT_STALL_LIMIT_HOURS,
) -> dict[str, Any]:
    """Exactly one of the seven states for one album.

    ``failed`` when the latest history event is a failure (with its reason),
    ``imported`` when the files cover the tracks (with the file count
    against the track count), ``importing`` or ``downloading`` (with percent
    and estimated time) while the queue works on it, ``stalled`` when the
    queue record is past the stall limit without progress, ``searching``
    when a search ran and nothing arrived yet, and ``requested`` when the
    album is monitored and nothing has happened.
    """
    album_id = album.get("id")
    entry: dict[str, Any] = {"albumId": album_id}

    history = [record for record in history_records or [] if isinstance(record, dict)]
    history.sort(key=lambda record: str(record.get("date") or ""))
    if history:
        latest = history[-1]
        if latest.get("eventType") in FAILURE_EVENT_TYPES:
            return {
                **entry,
                "state": "failed",
                "reason": _failure_reason(latest),
                "failedEvent": latest.get("eventType"),
            }

    queue = [record for record in queue_records or [] if isinstance(record, dict)]
    queue.sort(
        key=lambda record: (str(record.get("added") or ""), record.get("id") or 0)
    )
    active = queue[-1] if queue else None

    statistics = album.get("statistics")
    statistics = statistics if isinstance(statistics, dict) else {}
    track_count = statistics.get("trackCount") or 0
    file_count = track_file_count or statistics.get("trackFileCount") or 0
    if active is not None and active.get("trackedDownloadState") == "imported":
        return {
            **entry,
            "state": "imported",
            "fileCount": file_count,
            "trackCount": track_count,
        }
    if (
        isinstance(track_count, (int, float))
        and track_count > 0
        and file_count >= track_count
    ):
        return {
            **entry,
            "state": "imported",
            "fileCount": file_count,
            "trackCount": track_count,
        }

    if active is not None:
        state = active.get("trackedDownloadState")
        if state in FAILURE_QUEUE_STATES:
            return {**entry, "state": "failed", "reason": _failure_reason(active)}
        added = _parse_time(active.get("added"))
        if now is None:
            now = utc_now()
        age_hours = (now - added).total_seconds() / 3600 if added else None
        if state == BLOCKED_QUEUE_STATE:
            return {
                **entry,
                "state": "stalled",
                "reason": "the import is blocked by the manager",
            }
        if age_hours is not None and age_hours > stall_limit:
            return {
                **entry,
                "state": "stalled",
                "reason": (
                    f"queued for {round(age_hours, 1)} hours with no progress "
                    f"past the stall limit of {stall_limit} hours"
                ),
            }
        if state in ("importing", "importPending"):
            return {**entry, "state": "importing", "title": active.get("title")}
        if state == "downloading":
            return {
                **entry,
                "state": "downloading",
                "percent": _percent(active),
                "estimatedTime": _estimated_time(active),
                "title": active.get("title"),
            }

    last_search = album.get("lastSearchTime")
    if last_search:
        return {**entry, "state": "searching", "lastSearchTime": last_search}
    return {**entry, "state": "requested", "monitored": album.get("monitored") is True}
