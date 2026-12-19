import subprocess
import sys
from pathlib import Path
from typing import Any

import httpx
import pytest

from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.client.aio.raw.raw_client import AsyncRawClient
from navitia_client.client.exceptions import (
    NavitiaAccessTokenMissingError,
    NavitiaForbiddenAccessError,
    NavitiaUnableToParseError,
    NavitiaUnknownObjectError,
)

BASE_URL = "https://api.navitia.io/v1/"


def recording_client(
    sent: list[httpx.Request], payload: dict[str, Any] | None = None
) -> httpx.AsyncClient:
    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json=payload or {})

    return httpx.AsyncClient(
        headers={"Authorization": "foobar"}, transport=httpx.MockTransport(handler)
    )


@pytest.mark.parametrize("client_cls", [AsyncApiBaseClient, AsyncRawClient])
def test_default_session_sends_token_and_follows_redirects(client_cls: Any) -> None:
    # Given
    client = client_cls("foobar", BASE_URL)

    # Then: same settings as the sync clients, on an async client
    assert isinstance(client.session, httpx.AsyncClient)
    assert client.session.headers["Authorization"] == "foobar"
    assert client.session.follow_redirects is True


@pytest.mark.asyncio
async def test_get_navitia_api_sends_the_exact_url_on_the_wire() -> None:
    # Given
    sent: list[httpx.Request] = []
    client = AsyncApiBaseClient("foobar", BASE_URL, http_client=recording_client(sent))
    path = client._encode_path("2.37;48.84", "stop_area:A/B")
    query = client._generate_filter_query(
        {"forbidden_uris[]": ["line:1", "line:2"], "q": "A&B #1"}
    )

    # When
    response = await client.get_navitia_api(
        f"{client.base_navitia_url}/coverage/{path}/places{query}"
    )

    # Then
    assert response.json() == {}
    (request,) = sent
    assert request.url.raw_path == (
        b"/v1/coverage/2.37;48.84/stop_area:A%2FB/places"
        b"?forbidden_uris%5B%5D=line%3A1&forbidden_uris%5B%5D=line%3A2"
        b"&q=A%26B+%231"
    )


@pytest.mark.asyncio
async def test_raw_client_sends_the_exact_url_on_the_wire() -> None:
    # Given
    sent: list[httpx.Request] = []
    raw_client = AsyncRawClient(
        "foobar", BASE_URL, http_client=recording_client(sent, {"dummy": "data"})
    )

    # When
    response = await raw_client.call_api(
        "coverage/2.37;48.84/stop_area:A%2FB", {"type[]": ["poi", "address"]}
    )

    # Then
    assert response.json() == {"dummy": "data"}
    (request,) = sent
    assert request.url.raw_path == (
        b"/v1/coverage/2.37;48.84/stop_area:A%2FB/?type%5B%5D=poi&type%5B%5D=address"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("kwargs", "timeout"),
    [({}, 30.0), ({"timeout": None}, None), ({"timeout": 4.5}, 4.5)],
)
@pytest.mark.parametrize("client_cls", [AsyncApiBaseClient, AsyncRawClient])
async def test_given_http_client_is_used_with_timeout_and_token(
    client_cls: Any, kwargs: dict[str, Any], timeout: float | None
) -> None:
    # Given: a shared client whose transport records the request
    sent: list[httpx.Request] = []
    http_client = recording_client(sent)
    client = client_cls("foobar", BASE_URL, http_client=http_client, **kwargs)

    # When
    if isinstance(client, AsyncRawClient):
        await client.call_api("coverage", {})
    else:
        await client.get_navitia_api(f"{client.base_navitia_url}/coverage")

    # Then
    assert client.session is http_client
    (request,) = sent
    assert request.headers["Authorization"] == "foobar"
    assert request.extensions["timeout"] == dict.fromkeys(
        ("connect", "read", "write", "pool"), timeout
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("payload", "error"),
    [
        (
            {"error": {"id": "unknown_object", "message": "x"}},
            NavitiaUnknownObjectError,
        ),
        (
            {"error": {"id": "unable_to_parse", "message": "x"}},
            NavitiaUnableToParseError,
        ),
        ({"message": "no token"}, NavitiaAccessTokenMissingError),
        (
            {"message": "It is either read-protected or not readable by the server."},
            NavitiaForbiddenAccessError,
        ),
    ],
)
async def test_get_navitia_api_maps_navitia_errors(
    payload: dict[str, Any], error: type[Exception]
) -> None:
    # Given
    client = AsyncApiBaseClient(
        "foobar", BASE_URL, http_client=recording_client([], payload)
    )

    # When/Then
    with pytest.raises(error):
        await client.get_navitia_api(f"{client.base_navitia_url}/coverage")


@pytest.mark.asyncio
@pytest.mark.parametrize("client_cls", [AsyncApiBaseClient, AsyncRawClient])
async def test_shared_client_stays_open_and_standalone_ones_are_distinct(
    client_cls: Any,
) -> None:
    # Given
    http_client = recording_client([])
    shared = client_cls("foobar", BASE_URL, http_client=http_client)
    first = client_cls("foobar", BASE_URL)
    second = client_cls("foobar", BASE_URL)

    # When
    if isinstance(shared, AsyncRawClient):
        await shared.call_api("coverage", {})
    else:
        await shared.get_navitia_api(f"{shared.base_navitia_url}/coverage")

    # Then: like the sync clients, an API client never closes the shared
    # HTTP client (its owner does) and a standalone one builds its own
    assert shared.session is http_client
    assert not http_client.is_closed
    assert first.session is not second.session
    await http_client.aclose()
    await first.session.aclose()
    await second.session.aclose()


def test_generated_sync_files_are_up_to_date() -> None:
    # Given
    script = Path(__file__).parents[3] / "scripts" / "unasync.py"

    # When
    result = subprocess.run(
        [sys.executable, str(script), "--check"], capture_output=True, text=True
    )

    # Then
    assert result.returncode == 0, result.stdout + result.stderr
