"""
Prowlarr API Client.

This module provides a class to interact with the Prowlarr API for managing indexers and applications.
"""

from typing import Any

from scion_sdk.tls.profile import ResolvedTLSProfile
from scion_sdk.tls.resolve import resolve_tls_profile

from arr_mcp.api._security import (
    build_client,
    decode_response,
    raise_for_api_error,
    request_url,
    send_request,
    validate_base_url,
)


class Api:
    """
    API client for Prowlarr.

    Handles authentication, request session management, and provides methods
    for various Prowlarr endpoints including applications, indexers, and system settings.
    """

    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        tls_profile: ResolvedTLSProfile | None = None,
    ):
        """
        Initialize the Prowlarr API client.

        Args:
            base_url (str): The base URL of the Prowlarr instance.
            token (Optional[str]): The API key or token for authentication.
            tls_profile: Runtime trust, mTLS, and proxy policy. Resolved automatically when omitted.
        """
        self.base_url, self._origin = validate_base_url(base_url)
        self.token = token
        self._tls_profile = tls_profile or resolve_tls_profile("prowlarr")
        self._session = build_client(self.base_url, self._tls_profile, token)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
    ) -> Any:
        """
        Generic request method for the Prowlarr API.

        Args:
            method (str): HTTP method (GET, POST, DELETE, etc.).
            endpoint (str): API endpoint path.
            params (Dict, optional): Query parameters for the request.
            data (Dict, optional): JSON body data for the request.

        Returns:
            Any: The JSON response from the API or a success status dictionary.

        Raises:
            Exception: If the API returns a status code >= 400.
        """
        url = request_url(self.base_url, self._origin, endpoint)
        response = send_request(self._session, method, url, params, data)
        try:
            raise_for_api_error(response)
            if response.status_code == 204:
                return {"status": "success"}
            result = decode_response(response)
            if isinstance(result, list):
                return {"result": result}
            return result
        finally:
            response.close()

    def get_api(self) -> Any:
        """Get the base API information."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api", params=params, data=None)

    def get_applications_id(self, id: int) -> Any:
        """Get details for a specific application by ID."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/applications/{id}", params=params, data=None
        )

    def put_applications_id(
        self, id: str, data: dict, forceSave: bool | None = None
    ) -> Any:
        """Update an existing application configuration."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request(
            "PUT", f"/api/v1/applications/{id}", params=params, data=data
        )

    def delete_applications_id(self, id: int) -> Any:
        """Delete an application configuration."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/applications/{id}", params=params, data=None
        )

    def get_applications(self) -> Any:
        """Get all applications managed by Prowlarr."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/applications", params=params, data=None)

    def post_applications(self, data: dict, forceSave: bool | None = None) -> Any:
        """Add a new applications."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request("POST", "/api/v1/applications", params=params, data=data)

    def put_applications_bulk(self, data: dict) -> Any:
        """Update applications bulk."""
        params: dict[str, Any] = {}
        return self._request(
            "PUT", "/api/v1/applications/bulk", params=params, data=data
        )

    def delete_applications_bulk(self, data: dict) -> Any:
        """Delete applications bulk."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", "/api/v1/applications/bulk", params=params, data=data
        )

    def get_applications_schema(self) -> Any:
        """Get applications schema."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/applications/schema", params=params, data=None
        )

    def post_applications_test(self, data: dict, forceTest: bool | None = None) -> Any:
        """Test applications."""
        params: dict[str, Any] = {}
        if forceTest is not None:
            params["forceTest"] = forceTest
        return self._request(
            "POST", "/api/v1/applications/test", params=params, data=data
        )

    def post_applications_testall(self) -> Any:
        """Add a new applications testall."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", "/api/v1/applications/testall", params=params, data=None
        )

    def post_applications_action_name(self, name: str, data: dict) -> Any:
        """Add a new applications action name."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", f"/api/v1/applications/action/{name}", params=params, data=data
        )

    def post_appprofile(self, data: dict) -> Any:
        """Add a new appprofile."""
        params: dict[str, Any] = {}
        return self._request("POST", "/api/v1/appprofile", params=params, data=data)

    def get_appprofile(self) -> Any:
        """Get appprofile."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/appprofile", params=params, data=None)

    def delete_appprofile_id(self, id: int) -> Any:
        """Delete appprofile id."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/appprofile/{id}", params=params, data=None
        )

    def put_appprofile_id(self, id: str, data: dict) -> Any:
        """Update appprofile id."""
        params: dict[str, Any] = {}
        return self._request(
            "PUT", f"/api/v1/appprofile/{id}", params=params, data=data
        )

    def get_appprofile_id(self, id: int) -> Any:
        """Get specific appprofile."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/appprofile/{id}", params=params, data=None
        )

    def get_appprofile_schema(self) -> Any:
        """Get appprofile schema."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/appprofile/schema", params=params, data=None
        )

    def post_login(self, returnUrl: str | None = None) -> Any:
        """Add a new login."""
        params: dict[str, Any] = {}
        if returnUrl is not None:
            params["returnUrl"] = returnUrl
        return self._request("POST", "/login", params=params, data=None)

    def get_login(self) -> Any:
        """Get login."""
        params: dict[str, Any] = {}
        return self._request("GET", "/login", params=params, data=None)

    def get_logout(self) -> Any:
        """Get logout."""
        params: dict[str, Any] = {}
        return self._request("GET", "/logout", params=params, data=None)

    def get_system_backup(self) -> Any:
        """Get system backup."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/system/backup", params=params, data=None)

    def delete_system_backup_id(self, id: int) -> Any:
        """Delete system backup id."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/system/backup/{id}", params=params, data=None
        )

    def post_system_backup_restore_id(self, id: int) -> Any:
        """Add a new system backup restore id."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", f"/api/v1/system/backup/restore/{id}", params=params, data=None
        )

    def post_system_backup_restore_upload(self) -> Any:
        """Add a new system backup restore upload."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", "/api/v1/system/backup/restore/upload", params=params, data=None
        )

    def get_command_id(self, id: int) -> Any:
        """Get specific command."""
        params: dict[str, Any] = {}
        return self._request("GET", f"/api/v1/command/{id}", params=params, data=None)

    def delete_command_id(self, id: int) -> Any:
        """Delete command id."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/command/{id}", params=params, data=None
        )

    def post_command(self, data: dict) -> Any:
        """Add a new command."""
        params: dict[str, Any] = {}
        return self._request("POST", "/api/v1/command", params=params, data=data)

    def get_command(self) -> Any:
        """Get command."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/command", params=params, data=None)

    def get_customfilter_id(self, id: int) -> Any:
        """Get specific customfilter."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/customfilter/{id}", params=params, data=None
        )

    def put_customfilter_id(self, id: str, data: dict) -> Any:
        """Update customfilter id."""
        params: dict[str, Any] = {}
        return self._request(
            "PUT", f"/api/v1/customfilter/{id}", params=params, data=data
        )

    def delete_customfilter_id(self, id: int) -> Any:
        """Delete customfilter id."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/customfilter/{id}", params=params, data=None
        )

    def get_customfilter(self) -> Any:
        """Get customfilter."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/customfilter", params=params, data=None)

    def post_customfilter(self, data: dict) -> Any:
        """Add a new customfilter."""
        params: dict[str, Any] = {}
        return self._request("POST", "/api/v1/customfilter", params=params, data=data)

    def put_config_development_id(self, id: str, data: dict) -> Any:
        """Update config development id."""
        params: dict[str, Any] = {}
        return self._request(
            "PUT", f"/api/v1/config/development/{id}", params=params, data=data
        )

    def get_config_development_id(self, id: int) -> Any:
        """Get specific config development."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/config/development/{id}", params=params, data=None
        )

    def get_config_development(self) -> Any:
        """Get config development."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/config/development", params=params, data=None
        )

    def get_downloadclient_id(self, id: int) -> Any:
        """Get specific downloadclient."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/downloadclient/{id}", params=params, data=None
        )

    def put_downloadclient_id(
        self, id: str, data: dict, forceSave: bool | None = None
    ) -> Any:
        """Update downloadclient id."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request(
            "PUT", f"/api/v1/downloadclient/{id}", params=params, data=data
        )

    def delete_downloadclient_id(self, id: int) -> Any:
        """Delete downloadclient id."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/downloadclient/{id}", params=params, data=None
        )

    def get_downloadclient(self) -> Any:
        """Get downloadclient."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/downloadclient", params=params, data=None)

    def post_downloadclient(self, data: dict, forceSave: bool | None = None) -> Any:
        """Add a new downloadclient."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request("POST", "/api/v1/downloadclient", params=params, data=data)

    def put_downloadclient_bulk(self, data: dict) -> Any:
        """Update downloadclient bulk."""
        params: dict[str, Any] = {}
        return self._request(
            "PUT", "/api/v1/downloadclient/bulk", params=params, data=data
        )

    def delete_downloadclient_bulk(self, data: dict) -> Any:
        """Delete downloadclient bulk."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", "/api/v1/downloadclient/bulk", params=params, data=data
        )

    def get_downloadclient_schema(self) -> Any:
        """Get downloadclient schema."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/downloadclient/schema", params=params, data=None
        )

    def post_downloadclient_test(
        self, data: dict, forceTest: bool | None = None
    ) -> Any:
        """Test downloadclient."""
        params: dict[str, Any] = {}
        if forceTest is not None:
            params["forceTest"] = forceTest
        return self._request(
            "POST", "/api/v1/downloadclient/test", params=params, data=data
        )

    def post_downloadclient_testall(self) -> Any:
        """Add a new downloadclient testall."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", "/api/v1/downloadclient/testall", params=params, data=None
        )

    def post_downloadclient_action_name(self, name: str, data: dict) -> Any:
        """Add a new downloadclient action name."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", f"/api/v1/downloadclient/action/{name}", params=params, data=data
        )

    def get_config_downloadclient_id(self, id: int) -> Any:
        """Get specific config downloadclient."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/config/downloadclient/{id}", params=params, data=None
        )

    def put_config_downloadclient_id(self, id: str, data: dict) -> Any:
        """Update config downloadclient id."""
        params: dict[str, Any] = {}
        return self._request(
            "PUT", f"/api/v1/config/downloadclient/{id}", params=params, data=data
        )

    def get_config_downloadclient(self) -> Any:
        """Get config downloadclient."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/config/downloadclient", params=params, data=None
        )

    def get_filesystem(
        self,
        path: str | None = None,
        includeFiles: bool | None = None,
        allowFoldersWithoutTrailingSlashes: bool | None = None,
    ) -> Any:
        """Get filesystem."""
        params: dict[str, Any] = {}
        if path is not None:
            params["path"] = path
        if includeFiles is not None:
            params["includeFiles"] = includeFiles
        if allowFoldersWithoutTrailingSlashes is not None:
            params["allowFoldersWithoutTrailingSlashes"] = (
                allowFoldersWithoutTrailingSlashes
            )
        return self._request("GET", "/api/v1/filesystem", params=params, data=None)

    def get_filesystem_type(self, path: str | None = None) -> Any:
        """Get filesystem type."""
        params: dict[str, Any] = {}
        if path is not None:
            params["path"] = path
        return self._request("GET", "/api/v1/filesystem/type", params=params, data=None)

    def get_health(self) -> Any:
        """Get health."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/health", params=params, data=None)

    def get_history(
        self,
        page: int | None = None,
        pageSize: int | None = None,
        sortKey: str | None = None,
        sortDirection: str | None = None,
        eventType: list | None = None,
        successful: bool | None = None,
        downloadId: str | None = None,
        indexerIds: list | None = None,
    ) -> Any:
        """Get history."""
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if pageSize is not None:
            params["pageSize"] = pageSize
        if sortKey is not None:
            params["sortKey"] = sortKey
        if sortDirection is not None:
            params["sortDirection"] = sortDirection
        if eventType is not None:
            params["eventType"] = eventType
        if successful is not None:
            params["successful"] = successful
        if downloadId is not None:
            params["downloadId"] = downloadId
        if indexerIds is not None:
            params["indexerIds"] = indexerIds
        return self._request("GET", "/api/v1/history", params=params, data=None)

    def get_history_since(
        self, date: str | None = None, eventType: str | None = None
    ) -> Any:
        """Get history since."""
        params: dict[str, Any] = {}
        if date is not None:
            params["date"] = date
        if eventType is not None:
            params["eventType"] = eventType
        return self._request("GET", "/api/v1/history/since", params=params, data=None)

    def get_history_indexer(
        self,
        indexerId: int | None = None,
        eventType: str | None = None,
        limit: int | None = None,
    ) -> Any:
        """Get history indexer."""
        params: dict[str, Any] = {}
        if indexerId is not None:
            params["indexerId"] = indexerId
        if eventType is not None:
            params["eventType"] = eventType
        if limit is not None:
            params["limit"] = limit
        return self._request("GET", "/api/v1/history/indexer", params=params, data=None)

    def get_history_by_title(
        self, title: str, media: str = "movie", pageSize: int | None = None
    ) -> Any:
        """Get the last searched indexer for a title.

        Radarr and Sonarr keep no per-title search log and Prowlarr history is
        keyed by query, so the title is resolved against the library of the
        matching app and the history record whose query names it is returned.
        """
        from arr_mcp.auth import get_radarr_client, get_sonarr_client

        if media not in ("movie", "series"):
            raise ValueError("media must be 'movie' or 'series'")
        wanted = title.strip().casefold()
        library = (
            get_radarr_client().get_movie()
            if media == "movie"
            else get_sonarr_client().get_series()
        )
        titles = {wanted}
        for item in library if isinstance(library, list) else []:
            names = [item.get("title"), item.get("originalTitle")]
            names += [a.get("title") for a in item.get("alternateTitles") or []]
            lowered = {str(n).strip().casefold() for n in names if n}
            if wanted in lowered:
                titles |= lowered
        page = self.get_history(
            page=1,
            pageSize=pageSize or 250,
            sortKey="date",
            sortDirection="descending",
        )
        records = page.get("records", []) if isinstance(page, dict) else page
        for record in records or []:
            data = record.get("data") or {}
            query = str(data.get("query") or "").strip().casefold()
            if query and any(t in query for t in titles):
                return {
                    "title": title,
                    "media": media,
                    "indexerId": record.get("indexerId"),
                    "date": record.get("date"),
                    "query": data.get("query"),
                    "eventType": record.get("eventType"),
                }
        return {
            "title": title,
            "media": media,
            "indexerId": None,
            "date": None,
            "query": None,
            "eventType": None,
        }

    def get_config_host_id(self, id: int) -> Any:
        """Get specific config host."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/config/host/{id}", params=params, data=None
        )

    def put_config_host_id(self, id: str, data: dict) -> Any:
        """Update config host id."""
        params: dict[str, Any] = {}
        return self._request(
            "PUT", f"/api/v1/config/host/{id}", params=params, data=data
        )

    def get_config_host(self) -> Any:
        """Get config host."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/config/host", params=params, data=None)

    def get_indexer_id(self, id: int) -> Any:
        """Get specific indexer."""
        params: dict[str, Any] = {}
        return self._request("GET", f"/api/v1/indexer/{id}", params=params, data=None)

    def put_indexer_id(self, id: str, data: dict, forceSave: bool | None = None) -> Any:
        """Update indexer id."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request("PUT", f"/api/v1/indexer/{id}", params=params, data=data)

    def delete_indexer_id(self, id: int) -> Any:
        """Delete indexer id."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/indexer/{id}", params=params, data=None
        )

    def get_indexer(self) -> Any:
        """Get indexer."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/indexer", params=params, data=None)

    def post_indexer(self, data: dict, forceSave: bool | None = None) -> Any:
        """Add a new indexer."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request("POST", "/api/v1/indexer", params=params, data=data)

    def put_indexer_bulk(self, data: dict) -> Any:
        """Update indexer bulk."""
        params: dict[str, Any] = {}
        return self._request("PUT", "/api/v1/indexer/bulk", params=params, data=data)

    def delete_indexer_bulk(self, data: dict) -> Any:
        """Delete indexer bulk."""
        params: dict[str, Any] = {}
        return self._request("DELETE", "/api/v1/indexer/bulk", params=params, data=data)

    def get_indexer_schema(self) -> Any:
        """Get indexer schema."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/indexer/schema", params=params, data=None)

    def post_indexer_test(self, data: dict, forceTest: bool | None = None) -> Any:
        """Test indexer."""
        params: dict[str, Any] = {}
        if forceTest is not None:
            params["forceTest"] = forceTest
        return self._request("POST", "/api/v1/indexer/test", params=params, data=data)

    def post_indexer_testall(self) -> Any:
        """Add a new indexer testall."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", "/api/v1/indexer/testall", params=params, data=None
        )

    def post_indexer_action_name(self, name: str, data: dict) -> Any:
        """Add a new indexer action name."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", f"/api/v1/indexer/action/{name}", params=params, data=data
        )

    def get_indexer_categories(self) -> Any:
        """Get indexer categories."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/indexer/categories", params=params, data=None
        )

    def get_indexerproxy_id(self, id: int) -> Any:
        """Get specific indexerproxy."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/indexerproxy/{id}", params=params, data=None
        )

    def put_indexerproxy_id(
        self, id: str, data: dict, forceSave: bool | None = None
    ) -> Any:
        """Update indexerproxy id."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request(
            "PUT", f"/api/v1/indexerproxy/{id}", params=params, data=data
        )

    def delete_indexerproxy_id(self, id: int) -> Any:
        """Delete indexerproxy id."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/indexerproxy/{id}", params=params, data=None
        )

    def get_indexerproxy(self) -> Any:
        """Get indexerproxy."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/indexerproxy", params=params, data=None)

    def post_indexerproxy(self, data: dict, forceSave: bool | None = None) -> Any:
        """Add a new indexerproxy."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request("POST", "/api/v1/indexerproxy", params=params, data=data)

    def get_indexerproxy_schema(self) -> Any:
        """Get indexerproxy schema."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/indexerproxy/schema", params=params, data=None
        )

    def post_indexerproxy_test(self, data: dict, forceTest: bool | None = None) -> Any:
        """Test indexerproxy."""
        params: dict[str, Any] = {}
        if forceTest is not None:
            params["forceTest"] = forceTest
        return self._request(
            "POST", "/api/v1/indexerproxy/test", params=params, data=data
        )

    def post_indexerproxy_testall(self) -> Any:
        """Add a new indexerproxy testall."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", "/api/v1/indexerproxy/testall", params=params, data=None
        )

    def post_indexerproxy_action_name(self, name: str, data: dict) -> Any:
        """Add a new indexerproxy action name."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", f"/api/v1/indexerproxy/action/{name}", params=params, data=data
        )

    def get_indexerstats(
        self,
        startDate: str | None = None,
        endDate: str | None = None,
        indexers: str | None = None,
        protocols: str | None = None,
        tags: str | None = None,
    ) -> Any:
        """Get indexerstats."""
        params: dict[str, Any] = {}
        if startDate is not None:
            params["startDate"] = startDate
        if endDate is not None:
            params["endDate"] = endDate
        if indexers is not None:
            params["indexers"] = indexers
        if protocols is not None:
            params["protocols"] = protocols
        if tags is not None:
            params["tags"] = tags
        return self._request("GET", "/api/v1/indexerstats", params=params, data=None)

    def get_indexerstatus(self) -> Any:
        """Get indexerstatus."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/indexerstatus", params=params, data=None)

    def get_localization(self) -> Any:
        """Get localization."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/localization", params=params, data=None)

    def get_localization_options(self) -> Any:
        """Get localization options."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/localization/options", params=params, data=None
        )

    def get_log(
        self,
        page: int | None = None,
        pageSize: int | None = None,
        sortKey: str | None = None,
        sortDirection: str | None = None,
        level: str | None = None,
    ) -> Any:
        """Get log."""
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if pageSize is not None:
            params["pageSize"] = pageSize
        if sortKey is not None:
            params["sortKey"] = sortKey
        if sortDirection is not None:
            params["sortDirection"] = sortDirection
        if level is not None:
            params["level"] = level
        return self._request("GET", "/api/v1/log", params=params, data=None)

    def get_log_file(self) -> Any:
        """Get log file."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/log/file", params=params, data=None)

    def get_log_file_filename(self, filename: str) -> Any:
        """Get log file filename."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/log/file/{filename}", params=params, data=None
        )

    def get_indexer_id_newznab(
        self,
        id: int,
        t: str | None = None,
        q: str | None = None,
        cat: str | None = None,
        imdbid: str | None = None,
        tmdbid: int | None = None,
        extended: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        minage: int | None = None,
        maxage: int | None = None,
        minsize: int | None = None,
        maxsize: int | None = None,
        rid: int | None = None,
        tvmazeid: int | None = None,
        traktid: int | None = None,
        tvdbid: int | None = None,
        doubanid: int | None = None,
        season: int | None = None,
        ep: str | None = None,
        album: str | None = None,
        artist: str | None = None,
        label: str | None = None,
        track: str | None = None,
        year: int | None = None,
        genre: str | None = None,
        author: str | None = None,
        title: str | None = None,
        publisher: str | None = None,
        configured: str | None = None,
        source: str | None = None,
        host: str | None = None,
        server: str | None = None,
    ) -> Any:
        """Get specific indexer newznab."""
        params: dict[str, Any] = {}
        if t is not None:
            params["t"] = t
        if q is not None:
            params["q"] = q
        if cat is not None:
            params["cat"] = cat
        if imdbid is not None:
            params["imdbid"] = imdbid
        if tmdbid is not None:
            params["tmdbid"] = tmdbid
        if extended is not None:
            params["extended"] = extended
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        if minage is not None:
            params["minage"] = minage
        if maxage is not None:
            params["maxage"] = maxage
        if minsize is not None:
            params["minsize"] = minsize
        if maxsize is not None:
            params["maxsize"] = maxsize
        if rid is not None:
            params["rid"] = rid
        if tvmazeid is not None:
            params["tvmazeid"] = tvmazeid
        if traktid is not None:
            params["traktid"] = traktid
        if tvdbid is not None:
            params["tvdbid"] = tvdbid
        if doubanid is not None:
            params["doubanid"] = doubanid
        if season is not None:
            params["season"] = season
        if ep is not None:
            params["ep"] = ep
        if album is not None:
            params["album"] = album
        if artist is not None:
            params["artist"] = artist
        if label is not None:
            params["label"] = label
        if track is not None:
            params["track"] = track
        if year is not None:
            params["year"] = year
        if genre is not None:
            params["genre"] = genre
        if author is not None:
            params["author"] = author
        if title is not None:
            params["title"] = title
        if publisher is not None:
            params["publisher"] = publisher
        if configured is not None:
            params["configured"] = configured
        if source is not None:
            params["source"] = source
        if host is not None:
            params["host"] = host
        if server is not None:
            params["server"] = server
        return self._request(
            "GET", f"/api/v1/indexer/{id}/newznab", params=params, data=None
        )

    def get_id_api(
        self,
        id: int,
        t: str | None = None,
        q: str | None = None,
        cat: str | None = None,
        imdbid: str | None = None,
        tmdbid: int | None = None,
        extended: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        minage: int | None = None,
        maxage: int | None = None,
        minsize: int | None = None,
        maxsize: int | None = None,
        rid: int | None = None,
        tvmazeid: int | None = None,
        traktid: int | None = None,
        tvdbid: int | None = None,
        doubanid: int | None = None,
        season: int | None = None,
        ep: str | None = None,
        album: str | None = None,
        artist: str | None = None,
        label: str | None = None,
        track: str | None = None,
        year: int | None = None,
        genre: str | None = None,
        author: str | None = None,
        title: str | None = None,
        publisher: str | None = None,
        configured: str | None = None,
        source: str | None = None,
        host: str | None = None,
        server: str | None = None,
    ) -> Any:
        """Get results for a specific indexer endpoint in Newznab format."""
        params: dict[str, Any] = {}
        if t is not None:
            params["t"] = t
        if q is not None:
            params["q"] = q
        if cat is not None:
            params["cat"] = cat
        if imdbid is not None:
            params["imdbid"] = imdbid
        if tmdbid is not None:
            params["tmdbid"] = tmdbid
        if extended is not None:
            params["extended"] = extended
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        if minage is not None:
            params["minage"] = minage
        if maxage is not None:
            params["maxage"] = maxage
        if minsize is not None:
            params["minsize"] = minsize
        if maxsize is not None:
            params["maxsize"] = maxsize
        if rid is not None:
            params["rid"] = rid
        if tvmazeid is not None:
            params["tvmazeid"] = tvmazeid
        if traktid is not None:
            params["traktid"] = traktid
        if tvdbid is not None:
            params["tvdbid"] = tvdbid
        if doubanid is not None:
            params["doubanid"] = doubanid
        if season is not None:
            params["season"] = season
        if ep is not None:
            params["ep"] = ep
        if album is not None:
            params["album"] = album
        if artist is not None:
            params["artist"] = artist
        if label is not None:
            params["label"] = label
        if track is not None:
            params["track"] = track
        if year is not None:
            params["year"] = year
        if genre is not None:
            params["genre"] = genre
        if author is not None:
            params["author"] = author
        if title is not None:
            params["title"] = title
        if publisher is not None:
            params["publisher"] = publisher
        if configured is not None:
            params["configured"] = configured
        if source is not None:
            params["source"] = source
        if host is not None:
            params["host"] = host
        if server is not None:
            params["server"] = server
        return self._request("GET", f"/{id}/api", params=params, data=None)

    def get_indexer_id_download(
        self, id: int, link: str | None = None, file: str | None = None
    ) -> Any:
        """Download a release from a specific indexer."""
        params: dict[str, Any] = {}
        if link is not None:
            params["link"] = link
        if file is not None:
            params["file"] = file
        return self._request(
            "GET", f"/api/v1/indexer/{id}/download", params=params, data=None
        )

    def get_id_download(
        self, id: int, link: str | None = None, file: str | None = None
    ) -> Any:
        """Get specific id download."""
        params: dict[str, Any] = {}
        if link is not None:
            params["link"] = link
        if file is not None:
            params["file"] = file
        return self._request("GET", f"/{id}/download", params=params, data=None)

    def get_notification_id(self, id: int) -> Any:
        """Get specific notification."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/notification/{id}", params=params, data=None
        )

    def put_notification_id(
        self, id: str, data: dict, forceSave: bool | None = None
    ) -> Any:
        """Update notification id."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request(
            "PUT", f"/api/v1/notification/{id}", params=params, data=data
        )

    def delete_notification_id(self, id: int) -> Any:
        """Delete notification id."""
        params: dict[str, Any] = {}
        return self._request(
            "DELETE", f"/api/v1/notification/{id}", params=params, data=None
        )

    def get_notification(self) -> Any:
        """Get all configured notifications."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/notification", params=params, data=None)

    def post_notification(self, data: dict, forceSave: bool | None = None) -> Any:
        """Add a new notification."""
        params: dict[str, Any] = {}
        if forceSave is not None:
            params["forceSave"] = forceSave
        return self._request("POST", "/api/v1/notification", params=params, data=data)

    def get_notification_schema(self) -> Any:
        """Get notification schema."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/notification/schema", params=params, data=None
        )

    def post_notification_test(self, data: dict, forceTest: bool | None = None) -> Any:
        """Test notification."""
        params: dict[str, Any] = {}
        if forceTest is not None:
            params["forceTest"] = forceTest
        return self._request(
            "POST", "/api/v1/notification/test", params=params, data=data
        )

    def post_notification_testall(self) -> Any:
        """Add a new notification testall."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", "/api/v1/notification/testall", params=params, data=None
        )

    def post_notification_action_name(self, name: str, data: dict) -> Any:
        """Add a new notification action name."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", f"/api/v1/notification/action/{name}", params=params, data=data
        )

    def get_ping(self) -> Any:
        """Ping the Prowlarr API to check connectivity."""
        params: dict[str, Any] = {}
        return self._request("GET", "/ping", params=params, data=None)

    def post_search(self, data: dict) -> Any:
        """Perform a bulk search across multiple indexers."""
        params: dict[str, Any] = {}
        return self._request("POST", "/api/v1/search", params=params, data=data)

    def get_search(
        self,
        query: str | None = None,
        type: str | None = None,
        indexerIds: list | None = None,
        categories: list | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> Any:
        """Get search."""
        params: dict[str, Any] = {}
        if query is not None:
            params["query"] = query
        if type is not None:
            params["type"] = type
        if indexerIds is not None:
            params["indexerIds"] = indexerIds
        if categories is not None:
            params["categories"] = categories
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        return self._request("GET", "/api/v1/search", params=params, data=None)

    def post_search_bulk(self, data: dict) -> Any:
        """Add a new search bulk."""
        params: dict[str, Any] = {}
        return self._request("POST", "/api/v1/search/bulk", params=params, data=data)

    def get_content_path(self, path: str) -> Any:
        """Get content path."""
        params: dict[str, Any] = {}
        return self._request("GET", f"/content/{path}", params=params, data=None)

    def get_(self, path: str) -> Any:
        """Get ."""
        params: dict[str, Any] = {}
        return self._request("GET", "/", params=params, data=None)

    def get_path(self, path: str) -> Any:
        """Get path."""
        params: dict[str, Any] = {}
        return self._request("GET", f"/{path}", params=params, data=None)

    def get_system_status(self) -> Any:
        """Get system status."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/system/status", params=params, data=None)

    def get_system_routes(self) -> Any:
        """Get system routes."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/system/routes", params=params, data=None)

    def get_system_routes_duplicate(self) -> Any:
        """Get system routes duplicate."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", "/api/v1/system/routes/duplicate", params=params, data=None
        )

    def post_system_shutdown(self) -> Any:
        """Add a new system shutdown."""
        params: dict[str, Any] = {}
        return self._request(
            "POST", "/api/v1/system/shutdown", params=params, data=None
        )

    def post_system_restart(self) -> Any:
        """Add a new system restart."""
        params: dict[str, Any] = {}
        return self._request("POST", "/api/v1/system/restart", params=params, data=None)

    def get_tag_id(self, id: int) -> Any:
        """Get specific tag."""
        params: dict[str, Any] = {}
        return self._request("GET", f"/api/v1/tag/{id}", params=params, data=None)

    def put_tag_id(self, id: str, data: dict) -> Any:
        """Update tag id."""
        params: dict[str, Any] = {}
        return self._request("PUT", f"/api/v1/tag/{id}", params=params, data=data)

    def delete_tag_id(self, id: int) -> Any:
        """Delete tag id."""
        params: dict[str, Any] = {}
        return self._request("DELETE", f"/api/v1/tag/{id}", params=params, data=None)

    def get_tag(self) -> Any:
        """Get tag."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/tag", params=params, data=None)

    def post_tag(self, data: dict) -> Any:
        """Add a new tag."""
        params: dict[str, Any] = {}
        return self._request("POST", "/api/v1/tag", params=params, data=data)

    def get_tag_detail_id(self, id: int) -> Any:
        """Get specific tag detail."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/tag/detail/{id}", params=params, data=None
        )

    def get_tag_detail(self) -> Any:
        """Get tag detail."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/tag/detail", params=params, data=None)

    def get_system_task(self) -> Any:
        """Get system task."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/system/task", params=params, data=None)

    def get_system_task_id(self, id: int) -> Any:
        """Get specific system task."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/system/task/{id}", params=params, data=None
        )

    def put_config_ui_id(self, id: str, data: dict) -> Any:
        """Update config ui id."""
        params: dict[str, Any] = {}
        return self._request("PUT", f"/api/v1/config/ui/{id}", params=params, data=data)

    def get_config_ui_id(self, id: int) -> Any:
        """Get specific config ui."""
        params: dict[str, Any] = {}
        return self._request("GET", f"/api/v1/config/ui/{id}", params=params, data=None)

    def get_config_ui(self) -> Any:
        """Get config ui."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/config/ui", params=params, data=None)

    def get_update(self) -> Any:
        """Get update."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/update", params=params, data=None)

    def get_log_file_update(self) -> Any:
        """Get log file update."""
        params: dict[str, Any] = {}
        return self._request("GET", "/api/v1/log/file/update", params=params, data=None)

    def get_log_file_update_filename(self, filename: str) -> Any:
        """Get log file update filename."""
        params: dict[str, Any] = {}
        return self._request(
            "GET", f"/api/v1/log/file/update/{filename}", params=params, data=None
        )

    def search(self, query: str) -> list[dict]:
        """
        Search for indexers using the search endpoint.
        """
        return self.get_search(query=query)
