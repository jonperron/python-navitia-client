import json
import pytest

from unittest.mock import MagicMock, patch

from navitia_client.entities.response.network import Network
from navitia_client.entities.response.code import Code
from navitia_client.entities.request.public_transportations import NetworkRequest
from navitia_client.client.apis.public_transportation_apis import NetworkApiClient


@pytest.fixture
def network_apis():
    return NetworkApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(NetworkApiClient, "get_navitia_api")
def test_list_entity_collection_from_region(
    mock_get_navitia_api: MagicMock, network_apis: NetworkApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/network.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    response = network_apis.list_entity_collection_from_region("tuz", NetworkRequest())
    networks = response.results

    # Then
    assert len(networks) == 2
    assert isinstance(networks[1], Network)


@patch.object(NetworkApiClient, "get_navitia_api")
def test_get_entity_by_id(
    mock_get_navitia_api: MagicMock, network_apis: NetworkApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/network.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    response = network_apis.get_entity_by_id("tuz", "1", NetworkRequest())
    networks = response.results

    # Then
    assert len(networks) == 2
    assert isinstance(networks[0], Network)


def test_network_codes_and_geojson_absent_from_fixture() -> None:
    # Given
    with open("tests/test_data/network.json", encoding="utf-8") as file:
        payload = json.load(file)["networks"][0]

    # When
    network = Network.from_payload(payload)

    # Then
    assert network.codes is None
    assert network.geojson is None


def test_network_parses_codes_and_geojson() -> None:
    # Given
    payload = {
        "id": "network:RAT:1",
        "name": "RATP",
        "codes": [{"type": "source", "value": "1"}],
        "geojson": {"type": "MultiLineString", "coordinates": []},
    }

    # When
    network = Network.from_payload(payload)

    # Then
    assert network.codes == [Code(type="source", value="1")]
    assert network.geojson == {"type": "MultiLineString", "coordinates": []}


def test_network_codes_null_parses_as_none() -> None:
    # Given / When
    network = Network.from_payload({"id": "network:1", "name": "N", "codes": None})

    # Then
    assert network.codes is None
