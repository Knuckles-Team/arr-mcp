"""The one declared mechanism of served effects and closed configuration models.

Row: CONN-ARR-MCP-CONNECTOR-CONTENT-R006. Three passes, one module:

1. An import-time pass declares every write-verb Api method destructive:
   every public method of every generated client whose declared HTTP verb
   (``scion_sdk.mcp.method_tools.operation_verb``) is POST, PUT, PATCH or
   DELETE carries :func:`scion_sdk.mcp.destructive.destructive_operation`.
   The loop keys on the declared verb, never on the tool name.
2. Explicit declaration tables name the tools the verb loop cannot reach:
   the GET reads whose served name the fleet gate classifies as a write,
   the reads whose upstream response can carry credentials or free-form
   plugin payloads, the hand-written composite writes and the knowledge-
   graph ingest tool. Every entry resolves to one client method and is
   declared there; the enumeration test pins every name.
3. A post-registration pass serves every tool the effect its declarations
   declare: destructive iff declared, read-only otherwise; the served name
   never overrides the declaration. The configuration reads that stay
   reads serve the closed output schema of their named allowlist model, and
   each generated method narrows the upstream body to that allowlist before
   the reply leaves the connector.

The pass runs inside the serve path (a ``Connector`` extra registration),
so every served surface of the connector publishes the same effects.
"""

from __future__ import annotations

import functools
import importlib
import inspect
import pkgutil
from collections.abc import Callable, Iterator
from typing import Any, get_args

from mcp.types import ToolAnnotations
from pydantic import BaseModel

from arr_mcp.api.api_client_bazarr import Api as BazarrApi
from arr_mcp.api.api_client_chaptarr import Api as ChaptarrApi
from arr_mcp.api.api_client_lidarr import Api as LidarrApi
from arr_mcp.api.api_client_prowlarr import Api as ProwlarrApi
from arr_mcp.api.api_client_radarr import Api as RadarrApi
from arr_mcp.api.api_client_seerr import Api as SeerrApi
from arr_mcp.api.api_client_sonarr import Api as SonarrApi

#: The HTTP verbs whose operations are writes and are declared destructive.
_WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

#: The generated clients, keyed by the served-name prefix of their tools.
_CLIENTS: dict[str, type] = {
    "bazarr": BazarrApi,
    "chaptarr": ChaptarrApi,
    "lidarr": LidarrApi,
    "prowlarr": ProwlarrApi,
    "radarr": RadarrApi,
    "seerr": SeerrApi,
    "sonarr": SonarrApi,
}


def _api_client_modules() -> Iterator[Any]:
    """Every generated client module of ``arr_mcp.api``."""
    import arr_mcp.api as api_package

    for info in pkgutil.iter_modules(api_package.__path__):
        yield importlib.import_module(f"arr_mcp.api.{info.name}")


def _client_classes(module: Any) -> Iterator[tuple[str, type]]:
    """The classes defined in one client module (never the ones it imports)."""
    for name, member in inspect.getmembers(module, inspect.isclass):
        if member.__module__ == module.__name__:
            yield name, member


def _tool_method(tool_name: str) -> Callable[..., Any] | None:
    """The Api method one served tool dispatches to, or ``None``.

    A generated tool is served as ``<prefix>_<method>`` of the client its
    prefix names, so the resolution is per client — never the fleet
    gate's first-wins collapse across the seven clients. A tool that
    dispatches to no Api method (the knowledge-graph ingest tool) returns
    ``None`` and carries its declaration on the served function.
    """
    prefix, _, rest = tool_name.partition("_")
    cls = _CLIENTS.get(prefix)
    if cls is None or not rest:
        return None
    member = getattr(cls, rest, None)
    return member if callable(member) else None


def _declare_write_methods() -> None:
    """Declare every write-verb Api method destructive, once, at import.

    The loop is the one declared mechanism for the generated surface: it
    keys on the method's declared HTTP verb and applies
    :func:`scion_sdk.mcp.destructive.destructive_operation` to each POST,
    PUT, PATCH or DELETE method of every generated client class. The
    declaration is read at registration, so each served write tool arms
    the runtime confirmation gate and serves ``destructive_hint`` true.
    """
    from scion_sdk.mcp.destructive import destructive_operation
    from scion_sdk.mcp.method_tools import operation_verb

    for module in _api_client_modules():
        for _class_name, cls in _client_classes(module):
            for method_name, member in vars(cls).items():
                if method_name.startswith("_") or not callable(member):
                    continue
                if operation_verb(member) in _WRITE_VERBS:
                    # Row: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
                    destructive_operation(member)


# --- The explicit declaration tables ----------------------------------------

