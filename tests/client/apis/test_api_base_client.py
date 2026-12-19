import json
from typing import Any

import pytest
import httpx
from navitia_client.client.apis.api_base_client import ApiBaseClient
from navitia_client.client.raw.raw_client import RawClient
from unittest.mock import patch


from navitia_client.entities.response import Context
from navitia_client.client.exceptions import (
    NavitiaAccessTokenMissingError,
    NavitiaError,
    NavitiaForbiddenAccessError,
    NavitiaUnableToParseError,
    NavitiaUnknownObjectError,
)


def test_http_base_client() -> None:
    # Given
    auth_token = "foobar"

    # When
    client = ApiBaseClient(
        auth_token=auth_token, base_navitia_url="https://api.navitia.io/v1/"
    )

    # Then
    assert isinstance(client, ApiBaseClient)


@pytest.fixture
def api_base_client():
    return ApiBaseClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


def test_check_response_for_exception(api_base_client: ApiBaseClient) -> None:
    # Given
    response = httpx.Response(
        200,
        content=b'{"error": {"id": "unknown_object", "message": "Unable to find place: 0;0"}}',
    )
    # When/Then
    with pytest.raises(NavitiaUnknownObjectError):
        api_base_client._check_response_for_exception(response)

    # Given
    response = httpx.Response(
        200,
        content=b'{"error": {"id": "unable_to_parse", "message": "Unable to parse : {0;0}"}}',
    )
    # When/Then
    with pytest.raises(NavitiaUnableToParseError):
        api_base_client._check_response_for_exception(response)

    # Given
    response = httpx.Response(200, content=b'{"message": "no token"}')
    # When/Then
    with pytest.raises(NavitiaAccessTokenMissingError):
        api_base_client._check_response_for_exception(response)

    # Given
    response = httpx.Response(
        200,
        content=b'{"message": "It is either read-protected or not readable by the server."}',
    )
    # When/Then
    with pytest.raises(NavitiaForbiddenAccessError):
        api_base_client._check_response_for_exception(response)


@pytest.mark.parametrize(
    "content",
    [
        b'{"error": {"id": "bad_filter", "message": "Unknown filter"}}',
        b'{"error": {"message": "No id"}}',
        b'{"error": {"id": "bad_filter"}}',
        b'{"error": "Unknown filter"}',
    ],
)
def test_check_response_for_exception_unknown_error(
    api_base_client: ApiBaseClient, content: bytes
) -> None:
    # Given
    response = httpx.Response(200, content=content)
    # When/Then: an unmapped error is still an error, never a KeyError
    with pytest.raises(NavitiaError):
        api_base_client._check_response_for_exception(response)


def test_mapped_errors_are_navitia_errors(api_base_client: ApiBaseClient) -> None:
    # Given
    response = httpx.Response(
        200, content=b'{"error": {"id": "no_solution", "message": "None"}}'
    )
    # When/Then
    with pytest.raises(NavitiaError):
        api_base_client._check_response_for_exception(response)


@pytest.mark.parametrize(
    ("kwargs", "timeout"),
    [({}, 30.0), ({"timeout": None}, None), ({"timeout": 4.5}, 4.5)],
)
def test_get_navitia_api_passes_timeout(
    kwargs: dict[str, Any], timeout: float | None
) -> None:
    # Given
    client = ApiBaseClient("foobar", "https://api.navitia.io/v1/", **kwargs)
    response = httpx.Response(200, content=b"{}")

    # When
    with patch.object(client.session, "get", return_value=response) as mock_get:
        client.get_navitia_api("https://api.navitia.io/v1/coverage")

    # Then
    mock_get.assert_called_once_with(
        "https://api.navitia.io/v1/coverage", timeout=timeout
    )


def test_generate_filter_query(api_base_client: ApiBaseClient) -> None:
    # Given
    filters = {
        "start_page": 0,
        "count": 25,
        "depth": 1,
    }

    expected_filters_string = "?start_page=0&count=25&depth=1"

    # When
    generated_filters_string = api_base_client._generate_filter_query(filters)

    # Then
    assert expected_filters_string == generated_filters_string


