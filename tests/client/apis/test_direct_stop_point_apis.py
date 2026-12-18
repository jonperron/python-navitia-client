import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.direct_stop_point_apis import (
    DirectStopPointsApiClient,
)
from navitia_client.entities.request import DirectStopPointRequest
from navitia_client.entities.response import DirectStopPoints


@pytest.fixture
def direct_stop_point_apis() -> DirectStopPointsApiClient:
    return DirectStopPointsApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(DirectStopPointsApiClient, "get_navitia_api")
def test_list_direct_stop_points(
    mock_get_navitia_api: MagicMock, direct_stop_point_apis: DirectStopPointsApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/direct_stop_points.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response

    # When
    response = direct_stop_point_apis.list_direct_stop_points(
        "sandbox", DirectStopPointRequest("stop_point:xxx", "line:xxx")
    )

    # Then
    assert response.results == [
        DirectStopPoints(
            from_stop_point_id="stop_point:xxx",
            accessible_stop_point_ids=["stop_point:yyy", "stop_point:zzz"],
        )
    ]
    assert response.pagination is None


@pytest.mark.parametrize("region_id", ["", ".", ".."])
def test_rejects_unsafe_region_id(
    direct_stop_point_apis: DirectStopPointsApiClient, region_id: str
) -> None:
    with pytest.raises(ValueError):
        direct_stop_point_apis.list_direct_stop_points(
            region_id, DirectStopPointRequest("stop_point:1", "line:1")
        )


def test_from_payload_without_accessible_stop_points() -> None:
    # When
    direct_stop_points = DirectStopPoints.from_payload(
        {"from_stop_point_id": "stop_point:1"}
    )

    # Then
    assert direct_stop_points.accessible_stop_point_ids == []


@patch.object(DirectStopPointsApiClient, "get_navitia_api")
def test_list_direct_stop_points_sends_no_paging(
    mock_get_navitia_api: MagicMock, direct_stop_point_apis: DirectStopPointsApiClient
) -> None:
    mock_get_navitia_api.return_value.json.return_value = {
        "direct_stop_points": {"from_stop_point_id": "stop_point:1"}
    }

    direct_stop_point_apis.list_direct_stop_points(
        "sandbox", DirectStopPointRequest("stop_point:1", "line:1")
    )

    url = mock_get_navitia_api.call_args.args[0]
    assert "count" not in url
    assert "start_page" not in url


def test_request_has_no_paging_fields() -> None:
    with pytest.raises(TypeError):
        DirectStopPointRequest(
            "stop_point:1",
            "line:1",
            count=5,  # ty: ignore[unknown-argument]
        )
