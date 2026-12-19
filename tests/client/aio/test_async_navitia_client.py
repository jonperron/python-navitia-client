import functools
import json
from pathlib import Path
from typing import Any

import httpx
import pytest

import navitia_client.client.aio.apis.api_base_client as aio_api_base_client
from navitia_client import AsyncNavitiaClient, NavitiaClient
from navitia_client.client import AsyncNavitiaClient as ClientPackageExport
from navitia_client.client.aio import AsyncNavitiaClient as AioPackageExport
from navitia_client.entities.request.coverage import CoverageRequest

TEST_DATA = Path(__file__).resolve().parents[2] / "test_data"


def client_properties(cls: type) -> list[str]:
    return [name for name, value in vars(cls).items() if isinstance(value, property)]


def test_async_navitia_client_is_exported_from_both_packages() -> None:
    assert ClientPackageExport is AsyncNavitiaClient
    assert AioPackageExport is AsyncNavitiaClient


def test_every_sync_client_has_an_async_twin_sharing_one_http_client() -> None:
    # Given
    sync_client = NavitiaClient(auth_token="foobar")
    async_client = AsyncNavitiaClient(auth_token="foobar")

    # Then
    assert "raw" in client_properties(AsyncNavitiaClient)
    assert client_properties(AsyncNavitiaClient) == client_properties(NavitiaClient)
    for name in client_properties(NavitiaClient):
        sync_type = type(getattr(sync_client, name))
        api_client = getattr(async_client, name)
        assert type(api_client).__name__ == f"Async{sync_type.__name__}", name
        assert type(api_client).__module__ == sync_type.__module__.replace(
            "navitia_client.client.", "navitia_client.client.aio.", 1
        ), name
        assert api_client.session is async_client.http_client, name
    assert isinstance(async_client.http_client, httpx.AsyncClient)


def test_http_client_is_not_in_repr_nor_equality() -> None:
    # Given
    client = AsyncNavitiaClient(auth_token="foobar")

    # Then
    assert client == AsyncNavitiaClient(auth_token="foobar")
    assert "http_client" not in repr(client)
    assert "foobar" not in repr(client)


@pytest.mark.asyncio
async def test_aclose_closes_the_http_client() -> None:
    # Given
    client = AsyncNavitiaClient(auth_token="foobar")

    # When
    await client.aclose()

    # Then
    assert client.http_client.is_closed


@pytest.mark.asyncio
async def test_async_context_manager_closes_the_http_client() -> None:
    # When
    async with AsyncNavitiaClient(auth_token="foobar") as client:
        # Then
        assert isinstance(client, AsyncNavitiaClient)
        assert not client.http_client.is_closed
    assert client.http_client.is_closed


@pytest.mark.asyncio
async def test_token_timeout_and_parsed_result_reach_the_wire(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Given: the real build_http_client, on a transport that records requests
    sent: list[httpx.Request] = []
    payload = json.loads((TEST_DATA / "coverage.json").read_text())

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json=payload)

    monkeypatch.setattr(
        aio_api_base_client,
        "AsyncClient",
        functools.partial(httpx.AsyncClient, transport=httpx.MockTransport(handler)),
    )

    # When
    async with AsyncNavitiaClient(auth_token="foobar", timeout=7) as client:
        response = await client.coverage.get_coverage_by_region_id(
            "sandbox", CoverageRequest()
        )
        raw_response = await client.raw.call_api("coverage/sandbox", {})

    # Then
    assert raw_response.json() == payload
    first, second = sent
    assert str(first.url) == (
        "https://api.navitia.io/v1/coverage/sandbox?count=10&start_page=0"
    )
    assert str(second.url) == "https://api.navitia.io/v1/coverage/sandbox/"
    for request in sent:
        assert request.headers["Authorization"] == "foobar"
        assert request.extensions["timeout"]["read"] == 7
    assert response.results[0].id == payload["regions"][0]["id"]


def _record_http_client_kwargs(
    monkeypatch: pytest.MonkeyPatch,
) -> list[dict[str, object]]:
    # Records what build_http_client passes, rather than reading httpx internals.
    calls: list[dict[str, object]] = []

    def record(**kwargs: Any) -> httpx.AsyncClient:
        calls.append(kwargs)
        return httpx.AsyncClient(**kwargs)

    monkeypatch.setattr(aio_api_base_client, "AsyncClient", record)
    return calls


def test_default_client_keeps_httpx_default_pool_limits(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Given
    calls = _record_http_client_kwargs(monkeypatch)

    # When
    client = AsyncNavitiaClient("foobar")

    # Then: no limits argument, so httpx applies its own defaults
    assert client.limits is None
    assert len(calls) == 1
    assert "limits" not in calls[0]


def test_limits_reach_the_shared_http_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Given
    calls = _record_http_client_kwargs(monkeypatch)
    limits = httpx.Limits(max_connections=5, max_keepalive_connections=2)

    # When
    client = AsyncNavitiaClient("foobar", "https://example.org/v1/", 7, limits)

    # Then
    assert client.base_navitia_url == "https://example.org/v1/"
    assert client.timeout == 7
    assert client.limits is limits
    assert len(calls) == 1
    assert calls[0]["limits"] is limits
    assert all(
        getattr(client, name).session is client.http_client
        for name in client_properties(AsyncNavitiaClient)
    )