def test_generate_filter_query_no_filters(api_base_client: ApiBaseClient) -> None:
    # Given
    filters = {}

    expected_filters_string = ""

    # When
    generated_filters_string = api_base_client._generate_filter_query(filters)

    # Then
    assert expected_filters_string == generated_filters_string


def test_generate_filter_query_arg_is_list(api_base_client: ApiBaseClient) -> None:
    # Given
    filters = {
        "start_page": 0,
        "count": 25,
        "depth": 1,
        "type[]": ["stop_point", "stop_area"],
    }

    expected_filters_string = (
        "?start_page=0&count=25&depth=1&type%5B%5D=stop_point&type%5B%5D=stop_area"
    )

    # When
    generated_filters_string = api_base_client._generate_filter_query(filters)

    # Then
    assert expected_filters_string == generated_filters_string


def test_generate_filter_query_arg_list_is_empty(
    api_base_client: ApiBaseClient,
) -> None:
    # Given
    filters = {"start_page": 0, "count": 25, "depth": 1, "type[]": []}

    expected_filters_string = "?start_page=0&count=25&depth=1"

    # When
    generated_filters_string = api_base_client._generate_filter_query(filters)

    # Then
    assert expected_filters_string == generated_filters_string


def test_generate_filter_query_arg_is_tuple(api_base_client: ApiBaseClient) -> None:
    # Given
    filters = {"type[]": ("stop_point", "stop_area")}

    # When
    generated_filters_string = api_base_client._generate_filter_query(filters)

    # Then
    assert generated_filters_string == "?type%5B%5D=stop_point&type%5B%5D=stop_area"


def test_generate_filter_query_encodes_reserved_characters(
    api_base_client: ApiBaseClient,
) -> None:
    # Given
    filters = {"q": "Rue A&B #2", "filter": "line.id=line:1"}

    # When
    generated_filters_string = api_base_client._generate_filter_query(filters)

    # Then
    assert generated_filters_string == "?q=Rue+A%26B+%232&filter=line.id%3Dline%3A1"


def test_encode_path_keeps_navitia_coordinates(api_base_client: ApiBaseClient) -> None:
    # Navitia accepts /coverage/{lon;lat}: ';' is a valid path character
    assert api_base_client._encode_path("2.37;48.84", "stop_area:A B") == (
        "2.37;48.84/stop_area:A%20B"
    )


def test_build_response_reads_the_envelope() -> None:
    with open("tests/test_data/traffic_reports.json", encoding="utf-8") as file:
        payload = json.load(file)
    payload["links"] = [{"href": "https://x/{id}", "rel": "lines", "templated": True}]
    payload["context"] = {"timezone": "Europe/Paris"}

    response = ApiBaseClient._build_response(payload, ["a"])

    assert response.results == ["a"]
    assert response.pagination is not None
    assert response.pagination.total_result == payload["pagination"]["total_result"]
    assert [d.id for d in response.disruptions] == [
        d["id"] for d in payload["disruptions"]
    ]
    assert response.links == payload["links"]
    assert response.context is not None
    assert response.context.timezone == "Europe/Paris"
    assert response.context.current_datetime is None
    assert response.context.mobility_scenarios is None


def test_build_response_without_envelope() -> None:
    response = ApiBaseClient._build_response({}, [])

    assert response.pagination is None
    assert response.context is None
    assert response.disruptions == []
    assert response.links == []


def test_build_response_keeps_a_present_empty_context() -> None:
    response = ApiBaseClient._build_response({"context": {}}, [])

    assert response.context == Context()


