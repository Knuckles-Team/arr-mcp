"""What Sonarr, Radarr and Lidarr provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.

The ``PROFILE`` block is what the README and the connector page are rendered from.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Manage your Sonarr, Radarr, Lidarr and Chaptarr libraries, Prowlarr indexers, Bazarr subtitles "
        "and Seerr requests from one place."
    ),
    asks=(
        "Which episodes of this series are missing, and what is in the download queue?",
        "Add the movie Arrival to Radarr with the 1080p quality profile.",
        "Which requests are waiting for approval in Seerr, and which indexers failed their last test?",
    ),
    example=ProfileExample(
        tool="sonarr_get_system_status",
        arguments={},
        text="Returns Sonarr's version and system status; nothing is changed.",
    ),
    # A tool name is <app>_<verb>_<resource>. For Seerr, ``???``, ``????`` and ``??????`` stand for
    # the three-, four- and six-letter verbs (get/put, post, delete), so a pattern names the
    # resource right after the verb and cannot match a resource that appears later in a name.
    purposes=(
        ProfilePurpose(
            purpose="Sonarr (TV) library",
            can_do="Find, add, monitor and remove TV series, episodes and episode files, and read the calendar, wanted lists, history, blocklist and import lists.",
            tools=(
                "sonarr_*_series*", "sonarr_*_episode*", "sonarr_*_episodefile*", "sonarr_*_seasonpass*",
                "sonarr_*_wanted*", "sonarr_*_manualimport*", "sonarr_*_rename*", "sonarr_*_mediacover*",
                "sonarr_*_history*", "sonarr_*_blocklist*", "sonarr_*_importlist*", "sonarr_*_importlistexclusion*",
                "sonarr_get_calendar*", "sonarr_add_*", "sonarr_lookup_*",
            ),
        ),
        ProfilePurpose(
            purpose="Sonarr (TV) downloads and indexers",
            can_do="Follow the download queue, search and grab releases, and manage Sonarr (TV)'s indexers, download clients, path mappings and commands.",
            tools=(
                "sonarr_*_queue*", "sonarr_*_command*", "sonarr_*_downloadclient*", "sonarr_*_indexer*",
                "sonarr_*_indexerflag*", "sonarr_*_remotepathmapping*", "sonarr_*_release", "sonarr_*_release_*",
                "sonarr_get_parse",
            ),
        ),
        ProfilePurpose(
            purpose="Sonarr (TV) settings and system",
            can_do="Manage Sonarr (TV)'s quality and release profiles, custom formats, tags, root folders, notifications, naming and host settings, and read its health, logs, tasks, updates and backups.",
            tools=(
                "sonarr_*_autotagging*", "sonarr_*_customfilter*", "sonarr_*_customformat*", "sonarr_*_delayprofile*",
                "sonarr_*_languageprofile*", "sonarr_*_language*", "sonarr_*_metadata*", "sonarr_*_notification*",
                "sonarr_*_qualityprofile*", "sonarr_*_qualitydefinition*", "sonarr_*_releaseprofile*",
                "sonarr_*_rootfolder*", "sonarr_*_tag*", "sonarr_*_system*", "sonarr_*_localization*",
                "sonarr_*_log*", "sonarr_*_login*", "sonarr_*_logout*", "sonarr_*_filesystem*",
                "sonarr_*_config_host*", "sonarr_*_config_mediamanagement*", "sonarr_*_config_naming*",
                "sonarr_*_config_ui*", "sonarr_get_api*", "sonarr_get_content*", "sonarr_get_diskspace*",
                "sonarr_get_feed*", "sonarr_get_health*", "sonarr_get_path*", "sonarr_get_ping*",
                "sonarr_get_update*", "sonarr_get_",
            ),
        ),
        ProfilePurpose(
            purpose="Radarr (movies) library",
            can_do="Find, add, monitor and remove movies and movie files, and read the calendar, wanted lists, history, blocklist, exclusions and import lists.",
            tools=(
                "radarr_*_movie*", "radarr_*_moviefile*", "radarr_*_alttitle*", "radarr_*_collection*",
                "radarr_*_credit*", "radarr_*_extrafile*", "radarr_*_wanted*", "radarr_*_manualimport*",
                "radarr_*_rename*", "radarr_*_mediacover*", "radarr_*_history*", "radarr_*_blocklist*",
                "radarr_*_importlist*", "radarr_*_exclusions*", "radarr_get_calendar*", "radarr_add_*",
                "radarr_lookup_*",
            ),
        ),
        ProfilePurpose(
            purpose="Radarr (movies) downloads and indexers",
            can_do="Follow the download queue, search and grab releases, and manage Radarr (movies)'s indexers, download clients, path mappings and commands.",
            tools=(
                "radarr_*_queue*", "radarr_*_command*", "radarr_*_downloadclient*", "radarr_*_indexer*",
                "radarr_*_indexerflag*", "radarr_*_remotepathmapping*", "radarr_*_release", "radarr_*_release_*",
                "radarr_get_parse",
            ),
        ),
        ProfilePurpose(
            purpose="Radarr (movies) settings and system",
            can_do="Manage Radarr (movies)'s quality and release profiles, custom formats, tags, root folders, notifications, naming and host settings, and read its health, logs, tasks, updates and backups.",
            tools=(
                "radarr_*_autotagging*", "radarr_*_customfilter*", "radarr_*_customformat*", "radarr_*_delayprofile*",
                "radarr_*_language*", "radarr_*_metadata*", "radarr_*_notification*", "radarr_*_qualityprofile*",
                "radarr_*_qualitydefinition*", "radarr_*_releaseprofile*", "radarr_*_rootfolder*",
                "radarr_*_tag*", "radarr_*_system*", "radarr_*_localization*", "radarr_*_log*",
                "radarr_*_login*", "radarr_*_logout*", "radarr_*_filesystem*", "radarr_*_config_host*",
                "radarr_*_config_mediamanagement*", "radarr_*_config_metadata*", "radarr_*_config_naming*",
                "radarr_*_config_ui*", "radarr_get_api*", "radarr_get_content*", "radarr_get_diskspace*",
                "radarr_get_feed*", "radarr_get_health*", "radarr_get_path*", "radarr_get_ping*",
                "radarr_get_update*", "radarr_get_",
            ),
        ),
        ProfilePurpose(
            purpose="Lidarr (music) library",
            can_do="Find, add, monitor and remove artists, albums and tracks, and read the calendar, wanted lists, history, blocklist and import lists.",
            tools=(
                "lidarr_*_album*", "lidarr_*_artist*", "lidarr_*_track*", "lidarr_*_trackfile*",
                "lidarr_*_albumstudio*", "lidarr_*_search*", "lidarr_*_wanted*", "lidarr_*_manualimport*",
                "lidarr_*_rename*", "lidarr_*_mediacover*", "lidarr_*_history*", "lidarr_*_blocklist*",
                "lidarr_*_importlist*", "lidarr_*_importlistexclusion*", "lidarr_*_retag*", "lidarr_get_calendar*",
                "lidarr_add_*", "lidarr_lookup_*",
            ),
        ),
        ProfilePurpose(
            purpose="Lidarr (music) downloads and indexers",
            can_do="Follow the download queue, search and grab releases, and manage Lidarr (music)'s indexers, download clients, path mappings and commands.",
            tools=(
                "lidarr_*_queue*", "lidarr_*_command*", "lidarr_*_downloadclient*", "lidarr_*_indexer*",
                "lidarr_*_indexerflag*", "lidarr_*_remotepathmapping*", "lidarr_*_release", "lidarr_*_release_*",
                "lidarr_get_parse",
            ),
        ),
        ProfilePurpose(
            purpose="Lidarr (music) settings and system",
            can_do="Manage Lidarr (music)'s quality and release profiles, custom formats, tags, root folders, notifications, naming and host settings, and read its health, logs, tasks, updates and backups.",
            tools=(
                "lidarr_*_autotagging*", "lidarr_*_customfilter*", "lidarr_*_customformat*", "lidarr_*_delayprofile*",
                "lidarr_*_language*", "lidarr_*_metadata*", "lidarr_*_metadataprofile*", "lidarr_*_notification*",
                "lidarr_*_qualityprofile*", "lidarr_*_qualitydefinition*", "lidarr_*_releaseprofile*",
                "lidarr_*_rootfolder*", "lidarr_*_tag*", "lidarr_*_system*", "lidarr_*_localization*",
                "lidarr_*_log*", "lidarr_*_login*", "lidarr_*_logout*", "lidarr_*_filesystem*",
                "lidarr_*_config_host*", "lidarr_*_config_mediamanagement*", "lidarr_*_config_metadataprovider*",
                "lidarr_*_config_naming*", "lidarr_*_config_ui*", "lidarr_get_api*", "lidarr_get_content*",
                "lidarr_get_diskspace*", "lidarr_get_feed*", "lidarr_get_health*", "lidarr_get_path*",
                "lidarr_get_ping*", "lidarr_get_update*", "lidarr_get_",
            ),
        ),
        ProfilePurpose(
            purpose="Chaptarr (books) library",
            can_do="Find, add, monitor and remove authors and books, and read the calendar, wanted lists, history, blocklist and import lists.",
            tools=(
                "chaptarr_*_author*", "chaptarr_*_book*", "chaptarr_*_bookfile*", "chaptarr_*_bookshelf*",
                "chaptarr_*_edition*", "chaptarr_*_series*", "chaptarr_*_search*", "chaptarr_*_wanted*",
                "chaptarr_*_manualimport*", "chaptarr_*_rename*", "chaptarr_*_mediacover*", "chaptarr_*_history*",
                "chaptarr_*_blocklist*", "chaptarr_*_importlist*", "chaptarr_*_importlistexclusion*",
                "chaptarr_*_retag*", "chaptarr_get_calendar*", "chaptarr_add_*", "chaptarr_lookup_*",
            ),
        ),
        ProfilePurpose(
            purpose="Chaptarr (books) downloads and indexers",
            can_do="Follow the download queue, search and grab releases, and manage Chaptarr (books)'s indexers, download clients, path mappings and commands.",
            tools=(
                "chaptarr_*_queue*", "chaptarr_*_command*", "chaptarr_*_downloadclient*", "chaptarr_*_indexer*",
                "chaptarr_*_indexerflag*", "chaptarr_*_remotepathmapping*", "chaptarr_*_release",
                "chaptarr_*_release_*", "chaptarr_get_parse",
            ),
        ),
        ProfilePurpose(
            purpose="Chaptarr (books) settings and system",
            can_do="Manage Chaptarr (books)'s quality and release profiles, custom formats, tags, root folders, notifications, naming and host settings, and read its health, logs, tasks, updates and backups.",
            tools=(
                "chaptarr_*_customfilter*", "chaptarr_*_customformat*", "chaptarr_*_delayprofile*",
                "chaptarr_*_language*", "chaptarr_*_metadata*", "chaptarr_*_metadataprofile*",
                "chaptarr_*_notification*", "chaptarr_*_qualityprofile*", "chaptarr_*_qualitydefinition*",
                "chaptarr_*_releaseprofile*", "chaptarr_*_rootfolder*", "chaptarr_*_tag*", "chaptarr_*_system*",
                "chaptarr_*_localization*", "chaptarr_*_log*", "chaptarr_*_login*", "chaptarr_*_logout*",
                "chaptarr_*_filesystem*", "chaptarr_*_config_development*", "chaptarr_*_config_host*",
                "chaptarr_*_config_mediamanagement*", "chaptarr_*_config_metadataprovider*", "chaptarr_*_config_naming*",
                "chaptarr_*_config_ui*", "chaptarr_get_api*", "chaptarr_get_content*", "chaptarr_get_diskspace*",
                "chaptarr_get_feed*", "chaptarr_get_health*", "chaptarr_get_path*", "chaptarr_get_ping*",
                "chaptarr_get_update*", "chaptarr_get_",
            ),
        ),
        ProfilePurpose(
            purpose="Prowlarr indexers and search",
            can_do="Manage Prowlarr's indexers, indexer proxies and their statistics, search across all indexers and read search history.",
            tools=(
                "prowlarr_search", "prowlarr_*_indexer*", "prowlarr_*_search*", "prowlarr_get_id_*",
                "prowlarr_*_history*",
            ),
        ),
        ProfilePurpose(
            purpose="Prowlarr apps and download clients",
            can_do="Connect Prowlarr to Sonarr, Radarr and other apps, manage app sync profiles and download clients.",
            tools=(
                "prowlarr_*_applications*", "prowlarr_*_appprofile*", "prowlarr_*_downloadclient*",
            ),
        ),
        ProfilePurpose(
            purpose="Prowlarr settings and system",
            can_do="Manage Prowlarr's tags, notifications, filters, commands and host settings, and read its health, logs, tasks, updates and backups.",
            tools=(
                "prowlarr_*_command*", "prowlarr_*_customfilter*", "prowlarr_*_notification*",
                "prowlarr_*_tag*", "prowlarr_*_system*", "prowlarr_*_config_development*", "prowlarr_*_config_host*",
                "prowlarr_*_config_ui*", "prowlarr_*_filesystem*", "prowlarr_*_localization*",
                "prowlarr_*_log*", "prowlarr_get_api", "prowlarr_get_content_path", "prowlarr_get_health",
                "prowlarr_get_path", "prowlarr_get_ping", "prowlarr_get_update", "prowlarr_get_",
            ),
        ),
        ProfilePurpose(
            purpose="Bazarr subtitles and providers",
            can_do="Search, download, upload, extract and delete subtitles for movies, episodes and series, manage subtitle providers and read the history.",
            tools=(
                "bazarr_*_movies*", "bazarr_*_episodes*", "bazarr_*_series*", "bazarr_*_subtitle*",
                "bazarr_*_searches*", "bazarr_*_history*", "bazarr_*_provider*", "bazarr_*_languages*",
            ),
        ),
        ProfilePurpose(
            purpose="Bazarr system and media servers",
            can_do="Read Bazarr's status, tasks, logs and backups, link it to Plex, Jellyfin, Sonarr and Radarr, and browse their folders.",
            tools=(
                "bazarr_*_system*", "bazarr_*_plex*", "bazarr_*_jellyfin*", "bazarr_*_badges*",
                "bazarr_*_browse*", "bazarr_*_web*",
            ),
        ),
        ProfilePurpose(
            purpose="Seerr requests and users",
            can_do="Request movies and shows, approve or decline requests, handle issues, watchlists and blocklists, and manage users and sign-in.",
            tools=(
                "seerr_???_request*", "seerr_????_request*", "seerr_??????_request*", "seerr_*_issue*",
                "seerr_*_media*", "seerr_*_blocklist*", "seerr_*_blacklist*", "seerr_???_watchlist*",
                "seerr_????_watchlist*", "seerr_??????_watchlist*", "seerr_???_user*", "seerr_????_user*",
                "seerr_??????_user*", "seerr_*_auth*",
            ),
        ),
        ProfilePurpose(
            purpose="Seerr discover and search",
            can_do="Search and browse movies, shows, people and collections, with genres, ratings, certifications and where to watch.",
            tools=(
                "seerr_???_discover*", "seerr_????_discover*", "seerr_??????_discover*", "seerr_*_search*",
                "seerr_*_movie*", "seerr_*_tv*", "seerr_*_person*", "seerr_???_collection*", "seerr_????_collection*",
                "seerr_??????_collection*", "seerr_*_genres*", "seerr_*_keyword*", "seerr_???_network*",
                "seerr_????_network*", "seerr_??????_network*", "seerr_*_studio*", "seerr_*_regions*",
                "seerr_*_certifications*", "seerr_*_languages*", "seerr_*_watchproviders*", "seerr_*_backdrops*",
            ),
        ),
        ProfilePurpose(
            purpose="Seerr settings and services",
            can_do="Configure Seerr, its Sonarr and Radarr connections, notification agents and override rules, and read its status.",
            tools=(
                "seerr_???_settings*", "seerr_????_settings*", "seerr_??????_settings*", "seerr_*_service*",
                "seerr_*_override*", "seerr_???_status*", "seerr_????_status*", "seerr_??????_status*",
            ),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load the live library into the knowledge graph as typed nodes.",
            tools=(
                "arr_ingest_library",
            ),
        ),
    ),
    settings=(
        ProfileSetting(
            name="SONARR_BASE_URL",
            required=False,
            meaning="Address of your Sonarr server; needed to use Sonarr. LIDARR_*, CHAPTARR_* and BAZARR_* follow the same pattern.",
            example="https://sonarr.example.com",
        ),
        ProfileSetting(
            name="SONARR_TOKEN",
            required=False,
            meaning="Sonarr API key.",
            example="your-api-key",
        ),
        ProfileSetting(
            name="RADARR_BASE_URL",
            required=False,
            meaning="Address of your Radarr server; needed to use Radarr.",
            example="https://radarr.example.com",
        ),
        ProfileSetting(
            name="RADARR_TOKEN",
            required=False,
            meaning="Radarr API key.",
            example="your-api-key",
        ),
        ProfileSetting(
            name="PROWLARR_BASE_URL",
            required=False,
            meaning="Address of your Prowlarr server; needed to use Prowlarr.",
            example="https://prowlarr.example.com",
        ),
        ProfileSetting(
            name="PROWLARR_TOKEN",
            required=False,
            meaning="Prowlarr API key.",
            example="your-api-key",
        ),
        ProfileSetting(
            name="SEERR_BASE_URL",
            required=False,
            meaning="Address of your Seerr server; needed to use Seerr.",
            example="https://seerr.example.com",
        ),
        ProfileSetting(
            name="SEERR_API_KEY",
            required=False,
            meaning="Seerr API key.",
            example="your-api-key",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Sonarr, Radarr and Lidarr",
    profile=PROFILE,
)
