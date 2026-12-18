import json
import pytest

from unittest.mock import MagicMock, patch

from navitia_client.entities.response.line_and_route import Route
from navitia_client.entities.response.code import Code
from navitia_client.entities.request.public_transportations import RouteRequest
from navitia_client.client.apis.public_transportation_apis import RouteApiClient


@pytest.fixture
def route_apis():
    return RouteApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(RouteApiClient, "get_navitia_api")
def test_list_entity_collection_from_region(
    mock_get_navitia_api: MagicMock, route_apis: RouteApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/routes.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    response = route_apis.list_entity_collection_from_region("tuz", RouteRequest())
    routes = response.results

    # Then
    assert len(routes) == 2
    assert isinstance(routes[0], Route)
    assert isinstance(routes[1], Route)


@patch.object(RouteApiClient, "get_navitia_api")
def test_get_entity_by_id(
    mock_get_navitia_api: MagicMock, route_apis: RouteApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/routes.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    response = route_apis.get_entity_by_id("tuz", "1", RouteRequest())
    routes = response.results

    # Then
    assert len(routes) == 2
    assert isinstance(routes[0], Route)


@patch.object(RouteApiClient, "get_navitia_api")
def test_list_entity_collection_from_parent(
    mock_get_navitia_api: MagicMock, route_apis: RouteApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/routes.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    response = route_apis.list_entity_collection_from_parent(
        "tuz", "lines", "line:1", RouteRequest()
    )
    routes = response.results

    # Then
    assert len(routes) == 2
    assert isinstance(routes[0], Route)


@pytest.mark.parametrize(
    "region_id, parent_collection, parent_id",
    [
        ("..", "lines", "line:1"),
        ("tuz", ".", "line:1"),
        ("tuz", "lines", ""),
        ("tuz", "lines", ".."),
    ],
)
def test_list_entity_collection_from_parent_rejects_dot_or_empty_segments(
    route_apis: RouteApiClient,
    region_id: str,
    parent_collection: str,
    parent_id: str,
) -> None:
    # When / Then
    with patch.object(RouteApiClient, "get_navitia_api") as mock_get_navitia_api:
        with pytest.raises(ValueError):
            route_apis.list_entity_collection_from_parent(
                region_id, parent_collection, parent_id, RouteRequest()
            )
    mock_get_navitia_api.assert_not_called()


def test_route_parses_codes_and_geojson() -> None:
    # Given
    with open("tests/test_data/routes.json", encoding="utf-8") as file:
        payload = json.load(file)["routes"][0]

    # When
    route = Route.from_payload(payload)

    # Then
    assert route.codes is None
    assert route.geojson == {"coordinates": [], "type": "MultiLineString"}
    assert route.line is not None
    assert route.line.codes == []
    assert route.line.geojson == {"coordinates": [], "type": "MultiLineString"}


def test_route_parses_codes_when_present() -> None:
    # Given
    with open("tests/test_data/routes.json", encoding="utf-8") as file:
        payload = json.load(file)["routes"][0]
    payload["codes"] = [{"type": "source", "value": "M6"}]

    # When
    route = Route.from_payload(payload)

    # Then
    assert route.codes == [Code(type="source", value="M6")]
