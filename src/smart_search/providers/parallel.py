"""Parallel Web Search API adapter."""

import json

import httpx

from ..i18n import source_message
from ..provider_errors import ProviderCallError, provider_call_error


SEARCH_URL = "https://api.parallel.ai/v1/search"


async def search(
    query: str, max_results: int, *, api_key: str, timeout: float, verify: bool,
) -> list[dict[str, str]]:
    try:
        async with httpx.AsyncClient(timeout=timeout, verify=verify) as client:
            response = await client.post(
                SEARCH_URL,
                headers={"x-api-key": api_key},
                json={
                    "search_queries": [query],
                    "advanced_settings": {"max_results": max_results},
                },
            )
            response.raise_for_status()
            payload = response.json()
    except (httpx.HTTPError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise provider_call_error(exc, additional_secrets=(api_key,)) from exc

    results = payload.get("results") if isinstance(payload, dict) else None
    if not isinstance(results, list):
        raise ProviderCallError("parse_error", source_message('Parallel Web Search response is missing a results array'))

    sources = []
    for item in results:
        if not isinstance(item, dict):
            raise ProviderCallError("parse_error", source_message('Parallel Web Search result is not an object'))
        url, excerpts = item.get("url"), item.get("excerpts")
        if not isinstance(url, str) or not url.strip():
            raise ProviderCallError("parse_error", source_message('Parallel Web Search result is missing a URL'))
        if not isinstance(excerpts, list) or not all(isinstance(excerpt, str) for excerpt in excerpts):
            raise ProviderCallError("parse_error", source_message('Parallel Web Search result has invalid excerpts'))
        sources.append({
            "url": url,
            "title": item.get("title") or "",
            "content": "\n\n".join(excerpts),
            "published_date": item.get("publish_date") or "",
        })
    return sources