#: The GET reads whose served tool name the fleet gate classifies as a
#: write: "login"/"logout" the session endpoints, "rename"/"rename_bulk"
#: the rename commands, "update" the update endpoints, "log_file_update"
#: the log-file endpoints, and Seerr's "request" reads and the
#: "discover_reset"/"jellyfin_sync"/"plex_sync" settings reads. The fleet
#: gate serves a name-write destructive and requires its Api method to
#: carry the explicit declaration, so the served effect follows the
#: declaration by declaring these reads too — the gate's name rule, not
#: the method's verb, is their declaration basis (the 64b fix lane and
#: the portainer lane precedent). The enumeration test pins every name to
#: an existing, declared GET method.
_GATE_FORCED_DESTRUCTIVE_TOOLS = frozenset(
    {
        "chaptarr_get_log_file_update",
        "chaptarr_get_log_file_update_filename",
        "chaptarr_get_login",
        "chaptarr_get_logout",
        "chaptarr_get_rename",
        "chaptarr_get_update",
        "lidarr_get_log_file_update",
        "lidarr_get_log_file_update_filename",
        "lidarr_get_login",
        "lidarr_get_logout",
        "lidarr_get_rename",
        "lidarr_get_update",
        "prowlarr_get_log_file_update",
        "prowlarr_get_log_file_update_filename",
        "prowlarr_get_login",
        "prowlarr_get_logout",
        "prowlarr_get_update",
        "radarr_get_log_file_update",
        "radarr_get_log_file_update_filename",
        "radarr_get_login",
        "radarr_get_logout",
        "radarr_get_rename",
        "radarr_get_update",
        "seerr_get_request",
        "seerr_get_request_count",
        "seerr_get_request_id",
        "seerr_get_settings_discover_reset",
        "seerr_get_settings_jellyfin_sync",
        "seerr_get_settings_plex_sync",
        "sonarr_get_log_file_update",
        "sonarr_get_log_file_update_filename",
        "sonarr_get_login",
        "sonarr_get_logout",
        "sonarr_get_rename",
        "sonarr_get_rename_bulk",
        "sonarr_get_update",
    }
)

#: The reads whose upstream response can carry credentials or free-form
#: plugin payloads, declared destructive with their real content:
#: - the host configuration reads (username, password, apiKey,
#:   oidcClientSecret, sslCertPassword, proxyPassword — documented in the
#:   HostConfigResource of every .NET client);
#: - the download-client, indexer and notification instance reads (their
#:   ``fields`` are free-form plugin configuration and carry per-
#:   implementation keys and tokens);
#: - the Seerr settings reads that return API keys or webhook tokens
#:   (MainSettings.apiKey, JellyfinSettings.adminPass, the Radarr/Sonarr/
#:   Tautulli apiKey, the notification webhook tokens, the SMTP
#:   authUser/authPass, the user notification pgpKey and tokens);
#: - the Bazarr Autopulse configuration (it embeds the Plex OAuth access
#:   token — bazarr/utilities/autopulse_webhook.py);
#: - the Prowlarr download-client configuration reads (their documented
#:   resource carries no field beyond the id, and a read model with only
#:   id or name fields is a defect; with the fleet gate's first-wins owner
#:   lookup the whole download-client config family is declared uniformly,
#:   fail-closed).
_VALUE_BEARING_DESTRUCTIVE_TOOLS = frozenset(
    {
        "bazarr_get_plex_autopulse_config",
        "chaptarr_get_config_downloadclient",
        "chaptarr_get_config_downloadclient_id",
        "chaptarr_get_config_host",
        "chaptarr_get_config_host_id",
        "chaptarr_get_downloadclient",
        "chaptarr_get_downloadclient_id",
        "chaptarr_get_indexer",
        "chaptarr_get_indexer_id",
        "chaptarr_get_notification",
        "chaptarr_get_notification_id",
        "lidarr_get_config_downloadclient",
        "lidarr_get_config_downloadclient_id",
        "lidarr_get_config_host",
        "lidarr_get_config_host_id",
        "lidarr_get_downloadclient",
        "lidarr_get_downloadclient_id",
        "lidarr_get_indexer",
        "lidarr_get_indexer_id",
        "lidarr_get_notification",
        "lidarr_get_notification_id",
        "prowlarr_get_config_downloadclient",
        "prowlarr_get_config_downloadclient_id",
        "prowlarr_get_config_host",
        "prowlarr_get_config_host_id",
        "prowlarr_get_downloadclient",
        "prowlarr_get_downloadclient_id",
        "prowlarr_get_indexer",
        "prowlarr_get_indexer_id",
        "prowlarr_get_notification",
        "prowlarr_get_notification_id",
        "radarr_get_config_downloadclient",
        "radarr_get_config_downloadclient_id",
        "radarr_get_config_host",
        "radarr_get_config_host_id",
        "radarr_get_downloadclient",
        "radarr_get_downloadclient_id",
        "radarr_get_indexer",
        "radarr_get_indexer_id",
        "radarr_get_notification",
        "radarr_get_notification_id",
        "seerr_get_settings_jellyfin",
        "seerr_get_settings_main",
        "seerr_get_settings_network",
        "seerr_get_settings_notifications_discord",
        "seerr_get_settings_notifications_email",
        "seerr_get_settings_notifications_gotify",
        "seerr_get_settings_notifications_ntfy",
        "seerr_get_settings_notifications_pushbullet",
        "seerr_get_settings_notifications_pushover",
        "seerr_get_settings_notifications_slack",
        "seerr_get_settings_notifications_telegram",
        "seerr_get_settings_notifications_webhook",
        "seerr_get_settings_radarr",
        "seerr_get_settings_sonarr",
        "seerr_get_settings_tautulli",
        "seerr_get_user_id_settings_notifications",
        "sonarr_get_config_downloadclient",
        "sonarr_get_config_downloadclient_id",
        "sonarr_get_config_host",
        "sonarr_get_config_host_id",
        "sonarr_get_downloadclient",
        "sonarr_get_downloadclient_id",
        "sonarr_get_indexer",
        "sonarr_get_indexer_id",
        "sonarr_get_notification",
        "sonarr_get_notification_id",
    }
)

