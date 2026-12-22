# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [3.1.6] - 2026-12-22

### Fixed
- The wheel holds only the `arr_mcp` package. 3.1.5 was tagged but never published, because its wheel also installed the folders `scripts` and `tests`; 3.1.6 carries its changes.

## [3.1.5] - 2026-12-22

### Fixed
- `seerr_put_override_rule_rule_id` sent no fields, and the server empties every field it does not receive, so each update emptied the rule. It now takes the fields, reads the rule first and keeps what is not given; `clear` empties fields (CONN-ARR-MCP-SUITE-R019).
- `seerr_post_override_rule` takes the fields of the rule. Before, it created an empty one.

## [3.1.4] - 2026-12-03

### Changed
- Every arr client is tested to build from the resolved TLS profile.

## [3.1.3] - 2026-12-03

### Added
- `prowlarr_get_history_by_title`: the last searched indexer for a movie or series title, joining Prowlarr history to the Radarr or Sonarr library.

## [3.1.2] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [3.1.1] - 2026-11-06

### Added
- Surface contracts: a tool-use contract step for every tool, links, data locations, roles, and agent definitions for the operator and the five business-role prompts (scion-sdk 0.9.0).

### Changed
- Tools that routed several operations through an `action` argument are one typed tool per action: `bazarr_patch_movies_*`, `bazarr_patch_series_*`, `bazarr_patch_subtitles_*`, `bazarr_post_providers_reset`, `bazarr_post_system_restart`/`_shutdown`, `bazarr_post_system_jobs_*`. `bazarr_get_history_stats` filters by `action_type`.

### Security
- `bazarr_get_system_settings` masks every API key, password, token, cookie and encryption key as `<set>`; 3.1.0 returned them in plain text.

## [3.1.0] - 2026-11-06

### Added
- Bazarr's settings, notification-test and restart operations, which Bazarr hides from its API description: `bazarr_get_system_settings`, `bazarr_post_system_settings`, `bazarr_patch_system_notifications`, `bazarr_post_system` (1,379 tools).
- Six tool-use contracts proven on the live suite: connect Bazarr to Sonarr and Radarr, enable free subtitle providers and the default language profile, repair an unavailable download client, provision the Chaptarr book library, replace a dead Prowlarr indexer, and route Seerr requests by quality (28 contracts).

### Changed
- A failed call raises `API error: HTTP <status>: <reason>` with the app's own validation or error message instead of the status alone.
- Calls wait up to 300 seconds, so indexer tests, FlareSolverr challenges and subtitle searches no longer report `Upstream timed out`.
- The credential guardrail allows a connection or credential change only in an approval-required contract step, with keys read from the credential store.

## [3.0.0] - 2026-11-06

### Changed
- Every upstream API operation of Radarr, Sonarr, Lidarr, Chaptarr, Prowlarr, Bazarr and Seerr is one typed tool (1,369 operations, 1,375 tools). The Bazarr client (84 operations, from the live API description) and the Seerr client (217 operations) are rewritten; their tool names follow the upstream operations.
- Knowledge-graph ingest emits the medulla core classes `Film`, `Series`, `MediaIndexer` and `QualityProfile`; the ingest presets name the typed tools.
- Require `scion-sdk>=0.8.2,<0.9`.

### Removed
- The `<app>_action` tools and the `<app>_request` raw-request tools.

### Fixed
- An HTML answer (a wrong route or a refused key) raises `NOT_AN_API_RESPONSE` instead of returning `status: success`. Fifteen Bazarr operations called routes Bazarr does not serve.
- Sonarr `GET /api/v3/rename/bulk` is served.

### Added
- Skills with task workflows for every app, the download queue and suite operations; agent-definition prompts for the operator and five roles; an ontology of apps, instances, libraries, data locations, routing, federation and 22 tool-use contracts, rolled up to medulla core.

## [2.3.8] - 2026-10-30

### Changed
- Require `scion-sdk>=0.6.4,<0.7.0`; `uv.lock` relocked.

## [2.3.5] - 2026-10-24

### Changed
- Central connector migration: requires `agent-connector-sdk>=0.5.4`; server bootstrap, version, containers, ontology artifacts, security scaffold and pre-commit config are provided centrally.

## [Unreleased]

## [0.15.0] - 2026-05-22

### Added
- Consolidated testing suite `conftest.py` with standard reusable fixtures for requests mocking and environment safety.
- Complete documentation of all 27 environment variables in `.env.example` and `README.md`.
- Inline concept markers (`CONCEPT:ECO-4.1`, `CONCEPT:OS-5.4`, `CONCEPT:OS-5.1`) to codebase functions and test docstrings for improved concept traceability.
- Top-level `Usage & Quick Start` guide with copy-pasteable execution examples in `README.md`.

### Fixed
- Fixed 2 broken internal references (`docs/mcp.md`, `docs/agent.md`) in `README.md`.
- Achieved 100% pytest test suite pass rate and 100% code coverage.

## [0.2.55] - 2026-04-29

### Added
- Initial release
