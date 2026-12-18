import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.inverted_geocoding_apis import (
    InvertedGeocodingApiClient,
)
from navitia_client.entities.response.address import Address
from navitia_client.entities.response.place import Place


@pytest.fixture
def inverted_geocoding_apis():
    return InvertedGeocodingApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(InvertedGeocodingApiClient, "get_navitia_api")
def test_list_objects(
    mock_get_navitia_api: MagicMock, inverted_geocoding_apis: InvertedGeocodingApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/inverted_geocoding.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    places = inverted_geocoding_apis.get_address_from_region_id_and_id(
        region_id="foo", id="bar"
    ).results

    # Then
    assert len(places) == 2
    assert isinstance(places[0], Place)
    assert places[0].address is None

    address = places[1].address
    assert places[1].embedded_type == "address"
    assert address is not None
    assert address.id == "2.37715;48.846781"
    assert address.label == "20 Rue Hector Malot (Paris)"
    assert address.house_number == 20
    assert [region.id for region in address.administrative_regions] == [
        "admin:fr:75056"
    ]


def test_address_without_administrative_regions() -> None:
    # Given: depth=0 responses omit the address administrative regions
    payload = {
        "id": "2.37715;48.846781",
        "name": "Rue Hector Malot",
        "label": "20 Rue Hector Malot (Paris)",
        "coord": {"lat": "48.846781", "lon": "2.37715"},
        "house_number": 20,
    }

    # When
    address = Address.from_payload(payload)

    # Then
    assert address.administrative_regions == []


@pytest.mark.parametrize(
    "method, kwargs, expected_url",
    [
        (
            "get_address_and_region_from_coordinates",
            {"lon": 2.37715, "lat": 48.846781},
            "https://api.navitia.io/v1/places/2.37715;48.846781",
        ),
        (
            "get_address_and_region_from_id",
            {"id": "admin:fr:75056"},
            "https://api.navitia.io/v1/places/admin:fr:75056",
        ),
        (
            "get_address_from_region_coordinates_and_coordinates",
            {"region_lon": 2.37, "region_lat": 48.84, "lon": 2.37715, "lat": 48.846781},
            "https://api.navitia.io/v1/coverage/2.37;48.84/places/2.37715;48.846781",
        ),
        (
            "get_address_from_region_coordinates_and_id",
            {"region_lon": 2.37, "region_lat": 48.84, "id": "stop_area:A/B"},
            "https://api.navitia.io/v1/coverage/2.37;48.84/places/stop_area:A%2FB",
        ),
        (
            "get_address_from_region_id_and_coordinates",
            {"region_id": "sandbox", "lon": 2.37715, "lat": 48.846781},
            "https://api.navitia.io/v1/coverage/sandbox/places/2.37715;48.846781",
        ),
    ],
)
@patch.object(InvertedGeocodingApiClient, "get_navitia_api")
def test_methods_send_url_and_parse_places(
    mock_get_navitia_api: MagicMock,
    inverted_geocoding_apis: InvertedGeocodingApiClient,
    method: str,
    kwargs: dict,
    expected_url: str,
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/inverted_geocoding.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response

    # When
    places = getattr(inverted_geocoding_apis, method)(**kwargs).results

    # Then
    mock_get_navitia_api.assert_called_once_with(expected_url)
    assert [place.embedded_type for place in places] == ["stop_area", "address"]
    assert places[1].address is not None
    assert places[1].address.label == "20 Rue Hector Malot (Paris)"