#: The hand-written composite writes that carry no single declared verb:
#: they look a record up and add it, so the verb loop cannot see a write.
#: ``lidarr_request_album`` already carries its declaration at its
#: definition (the music-request lane); the table re-applies it idempotently
#: so the enumeration covers every hand-written write in one place.
_HAND_WRITTEN_WRITE_TOOLS = frozenset(
    {
        "lidarr_request_album",
        "radarr_add_movie",
        "sonarr_add_series",
    }
)

#: The knowledge-graph ingest tool: it dispatches to no Api method and
#: carries its declaration on the served function (it writes typed nodes
#: into medulla through the native-ingest transaction).
_INGEST_TOOLS = frozenset({"arr_ingest_library"})

#: The hand-written reads whose docstring carries no verb line, so the verb
#: loop sees no verb and the gate sees no write-verb: served read-only,
#: pinned here so the enumeration fails for any tool without a basis.
_VERB_LESS_READ_TOOLS = frozenset(
    {
        "prowlarr_get_history_by_title",
        "prowlarr_search",
        "radarr_lookup_movie",
        "sonarr_lookup_series",
    }
)


def _declare_tabled_reads() -> None:
    """Declare every tabled read and hand-written write destructive.

    Each name resolves to one client method through the per-client map and
    carries the explicit declaration there; a name whose method the
    generated clients no longer define raises at import, never silently
    skipping the declaration.
    """
    from scion_sdk.mcp.destructive import destructive_operation

    tabled = sorted(
        _GATE_FORCED_DESTRUCTIVE_TOOLS
        | _VALUE_BEARING_DESTRUCTIVE_TOOLS
        | _HAND_WRITTEN_WRITE_TOOLS
    )
    for tool_name in tabled:
        prefix, _, rest = tool_name.partition("_")
        cls = _CLIENTS[prefix]
        method = getattr(cls, rest, None)
        if not callable(method):
            raise RuntimeError(
                f"the effect tables name a tool the clients no longer serve: "
                f"{tool_name}"
            )
        # Row: CONN-ARR-MCP-CONNECTOR-CONTENT-R006
        destructive_operation(method)


# --- The closed configuration models ----------------------------------------


class SonarrNamingConfig(BaseModel):
    """The Sonarr naming configuration (NamingConfigResource)."""

    id: int
    renameEpisodes: bool
    replaceIllegalCharacters: bool
    colonReplacementFormat: int
    customColonReplacementFormat: str | None
    multiEpisodeStyle: int
    standardEpisodeFormat: str
    dailyEpisodeFormat: str
    animeEpisodeFormat: str
    seriesFolderFormat: str
    seasonFolderFormat: str
    specialsFolderFormat: str


class SonarrNamingExamples(BaseModel):
    """The Sonarr naming examples (NamingExampleResource)."""

    singleEpisodeExample: str
    multiEpisodeExample: str
    dailyEpisodeExample: str
    animeEpisodeExample: str
    animeMultiEpisodeExample: str
    seriesFolderExample: str
    seasonFolderExample: str
    specialsFolderExample: str


