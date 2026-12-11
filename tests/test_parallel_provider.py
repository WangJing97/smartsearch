import json

import httpx
import pytest

from smart_search import service, ui_api


@pytest.fixture
def mock_parallel(monkeypatch):
    original_client = httpx.AsyncClient

    def setup(response):
        requests = []

        def send(request):
            assert request.method == "POST"
            assert str(request.url) == "https://api.parallel.ai/v1/search"
            requests.append(request)
            return response

        def client(**kwargs):
            return original_client(transport=httpx.MockTransport(send), **kwargs)

        monkeypatch.setattr(httpx, "AsyncClient", client)
        return requests

    return setup


@pytest.mark.asyncio
async def test_parallel_is_a_standalone_search_channel(monkeypatch, mock_parallel):
    requests = mock_parallel(httpx.Response(200, json={"results": [{
        "url": "https://example.org/article",
        "title": "Example article",
        "publish_date": "2026-11-30",
        "excerpts": ["First excerpt.", "Second excerpt."],
    }]}))
    monkeypatch.setenv("SMART_SEARCH_INTENT_ROUTER", "rules")
    monkeypatch.setenv("SMART_SEARCH_MINIMUM_PROFILE", "standard")
    monkeypatch.setenv("PARALLEL_API_KEY", "parallel-search-test-key")

    state = ui_api.state()
    assert state["capability_status"]["web_search"]["configured"] == ["parallel"]
    assert "parallel" not in state["capability_status"]["web_fetch"]["configured"]
    assert state["probe_kinds"]["parallel"] == "live"
    assert "parallel-search-test-key" not in json.dumps(state)

    result = await service.search("example article")

    assert result["ok"], result
    assert result["provider"] == "parallel"
    assert result["sources"][0]["url"] == "https://example.org/article"
    assert result["sources"][0]["published_date"] == "2026-11-30"
    assert "First excerpt." in result["content"]
    assert "Second excerpt." in result["content"]
    request, = requests
    assert request.headers["x-api-key"] == "parallel-search-test-key"
    body = json.loads(request.content)
    assert body["search_queries"] == ["example article"]
    assert body["advanced_settings"]["max_results"] > 0


@pytest.mark.asyncio
@pytest.mark.parametrize(("response", "expected_status"), [
    (httpx.Response(200, json={"results": []}), "ok"),
    (httpx.Response(200, json={"unexpected": []}), "parse_error"),
    (httpx.Response(401, json={"message": "Rejected parallel-draft-test-key"}), "auth_error"),
])
async def test_parallel_draft_probe(mock_parallel, response, expected_status):
    requests = mock_parallel(response)

    result = await service.test_provider_connection(
        "parallel", overrides={"PARALLEL_API_KEY": "parallel-draft-test-key"},
    )

    assert result["status"] == expected_status
    assert "parallel-draft-test-key" not in json.dumps(result)
    assert not service.config.parallel_api_key
    request, = requests
    assert request.headers["x-api-key"] == "parallel-draft-test-key"
    assert json.loads(request.content)["advanced_settings"] == {"max_results": 1}
