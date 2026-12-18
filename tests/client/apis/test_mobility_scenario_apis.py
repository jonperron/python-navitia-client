import json
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.mobility_scenario_apis import (
    MobilityScenariosApiClient,
)
from navitia_client.entities.request import MobilityScenarioRequest
from navitia_client.entities.response import MobilityEvent, MobilityScenario


@pytest.fixture
def mobility_scenario_apis() -> MobilityScenariosApiClient:
    return MobilityScenariosApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(MobilityScenariosApiClient, "get_navitia_api")
def test_list_mobility_scenarios(
    mock_get_navitia_api: MagicMock, mobility_scenario_apis: MobilityScenariosApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/mobility_scenarios.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response

    # When
    mobility_scenarios = mobility_scenario_apis.list_mobility_scenarios(
        "sandbox", MobilityScenarioRequest()
    ).results

    # Then
    assert len(mobility_scenarios) == 1
    mobility_scenario = mobility_scenarios[0]
    assert mobility_scenario.id == "id:shape_name"
    assert mobility_scenario.name == "Stade de France"
    assert mobility_scenario.shape["type"] == "FeatureCollection"
    assert mobility_scenario.shape["features"][0]["properties"] == {"name": "Drancy"}
    assert list(mobility_scenario.scenarios) == [
        "Default_departure",
        "Default_arrival",
    ]
    assert mobility_scenario.scenarios["Default_departure"] == {
        "max_walking_duration_to_pt": 1800,
        "min_nb_journeys": 2,
        "max_nb_journeys": 4,
        "forbidden_uris": [
            "stop_point:IDFM:463150",
            "stop_point:IDFM:22085",
            "line:IDFM:C01099",
        ],
    }
    assert mobility_scenario.events == [
        MobilityEvent(
            from_datetime=datetime(2025, 7, 12, 5, 0, 0),
            to_datetime=datetime(2025, 7, 14, 2, 0, 0),
            departure_scenario="Default_departure",
            arrival_scenario="Default_arrival",
        )
    ]


def test_from_payload_with_optional_fields_missing() -> None:
    # When
    mobility_scenario = MobilityScenario.from_payload(
        "id:1",
        {
            "shape": {"type": "FeatureCollection", "features": []},
            "scenarios": {"s": {}},
            "events": [
                {"from_datetime": "20250101T000000", "to_datetime": "20250102T000000"}
            ],
        },
    )

    # Then
    assert mobility_scenario.name is None
    assert mobility_scenario.scenarios == {"s": {}}
    assert mobility_scenario.events[0].departure_scenario is None
    assert mobility_scenario.events[0].arrival_scenario is None


@pytest.mark.parametrize("region_id", ["", ".", ".."])
def test_rejects_unsafe_region_id(
    mobility_scenario_apis: MobilityScenariosApiClient, region_id: str
) -> None:
    with pytest.raises(ValueError):
        mobility_scenario_apis.list_mobility_scenarios(
            region_id, MobilityScenarioRequest()
        )