class SonarrUiConfig(BaseModel):
    """The Sonarr UI configuration (UiConfigResource)."""

    id: int
    firstDayOfWeek: int
    calendarWeekColumnHeader: str | None
    shortDateFormat: str | None
    longDateFormat: str | None
    timeFormat: str | None
    timeZone: str | None
    showRelativeDates: bool
    enableColorImpairedMode: bool
    theme: str | None
    uiLanguage: int


class SonarrMediaManagementConfig(BaseModel):
    """The Sonarr media-management configuration."""

    id: int
    autoUnmonitorPreviouslyDownloadedEpisodes: bool
    recycleBin: str | None
    recycleBinCleanupDays: int
    downloadPropersAndRepacks: int
    createEmptySeriesFolders: bool
    deleteEmptyFolders: bool
    fileDate: int
    rescanAfterRefresh: int
    setPermissionsLinux: bool
    chmodFolder: str | None
    chownGroup: str | None
    episodeTitleRequired: int
    skipFreeSpaceCheckWhenGrabbing: bool
    skipFreeSpaceCheckWhenImporting: bool
    minimumFreeSpaceWhenImporting: int
    copyUsingHardlinks: bool
    useScriptImport: bool
    scriptImportPath: str | None
    importExtraFiles: bool
    extraFileExtensions: str | None
    enableMediaInfo: bool
    userRejectedExtensions: str | None
    seasonPackUpgrade: int
    seasonPackUpgradeThreshold: float


class SonarrIndexerConfig(BaseModel):
    """The Sonarr indexer configuration (IndexerConfigResource)."""

    id: int
    minimumAge: int
    retention: int
    maximumSize: int
    rssSyncInterval: int


class SonarrImportListConfig(BaseModel):
    """The Sonarr import-list configuration (ImportListConfigResource)."""

    id: int
    listSyncLevel: int
    listSyncTag: int


class RadarrNamingConfig(BaseModel):
    """The Radarr naming configuration (NamingConfigResource)."""

    id: int
    renameMovies: bool
    replaceIllegalCharacters: bool
    colonReplacementFormat: int
    standardMovieFormat: str
    movieFolderFormat: str


class RadarrNamingExamples(BaseModel):
    """The Radarr naming examples (NamingExampleResource)."""

    movieExample: str
    movieFolderExample: str


class RadarrUiConfig(BaseModel):
    """The Radarr UI configuration (UiConfigResource)."""

    id: int
    firstDayOfWeek: int
    calendarWeekColumnHeader: str | None
    movieRuntimeFormat: int
    shortDateFormat: str | None
    longDateFormat: str | None
    timeFormat: str | None
    showRelativeDates: bool
    enableColorImpairedMode: bool
    movieInfoLanguage: int
    uiLanguage: int
    theme: str | None


class RadarrMediaManagementConfig(BaseModel):
    """The Radarr media-management configuration."""

    id: int
    autoUnmonitorPreviouslyDownloadedMovies: bool
    recycleBin: str | None
    recycleBinCleanupDays: int
    downloadPropersAndRepacks: int
    createEmptyMovieFolders: bool
    deleteEmptyFolders: bool
    fileDate: int
    rescanAfterRefresh: int
    autoRenameFolders: bool
    pathsDefaultStatic: bool
    setPermissionsLinux: bool
    chmodFolder: str | None
    chownGroup: str | None
    skipFreeSpaceCheckWhenImporting: bool
    minimumFreeSpaceWhenImporting: int
    copyUsingHardlinks: bool
    useScriptImport: bool
    scriptImportPath: str | None
    importExtraFiles: bool
    extraFileExtensions: str | None
    enableMediaInfo: bool


class RadarrIndexerConfig(BaseModel):
    """The Radarr indexer configuration (IndexerConfigResource)."""

    id: int
    minimumAge: int
    maximumSize: int
    retention: int
    rssSyncInterval: int
    preferIndexerFlags: bool
    availabilityDelay: int
    allowHardcodedSubs: bool
    whitelistedHardcodedSubs: str | None


class RadarrImportListConfig(BaseModel):
    """The Radarr import-list configuration (ImportListConfigResource)."""

    id: int
    listSyncLevel: str


class RadarrMetadataConfig(BaseModel):
    """The Radarr metadata configuration (MetadataConfigResource)."""

    id: int
    certificationCountry: str


class LidarrNamingConfig(BaseModel):
    """The Lidarr naming configuration (NamingConfigResource)."""

    id: int
    renameTracks: bool
    replaceIllegalCharacters: bool
    colonReplacementFormat: int
    standardTrackFormat: str
    multiDiscTrackFormat: str
    artistFolderFormat: str
    includeArtistName: bool
    includeAlbumTitle: bool
    includeQuality: bool
    replaceSpaces: bool
    separator: str
    numberStyle: str