@pytest.mark.parametrize(
    "disruptions",
    [[{"id": "bad", "severity": {}}], [{"id": "bad", "updated_at": "x"}], None],
)
def test_build_response_skips_disruptions_it_cannot_parse(disruptions: Any) -> None:
    with open("tests/test_data/traffic_reports.json", encoding="utf-8") as file:
        valid = json.load(file)["disruptions"][0]
    payload = {"disruptions": disruptions and [*disruptions, valid]}

    response = ApiBaseClient._build_response(payload, ["a"])

    assert response.results == ["a"]
    assert [d.id for d in response.disruptions] == (
        [valid["id"]] if disruptions else []
    )


def test_build_response_treats_null_links_as_empty() -> None:
    assert ApiBaseClient._build_response({"links": None}, []).links == []


@pytest.mark.parametrize("client_cls", [ApiBaseClient, RawClient])
def test_default_session_sends_token_and_follows_redirects(client_cls: Any) -> None:
    # Given
    client = client_cls("foobar", "https://api.navitia.io/v1/")

    # Then: same behaviour as the former requests.Session
    assert isinstance(client.session, httpx.Client)
    assert client.session.headers["Authorization"] == "foobar"
    assert client.session.follow_redirects is True


def test_get_navitia_api_sends_the_exact_url_on_the_wire() -> None:
    # Given: a transport that records the request instead of calling Navitia
    sent: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json={})

    client = ApiBaseClient("foobar", "https://api.navitia.io/v1/")
    client.session = httpx.Client(
        headers={"Authorization": "foobar"},
        follow_redirects=True,
        transport=httpx.MockTransport(handler),
    )
    path = client._encode_path("2.37;48.84", "stop_area:A/B")
    query = client._generate_filter_query(
        {"forbidden_uris[]": ["line:1", "line:2"], "q": "A&B #1"}
    )

    # When
    client.get_navitia_api(f"{client.base_navitia_url}/coverage/{path}/places{query}")

    # Then: no re-encoding nor decoding of %2F, ':', ';' or the list
    (request,) = sent
    assert request.url.raw_path == (
        b"/v1/coverage/2.37;48.84/stop_area:A%2FB/places"
        b"?forbidden_uris%5B%5D=line%3A1&forbidden_uris%5B%5D=line%3A2"
        b"&q=A%26B+%231"
    )


def test_raw_client_sends_the_exact_url_on_the_wire() -> None:
    # Given
    sent: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json={})

    raw_client = RawClient("foobar", "https://api.navitia.io/v1/")
    raw_client.session = httpx.Client(
        headers={"Authorization": "foobar"}, transport=httpx.MockTransport(handler)
    )

    # When
    raw_client.call_api(
        "coverage/2.37;48.84/stop_area:A%2FB", {"type[]": ["poi", "address"]}
    )

    # Then
    (request,) = sent
    assert request.url.raw_path == (
        b"/v1/coverage/2.37;48.84/stop_area:A%2FB/?type%5B%5D=poi&type%5B%5D=address"
    )


@pytest.mark.parametrize("client_cls", [ApiBaseClient, RawClient])
def test_given_http_client_is_used_with_timeout_and_token(client_cls: Any) -> None:
    # Given: a shared client whose transport records the request
    sent: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json={})

    http_client = httpx.Client(
        headers={"Authorization": "foobar"}, transport=httpx.MockTransport(handler)
    )
    client = client_cls(
        "foobar", "https://api.navitia.io/v1/", timeout=5, http_client=http_client
    )

    # When
    if isinstance(client, RawClient):
        client.call_api("coverage", {})
    else:
        client.get_navitia_api(f"{client.base_navitia_url}/coverage")

    # Then
    assert client.session is http_client
    (request,) = sent
    assert request.headers["Authorization"] == "foobar"
    assert request.extensions["timeout"] == {
        "connect": 5,
        "read": 5,
        "write": 5,
        "pool": 5,
    }


@pytest.mark.parametrize("client_cls", [ApiBaseClient, RawClient])
def test_standalone_clients_own_their_http_client(client_cls: Any) -> None:
    # Given
    first = client_cls("foobar", "https://api.navitia.io/v1/")
    second = client_cls("foobar", "https://api.navitia.io/v1/")

    # Then
    assert first.session is not second.session
