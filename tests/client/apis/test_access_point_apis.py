import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.access_point_apis import AccessPointsApiClient
from navitia_client.entities.request import AccessPointRequest
from navitia_client.entities.response import AccessPoint, Coord, Pathway, StopPoint
from navitia_client.entities.response.journey import Section


@pytest.fixture
def access_point_apis() -> AccessPointsApiClient:
    return AccessPointsApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(AccessPointsApiClient, "get_navitia_api")
def test_list_access_points(
    mock_get_navitia_api: MagicMock, access_point_apis: AccessPointsApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/access_points.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response

    # When
    response = access_point_apis.list_access_points("sandbox", AccessPointRequest())
    access_points = response.results
    pagination = response.pagination
    assert pagination is not None

    # Then
    assert access_points[0] == AccessPoint(
        id="access_point:SA:main_entrance",
        name="Main Entrance",
        coord=Coord(lon=2.37715, lat=48.846781),
        access_point_code="A1",
        embedded_type="pt_access_point",
    )
    assert access_points[1].access_point_code == "B2"
    assert pagination.total_result == 2
    assert pagination.items_on_page == 2


@pytest.mark.parametrize(
    "method, args",
    [
        ("list_access_points", ("..",)),
        ("list_access_points", ("",)),
        ("list_access_points_with_resource_path", ("sandbox", "stop_points/../x")),
        ("list_access_points_with_resource_path", ("sandbox", "stop_points//x")),
        ("list_access_points_by_coordinates_with_resource_path", (2.3, 48.8, "")),
        ("list_access_points_by_coordinates", ("1;2/../x", 48.8)),
        ("list_access_points_by_coordinates_only", (2.3, "48.8/../x")),
    ],
)
def test_rejects_unsafe_path_segments(
    access_point_apis: AccessPointsApiClient, method: str, args: tuple
) -> None:
    with pytest.raises(ValueError):
        getattr(access_point_apis, method)(*args, AccessPointRequest())


@patch.object(AccessPointsApiClient, "get_navitia_api", side_effect=RuntimeError)
def test_region_id_is_one_path_segment(
    mock_get_navitia_api: MagicMock, access_point_apis: AccessPointsApiClient
) -> None:
    # When
    with pytest.raises(RuntimeError):
        access_point_apis.list_access_points_with_resource_path(
            "a/b", "lines/line:A", AccessPointRequest()
        )

    # Then
    mock_get_navitia_api.assert_called_once_with(
        "https://api.navitia.io/v1/coverage/a%2Fb/lines/line:A/access_points"
        "?count=25&depth=1&start_page=0"
    )


def test_from_payload_without_embedded_type() -> None:
    # Given
    payload = {"id": "access_point:1", "name": "Exit", "access_point_code": "C3"}

    # When
    access_point = AccessPoint.from_payload(payload)

    # Then
    assert access_point.embedded_type is None
    assert access_point.access_point_code == "C3"


# Pathway example from hove-io/navitia objects.md, "Pathway"
PATHWAY_PAYLOAD = {
    "id": "access_point:SA:main_entrance",
    "name": "Main Entrance",
    "coord": {"lat": "48.846781", "lon": "2.37715"},
    "access_point_code": "A1",
    "embedded_type": "pt_access_point",
    "is_entrance": True,
    "is_exit": True,
    "length": 120,
    "traversal_time": 90,
    "pathway_mode": 1,
    "stair_count": 24,
    "max_slope": 0,
    "min_width": 200,
    "signposted_as": "Sortie Rue de Bercy",
    "reversed_signposted_as": "Direction Quais",
}

EXPECTED_PATHWAY = Pathway(
    id="access_point:SA:main_entrance",
    name="Main Entrance",
    is_entrance=True,
    is_exit=True,
    length=120,
    traversal_time=90,
    coord=Coord(lon=2.37715, lat=48.846781),
    access_point_code="A1",
    embedded_type="pt_access_point",
    pathway_mode=1,
    stair_count=24,
    max_slope=0,
    min_width=200,
    signposted_as="Sortie Rue de Bercy",
    reversed_signposted_as="Direction Quais",
)


def test_pathway_from_payload() -> None:
    # When
    pathway = Pathway.from_payload(PATHWAY_PAYLOAD)

    # Then
    assert pathway == EXPECTED_PATHWAY


def test_pathway_from_payload_with_only_access_point_fields() -> None:
    # Given: optional pathway details absent, coord explicitly null
    payload = {"id": "access_point:1", "name": "Exit", "coord": None}

    # When
    pathway = Pathway.from_payload(payload)

    # Then
    assert pathway.is_entrance is None
    assert pathway.length is None
    assert pathway.coord is None
    assert pathway.signposted_as is None


def _load_stop_point_payload() -> dict:
    with open("tests/test_data/stop_points.json", encoding="utf-8") as file:
        return json.load(file)["stop_points"][0]


def test_stop_point_parses_access_points() -> None:
    # Given
    payload = _load_stop_point_payload()
    payload["access_points"] = [PATHWAY_PAYLOAD]

    # When
    stop_point = StopPoint.from_payload(payload)

    # Then
    assert stop_point.access_points == [EXPECTED_PATHWAY]


def test_stop_point_without_access_points() -> None:
    # When
    stop_point = StopPoint.from_payload(_load_stop_point_payload())

    # Then
    assert stop_point.access_points is None


def _load_section_payload() -> dict:
    with open("tests/test_data/journeys.json", encoding="utf-8") as file:
        return json.load(file)["journeys"][0]["sections"][0]


def test_section_parses_vias() -> None:
    # Given
    payload = _load_section_payload()
    payload["vias"] = [PATHWAY_PAYLOAD]

    # When
    section = Section.from_payload(payload)

    # Then
    assert section.vias == [EXPECTED_PATHWAY]


def test_section_without_vias() -> None:
    # When
    section = Section.from_payload(_load_section_payload())

    # Then
    assert section.vias is None