class LidarrNamingExamples(BaseModel):
    """The Lidarr naming examples (NamingExampleResource)."""

    singleTrackExample: str
    multiDiscTrackExample: str
    artistFolderExample: str
    albumFolderExample: str


class LidarrUiConfig(BaseModel):
    """The Lidarr UI configuration (UiConfigResource)."""

    id: int
    firstDayOfWeek: int
    calendarWeekColumnHeader: str | None
    shortDateFormat: str | None
    longDateFormat: str | None
    timeFormat: str | None
    showRelativeDates: bool
    enableColorImpairedMode: bool
    uiLanguage: int
    expandAlbumByDefault: bool
    expandSingleByDefault: bool
    expandEPByDefault: bool
    expandBroadcastByDefault: bool
    expandOtherByDefault: bool
    theme: str | None


class LidarrMediaManagementConfig(BaseModel):
    """The Lidarr media-management configuration."""

    id: int
    autoUnmonitorPreviouslyDownloadedTracks: bool
    recycleBin: str | None
    recycleBinCleanupDays: int
    downloadPropersAndRepacks: int
    createEmptyArtistFolders: bool
    deleteEmptyFolders: bool
    fileDate: int
    watchLibraryForChanges: bool
    rescanAfterRefresh: int
    allowFingerprinting: int
    setPermissionsLinux: bool
    chmodFolder: str | None
    chownGroup: str | None
    skipFreeSpaceCheckWhenImporting: bool
    minimumFreeSpaceWhenImporting: int
    copyUsingHardlinks: bool
    enableMediaInfo: bool
    useScriptImport: bool
    scriptImportPath: str | None
    importExtraFiles: bool
    extraFileExtensions: str | None


class LidarrIndexerConfig(BaseModel):
    """The Lidarr indexer configuration (IndexerConfigResource)."""

    id: int
    minimumAge: int
    maximumSize: int
    retention: int
    rssSyncInterval: int


class LidarrMetadataProviderConfig(BaseModel):
    """The Lidarr metadata-provider configuration."""

    id: int
    metadataSource: str
    writeAudioTags: int
    scrubAudioTags: bool
    embedCoverArt: bool


class ChaptarrNamingConfig(BaseModel):
    """The Chaptarr naming configuration (Readarr NamingConfigResource)."""

    id: int
    renameBooks: bool
    replaceIllegalCharacters: bool
    colonReplacementFormat: int
    standardBookFormat: str
    authorFolderFormat: str
    includeAuthorName: bool
    includeBookTitle: bool
    includeQuality: bool
    replaceSpaces: bool
    separator: str
    numberStyle: str


class ChaptarrNamingExamples(BaseModel):
    """The Chaptarr naming examples (Readarr NamingExampleResource)."""

    singleBookExample: str
    multiPartBookExample: str
    authorFolderExample: str


class ChaptarrUiConfig(BaseModel):
    """The Chaptarr UI configuration (Readarr UiConfigResource)."""

    id: int
    firstDayOfWeek: int
    calendarWeekColumnHeader: str | None
    shortDateFormat: str | None
    longDateFormat: str | None
    timeFormat: str | None
    showRelativeDates: bool
    enableColorImpairedMode: bool
    uiLanguage: int
    theme: str | None


class ChaptarrMediaManagementConfig(BaseModel):
    """The Chaptarr media-management configuration (Readarr)."""

    id: int
    autoUnmonitorPreviouslyDownloadedBooks: bool
    recycleBin: str | None
    recycleBinCleanupDays: int
    downloadPropersAndRepacks: int
    createEmptyAuthorFolders: bool
    deleteEmptyFolders: bool
    fileDate: int
    watchLibraryForChanges: bool
    rescanAfterRefresh: int
    allowFingerprinting: int
    setPermissionsLinux: bool
    chmodFolder: str | None
    chownGroup: str | None
    skipFreeSpaceCheckWhenImporting: bool
    minimumFreeSpaceWhenImporting: int
    copyUsingHardlinks: bool
    importExtraFiles: bool
    extraFileExtensions: str | None


class ChaptarrIndexerConfig(BaseModel):
    """The Chaptarr indexer configuration (Readarr IndexerConfigResource)."""

    id: int
    minimumAge: int
    maximumSize: int
    retention: int
    rssSyncInterval: int


class ChaptarrMetadataProviderConfig(BaseModel):
    """The Chaptarr metadata-provider configuration (Readarr)."""

    id: int
    writeAudioTags: int
    scrubAudioTags: bool
    writeBookTags: int
    updateCovers: bool
    embedMetadata: bool


class ChaptarrDevelopmentConfig(BaseModel):
    """The Chaptarr development configuration (Readarr Development)."""

    id: int
    metadataSource: str
    consoleLogLevel: str | None
    logSql: bool
    logRotate: int
    filterSentryEvents: bool


