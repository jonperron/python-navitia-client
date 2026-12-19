"""Redirects through the clients' default httpx client (build_http_client).

httpx (_redirect_headers, checked on 0.29.0) keeps Authorization on a
same-origin redirect and on an http->https upgrade of the same host, and drops
it on any other change of scheme, host or port: a cross-host redirect and an
https->http downgrade both lose the token.
"""

import functools
import json
from pathlib import Path

import httpx
import pytest

from navitia_client.client.aio.apis import api_base_client as async_base
from navitia_client.client.aio.apis.coverage_apis import AsyncCoverageApiClient
from navitia_client.client.aio.raw.raw_client import AsyncRawClient
from navitia_client.client.apis import api_base_client as sync_base
from navitia_client.client.apis.coverage_apis import CoverageApiClient
from navitia_client.client.raw.raw_client import RawClient
from navitia_client.entities.request.coverage import CoverageRequest

BASE_URL = "https://api.navitia.io/v1"
TOKEN = "foobar"
PAYLOAD = json.loads(
    (Path(__file__).parent.parent / "test_data" / "coverage.json").read_text()
)

# (base URL, status, Location, Authorization expected on the redirected request)
REDIRECTS = [
    pytest.param(
        BASE_URL, 301, "https://api.navitia.io/v1/moved", TOKEN, id="301-same-origin"
    ),
    pytest.param(
        BASE_URL, 302, "https://api.navitia.io/v1/moved", TOKEN, id="302-same-origin"
    ),
    pytest.param(
        BASE_URL, 307, "https://api.navitia.io/v1/moved", TOKEN, id="307-same-origin"
    ),
    pytest.param(
        BASE_URL, 302, "https://other.example/v1/moved", None, id="cross-host"
    ),
    pytest.param(
        BASE_URL, 302, "http://api.navitia.io/v1/moved", None, id="https-to-http"
    ),
    pytest.param(
        "http://api.navitia.io/v1",
        302,
        "https://api.navitia.io/v1/moved",
        TOKEN,
        id="http-to-https",
    ),
    pytest.param(
        BASE_URL, 302, "https://api.navitia.io:8443/v1/moved", None, id="other-port"
    ),
]


def redirecting_transport(
    status: int, location: str, seen: list[httpx.Request]
) -> httpx.MockTransport:
    """Answer the first request with a redirect, the redirected one with JSON."""

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if str(request.url) == location:
            return httpx.Response(200, json=PAYLOAD)
        return httpx.Response(status, headers={"Location": location})

    return httpx.MockTransport(handler)


def assert_followed(seen: list[httpx.Request], location: str, auth: str | None) -> None:
    first, redirected = seen
    assert first.url.path.rstrip("/") == "/v1/coverage"
    assert first.headers["Authorization"] == TOKEN
    assert str(redirected.url) == location
    assert redirected.headers.get("Authorization") == auth


@pytest.mark.parametrize("base, status, location, auth", REDIRECTS)
@pytest.mark.parametrize("kind", ["api", "raw"])
def test_sync_clients_follow_redirects(
    monkeypatch: pytest.MonkeyPatch,
    base: str,
    status: int,
    location: str,
    auth: str | None,
    kind: str,
) -> None:
    # Given
    seen: list[httpx.Request] = []
    # Patches the name build_http_client instantiates, so its settings are tested.
    transport = redirecting_transport(status, location, seen)
    monkeypatch.setattr(
        sync_base, "Client", functools.partial(httpx.Client, transport=transport)
    )

    # When
    if kind == "api":
        response = CoverageApiClient(TOKEN, base).list_covered_areas(CoverageRequest())
        region_id = response.results[0].id
    else:
        region_id = (
            RawClient(TOKEN, base).call_api("coverage", {}).json()["regions"][0]["id"]
        )

    # Then
    assert region_id == "region1"
    assert_followed(seen, location, auth)


@pytest.mark.parametrize("base, status, location, auth", REDIRECTS)
@pytest.mark.parametrize("kind", ["api", "raw"])
@pytest.mark.asyncio
async def test_async_clients_follow_redirects(
    monkeypatch: pytest.MonkeyPatch,
    base: str,
    status: int,
    location: str,
    auth: str | None,
    kind: str,
) -> None:
    # Given
    seen: list[httpx.Request] = []
    # Patches the name build_http_client instantiates, so its settings are tested.
    transport = redirecting_transport(status, location, seen)
    monkeypatch.setattr(
        async_base,
        "AsyncClient",
        functools.partial(httpx.AsyncClient, transport=transport),
    )

    # When
    if kind == "api":
        response = await AsyncCoverageApiClient(TOKEN, base).list_covered_areas(
            CoverageRequest()
        )
        region_id = response.results[0].id
    else:
        raw = await AsyncRawClient(TOKEN, base).call_api("coverage", {})
        region_id = raw.json()["regions"][0]["id"]

    # Then
    assert region_id == "region1"
    assert_followed(seen, location, auth)
