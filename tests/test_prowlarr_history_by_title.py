"""Prowlarr history joined to a library title (CONN-ARR-MCP-COMPETENCY-OPERATIONS)."""

import pytest

from arr_mcp.api.api_client_prowlarr import Api as ProwlarrApi



class _Radarr:
    def get_movie(self):
        return [{"title": "Heat", "originalTitle": "Heat", "alternateTitles": []}]


class _Sonarr:
    def get_series(self):
        return [{"title": "Andor", "alternateTitles": [{"title": "Star Wars Andor"}]}]


def _api(records):
    api = ProwlarrApi.__new__(ProwlarrApi)
    api.get_history = lambda **kwargs: {"records": records}
    return api


@pytest.fixture(autouse=True)
def _libraries(monkeypatch):
    import arr_mcp.auth as auth

    monkeypatch.setattr(auth, "get_radarr_client", lambda: _Radarr())
    monkeypatch.setattr(auth, "get_sonarr_client", lambda: _Sonarr())


@pytest.mark.spec("CONN-ARR-MCP-COMPETENCY-OPERATIONS-R001")
def test_history_by_title_returns_last_indexer():
    records = [
        {"indexerId": 7, "date": "2026-12-02", "eventType": 2, "data": {"query": "Heat 1995"}},
        {"indexerId": 3, "date": "2026-12-01", "eventType": 2, "data": {"query": "Heat"}},
        {"indexerId": 9, "date": "2026-12-03", "eventType": 2, "data": {"query": "Other"}},
    ]
    out = _api(records).get_history_by_title("heat", media="movie")
    assert out["indexerId"] == 7
    assert out["date"] == "2026-12-02"
    assert out["query"] == "Heat 1995"


@pytest.mark.spec("CONN-ARR-MCP-COMPETENCY-OPERATIONS-R001")
def test_history_by_title_matches_series_alternate_titles():
    records = [{"indexerId": 4, "date": "d", "eventType": 2, "data": {"query": "star wars andor s01"}}]
    assert _api(records).get_history_by_title("Andor", media="series")["indexerId"] == 4


@pytest.mark.spec("CONN-ARR-MCP-COMPETENCY-OPERATIONS-R001")
def test_history_by_title_without_a_match_is_empty_and_bad_media_refused():
    assert _api([]).get_history_by_title("Nothing")["indexerId"] is None
    with pytest.raises(ValueError):
        _api([]).get_history_by_title("Heat", media="book")