class ProwlarrDevelopmentConfig(BaseModel):
    """The Prowlarr development configuration."""

    id: int
    consoleLogLevel: str | None
    logSql: bool
    logIndexerResponse: bool
    logRotate: int
    filterSentryEvents: bool


class ProwlarrUiConfig(BaseModel):
    """The Prowlarr UI configuration (UiConfigResource)."""

    id: int
    firstDayOfWeek: int
    calendarWeekColumnHeader: str | None
    shortDateFormat: str | None
    longDateFormat: str | None
    timeFormat: str | None
    showRelativeDates: bool
    enableColorImpairedMode: bool
    uiLanguage: str | None
    theme: str | None


class SeerrWatchProviderRegion(BaseModel):
    """One Seerr watch-provider region (WatchProviderRegion)."""

    iso_3166_1: str
    english_name: str
    native_name: str


class SeerrWatchProviderDetails(BaseModel):
    """One Seerr watch-provider detail (WatchProviderDetails)."""

    displayPriority: float | None
    logoPath: str | None
    id: int | None
    name: str | None


class SeerrWatchProviderRegionGroups(BaseModel):
    """One Seerr watch-provider region group (WatchProviders)."""

    iso_3166_1: str
    link: str | None
    buy: list[SeerrWatchProviderDetails]
    flatrate: list[SeerrWatchProviderDetails]


class BazarrProviderStatus(BaseModel):
    """One Bazarr subtitle-provider status entry."""

    name: str
    status: str
    retry: str


class BazarrProviderEpisodeMatch(BaseModel):
    """One Bazarr episode subtitle-provider match."""

    dont_matches: list[str]
    forced: str | None
    hearing_impaired: str | None
    language: str | None
    matches: list[str]
    original_format: str | None
    orig_score: int | None
    provider: str | None
    release_info: list[str] | None
    score: int | None
    score_without_hash: int | None
    subtitle: str | None
    uploader: str | None
    url: str | None


class BazarrProviderMovieMatch(BaseModel):
    """One Bazarr movie subtitle-provider match."""

    dont_matches: list[str]
    forced: str | None
    hearing_impaired: str | None
    language: str | None
    matches: list[str]
    original_format: str | None
    orig_score: int | None
    provider: str | None
    release_info: list[str] | None
    score: int | None
    score_without_hash: int | None
    subtitle: str | None
    uploader: str | None
    url: str | None


