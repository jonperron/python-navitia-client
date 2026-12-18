import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.place_apis import PlacesApiClient
from navitia_client.entities.request.place import PlaceRequest
from navitia_client.entities.response.place import Place
from navitia_client.entities.response.poi import POI, POIType
from navitia_client.entities.response.stand import Stands, StandStatus


@pytest.fixture
def places_apis():
    return PlacesApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(PlacesApiClient, "get_navitia_api")
def test_list_objects(
    mock_get_navitia_api: MagicMock, places_apis: PlacesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/places.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response

    # When
    request = PlaceRequest(query="DEFENSE")
    places = places_apis.list_places(region_id="bar", request=request).results

    # Then
    assert len(places) == 3
    assert isinstance(places[0], Place)
    assert places[0].stop_area is not None
    assert places[0].poi is None

    poi = places[1].poi
    assert places[1].embedded_type == "poi"
    assert poi is not None
    assert poi.id == "poi:osm:node:3082153745"
    assert poi.label == "Hector Malot (Paris)"
    assert poi.poi_type == POIType(
        id="poi_type:amenity:bicycle_rental", name="Station VLS"
    )
    assert poi.stands == Stands(
        available_places=10,
        available_bikes=5,
        total_stands=15,
        status=StandStatus.OPEN,
    )

    region = places[2].administrative_region
    assert places[2].embedded_type == "administrative_region"
    assert places[2].quality is None
    assert region is not None
    assert region.id == "admin:fr:75056"
    assert region.zip_code == "75000;75116"
    assert region.level == 8


@patch.object(PlacesApiClient, "get_navitia_api")
def test_list_global_places(
    mock_get_navitia_api: MagicMock, places_apis: PlacesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/places.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response

    # When
    places = places_apis.list_global_places(PlaceRequest(query="DEFENSE")).results

    # Then
    assert len(places) == 3
    assert isinstance(places[0], Place)


def test_poi_without_stands() -> None:
    # Given: stands is only sent for bike-sharing stations
    payload = {
        "id": "poi:osm:node:1",
        "name": "Mairie",
        "label": "Mairie (Paris)",
        "poi_type": {"id": "poi_type:amenity:townhall", "name": "Mairie"},
    }

    # When
    poi = POI.from_payload(payload)

    # Then
    assert poi.stands is None
    assert poi.poi_type.id == "poi_type:amenity:townhall"
