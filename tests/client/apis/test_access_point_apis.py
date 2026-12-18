import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.access_point_apis import AccessPointsApiClient
from navitia_client.entities.request import AccessPointRequest
from navitia_client.entities.response import AccessPoint, Coord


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
    access_points, pagination = access_point_apis.list_access_points(
        "sandbox", AccessPointRequest()
    )

    # Then
    assert access_points[0] == AccessPoint(
        id="access_point:SA:main_entrance",
        name="Main Entrance",
        coord=Coord(lon="2.37715", lat="48.846781"),  # type: ignore[arg-type]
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
        "?count=10&depth=1&start_page=0"
    )


def test_from_payload_without_embedded_type() -> None:
    # Given
    payload = {"id": "access_point:1", "name": "Exit", "access_point_code": "C3"}

    # When
    access_point = AccessPoint.from_payload(payload)

    # Then
    assert access_point.embedded_type is None
    assert access_point.access_point_code == "C3"