#: The closed output model of every configuration read that stays a read,
#: keyed by served tool name: ``(model, shape)``. The shape names the
#: upstream body: ``object`` is one JSON object described by the model,
#: ``wrapped-array`` a bare JSON list served under the ``result`` wrap
#: envelope, ``data-array`` a Bazarr ``{"data": [...]}`` envelope.
_CLOSED_OUTPUT_MODELS: dict[str, tuple[type[BaseModel], str]] = {
    "sonarr_get_config_naming": (SonarrNamingConfig, "object"),
    "sonarr_get_config_naming_id": (SonarrNamingConfig, "object"),
    "sonarr_get_config_naming_examples": (SonarrNamingExamples, "object"),
    "sonarr_get_config_ui": (SonarrUiConfig, "object"),
    "sonarr_get_config_ui_id": (SonarrUiConfig, "object"),
    "sonarr_get_config_mediamanagement": (SonarrMediaManagementConfig, "object"),
    "sonarr_get_config_mediamanagement_id": (
        SonarrMediaManagementConfig,
        "object",
    ),
    "sonarr_get_config_indexer": (SonarrIndexerConfig, "object"),
    "sonarr_get_config_indexer_id": (SonarrIndexerConfig, "object"),
    "sonarr_get_config_importlist": (SonarrImportListConfig, "object"),
    "sonarr_get_config_importlist_id": (SonarrImportListConfig, "object"),
    "radarr_get_config_naming": (RadarrNamingConfig, "object"),
    "radarr_get_config_naming_id": (RadarrNamingConfig, "object"),
    "radarr_get_config_naming_examples": (RadarrNamingExamples, "object"),
    "radarr_get_config_ui": (RadarrUiConfig, "object"),
    "radarr_get_config_ui_id": (RadarrUiConfig, "object"),
    "radarr_get_config_mediamanagement": (RadarrMediaManagementConfig, "object"),
    "radarr_get_config_mediamanagement_id": (
        RadarrMediaManagementConfig,
        "object",
    ),
    "radarr_get_config_indexer": (RadarrIndexerConfig, "object"),
    "radarr_get_config_indexer_id": (RadarrIndexerConfig, "object"),
    "radarr_get_config_importlist": (RadarrImportListConfig, "object"),
    "radarr_get_config_importlist_id": (RadarrImportListConfig, "object"),
    "radarr_get_config_metadata": (RadarrMetadataConfig, "object"),
    "radarr_get_config_metadata_id": (RadarrMetadataConfig, "object"),
    "lidarr_get_config_naming": (LidarrNamingConfig, "object"),
    "lidarr_get_config_naming_id": (LidarrNamingConfig, "object"),
    "lidarr_get_config_naming_examples": (LidarrNamingExamples, "object"),
    "lidarr_get_config_ui": (LidarrUiConfig, "object"),
    "lidarr_get_config_ui_id": (LidarrUiConfig, "object"),
    "lidarr_get_config_mediamanagement": (LidarrMediaManagementConfig, "object"),
    "lidarr_get_config_mediamanagement_id": (
        LidarrMediaManagementConfig,
        "object",
    ),
    "lidarr_get_config_indexer": (LidarrIndexerConfig, "object"),
    "lidarr_get_config_indexer_id": (LidarrIndexerConfig, "object"),
    "lidarr_get_config_metadataprovider": (LidarrMetadataProviderConfig, "object"),
    "lidarr_get_config_metadataprovider_id": (
        LidarrMetadataProviderConfig,
        "object",
    ),
    "chaptarr_get_config_naming": (ChaptarrNamingConfig, "object"),
    "chaptarr_get_config_naming_id": (ChaptarrNamingConfig, "object"),
    "chaptarr_get_config_naming_examples": (ChaptarrNamingExamples, "object"),
    "chaptarr_get_config_ui": (ChaptarrUiConfig, "object"),
    "chaptarr_get_config_ui_id": (ChaptarrUiConfig, "object"),
    "chaptarr_get_config_mediamanagement": (ChaptarrMediaManagementConfig, "object"),
    "chaptarr_get_config_mediamanagement_id": (
        ChaptarrMediaManagementConfig,
        "object",
    ),
    "chaptarr_get_config_indexer": (ChaptarrIndexerConfig, "object"),
    "chaptarr_get_config_indexer_id": (ChaptarrIndexerConfig, "object"),
    "chaptarr_get_config_metadataprovider": (
        ChaptarrMetadataProviderConfig,
        "object",
    ),
    "chaptarr_get_config_metadataprovider_id": (
        ChaptarrMetadataProviderConfig,
        "object",
    ),
    "chaptarr_get_config_development": (ChaptarrDevelopmentConfig, "object"),
    "chaptarr_get_config_development_id": (ChaptarrDevelopmentConfig, "object"),
    "prowlarr_get_config_development": (ProwlarrDevelopmentConfig, "object"),
    "prowlarr_get_config_development_id": (ProwlarrDevelopmentConfig, "object"),
    "prowlarr_get_config_ui": (ProwlarrUiConfig, "object"),
    "prowlarr_get_config_ui_id": (ProwlarrUiConfig, "object"),
    "seerr_get_watchproviders_regions": (SeerrWatchProviderRegion, "wrapped-array"),
    "seerr_get_watchproviders_movies": (
        SeerrWatchProviderRegionGroups,
        "wrapped-array",
    ),
    "seerr_get_watchproviders_tv": (SeerrWatchProviderRegionGroups, "wrapped-array"),
    "bazarr_get_providers": (BazarrProviderStatus, "data-array"),
    "bazarr_get_provider_episodes": (BazarrProviderEpisodeMatch, "data-array"),
    "bazarr_get_provider_movies": (BazarrProviderMovieMatch, "data-array"),
}

#: The served output-schema property a wrapped-array read serves its list
#: under: the runtime wraps a list return as ``{"result": [...]}`` when the
#: served schema declares the wrap.
_WRAP_ENVELOPE_KEY = "result"

#: The Bazarr response envelope key (flask_restx ``envelope='data'``).
_DATA_ENVELOPE_KEY = "data"


def _nested_model(annotation: Any) -> type[BaseModel] | None:
    """The model inside one annotation, or ``None`` when it stays free-form."""
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation
    for argument in get_args(annotation):
        found = _nested_model(argument)
        if found is not None:
            return found
    return None


def _allowlist_of(model: type[BaseModel]) -> dict[str, Any]:
    """The allowlist spec of one model: the wire keys and their nested specs."""
    spec: dict[str, Any] = {}
    for name, field in model.model_fields.items():
        nested = _nested_model(field.annotation)
        spec[name] = _allowlist_of(nested) if nested is not None else None
    return spec


def _narrow(value: Any, spec: dict[str, Any] | None) -> Any:
    """Keep only the allowlisted keys of one upstream body value."""
    if spec is None:
        return value
    if isinstance(value, dict):
        return {
            key: _narrow(item, spec.get(key))
            for key, item in value.items()
            if key in spec
        }
    if isinstance(value, list):
        return [_narrow(item, spec) for item in value]
    return value


