# CONN-ARR-MCP-COMPETENCY-OPERATIONS — Requirements

Governing spec: [spec.md](spec.md).

Each row is one requirement. A row names the file it touches and the test that proves it. The generator sets each row's state in `status.json`.

| ID | Requirement | Acceptance |
|---|---|---|
| `CONN-ARR-MCP-COMPETENCY-OPERATIONS-R001` | The connector must serve a `prowlarr_action` history-by-title projection that returns the last searched indexer for a title. Radarr and Sonarr keep no per-title search log, and Prowlarr history is keyed by query, so the projection joins them by title. Proving test: `tests/test_prowlarr_history_by_title.py`. Caller chain: the typed `prowlarr_get_history_by_title` MCP tool -> `ProwlarrApi.get_history_by_title` (`arr_mcp/api/api_client_prowlarr.py`), beside `get_history_indexer`. Shape: one `ProwlarrApi` method that reads `get_history` and joins records to the Radarr `get_movie` or Sonarr `get_series` title; it is served as one typed tool and declared in the `prowlarr-manage-history` contract. | The operation returns the documented fields. Test: `tests/test_prowlarr_history_by_title.py::test_history_by_title_returns_last_indexer`. |
