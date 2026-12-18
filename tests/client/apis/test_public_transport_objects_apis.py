import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.public_transport_objects_apis import (
    PublicTransportObjectsApiClient,
)
from navitia_client.entities.request.public_transport_object import (
    PublicTransportObjectRequest,
)
from navitia_client.entities.response.pt_object import PtObject


@pytest.fixture
def pt_objects_apis():
    return PublicTransportObjectsApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(PublicTransportObjectsApiClient, "get_navitia_api")
def test_list_objects(
    mock_get_navitia_api: MagicMock, pt_objects_apis: PublicTransportObjectsApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open(
        "tests/test_data/public_transport_objects.json", encoding="utf-8"
    ) as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    request = PublicTransportObjectRequest(query="REMY")
    pt_objects = pt_objects_apis.list_public_transport_objects(
        region_id="bar", request=request
    ).results

    # Then
    assert len(pt_objects) == 1
    assert isinstance(pt_objects[0], PtObject)


def test_pt_object_without_quality() -> None:
    # The pt_objects doc examples omit "quality".
    pt_object = PtObject.from_payload(
        {
            "id": "network:RAT:1",
            "name": "RATP",
            "embedded_type": "network",
            "network": {"id": "network:RAT:1", "name": "RATP"},
        }
    )

    assert pt_object.quality is None
    assert pt_object.network is not None