def _wrap_filter(
    original: Callable[..., Any], spec: dict[str, Any]
) -> Callable[..., Any]:
    """One generated method wrapped so its reply carries only the allowlist."""

    @functools.wraps(original)
    def filtered(self: Any, *args: Any, **kwargs: Any) -> Any:
        return _narrow(original(self, *args, **kwargs), spec)

    return filtered


def _install_filters() -> None:
    """Wrap every closed-response method on its generated client class.

    The wrappers keep ``functools.wraps`` so the SDK still types each tool
    from the generated signature and ``operation_verb`` still reads the
    declared verb through ``inspect.unwrap``; they run after the declaration
    passes, so a declared method keeps its declaration through the wrap
    (``functools.wraps`` copies the declaration attribute).
    """
    wrapped: set[tuple[str, str]] = set()
    for tool_name, (model, shape) in sorted(_CLOSED_OUTPUT_MODELS.items()):
        prefix, _, rest = tool_name.partition("_")
        cls = _CLIENTS[prefix]
        if not callable(getattr(cls, rest, None)):
            raise RuntimeError(
                "the generated Api clients no longer define the closed-response "
                f"method: {tool_name}"
            )
        if (prefix, rest) in wrapped:
            continue
        spec = _allowlist_of(model)
        if shape == "data-array":
            spec = {_DATA_ENVELOPE_KEY: spec}
        setattr(cls, rest, _wrap_filter(getattr(cls, rest), spec))
        wrapped.add((prefix, rest))


# --- The served surface -------------------------------------------------------


def closed_envelope(model: type[BaseModel], shape: str) -> dict[str, Any]:
    """The closed served output schema of one configuration read.

    An ``object`` read serves the model itself, closed over its fixed
    property set. A ``wrapped-array`` read serves the list under the
    ``result`` envelope the runtime wraps the structured content with. A
    ``data-array`` read serves the Bazarr ``data`` envelope. No shape
    leaves a key outside the model served.
    """
    schema = model.model_json_schema()
    if shape == "wrapped-array":
        return {
            "title": f"{model.__name__}[]",
            "type": "object",
            "properties": {
                _WRAP_ENVELOPE_KEY: {"type": "array", "items": schema},
            },
            "required": [_WRAP_ENVELOPE_KEY],
            "additionalProperties": False,
            "x-fastmcp-wrap-result": True,
        }
    if shape == "data-array":
        return {
            "title": f"{model.__name__}[]",
            "type": "object",
            "properties": {
                _DATA_ENVELOPE_KEY: {"type": "array", "items": schema},
            },
            "required": [_DATA_ENVELOPE_KEY],
            "additionalProperties": False,
        }
    return {
        "title": model.__name__,
        "type": "object",
        "properties": schema.get("properties") or {},
        "required": schema.get("required") or [],
        "additionalProperties": False,
    }


def enforce_served_effects(mcp: Any) -> None:
    """Serve every tool the effect its declarations declare, in place.

    A tool is served ``destructive_hint`` true and ``read_only_hint``
    false iff its Api method or served function passes
    :func:`scion_sdk.mcp.destructive.is_declared_destructive` — a declared
    write verb or an explicit destructive declaration; every other tool is
    served ``read_only_hint`` true. The served tool name never overrides
    the declaration. Every closed configuration read additionally serves
    the closed output schema of its named model.
    """
    from scion_sdk.mcp.destructive import is_declared_destructive
    from scion_sdk.mcp.tool_surface import registered_tools

    for tool_name, component in registered_tools(mcp).items():
        method = _tool_method(tool_name)
        declared = False
        if method is not None:
            declared = is_declared_destructive(method)
        else:
            served_fn = getattr(component, "fn", None)
            declared = served_fn is not None and is_declared_destructive(served_fn)
        current = component.annotations
        component.annotations = ToolAnnotations(
            title=(current.title if current is not None else None)
            or tool_name.replace("_", " ").capitalize(),
            read_only_hint=not declared,
            destructive_hint=declared,
            idempotent_hint=current.idempotent_hint if current is not None else None,
            open_world_hint=(current.open_world_hint if current is not None else True),
        )
        model_entry = _CLOSED_OUTPUT_MODELS.get(tool_name)
        if model_entry is not None:
            component.output_schema = closed_envelope(*model_entry)


def register_tool_effects(context: Any) -> None:
    """The connector extra-registration: align the served surface after registration."""
    enforce_served_effects(context.server)


# --- The import-time passes, in order ----------------------------------------

_declare_write_methods()
_declare_tabled_reads()
_install_filters()
