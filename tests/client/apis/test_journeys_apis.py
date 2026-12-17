from datetime import datetime
import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.journeys_apis import JourneyApiClient
from navitia_client.entities.request.journey import JourneyRequest
from navitia_client.entities.response import Journey
from navitia_client.entities.response.journey import (
    SectionAdditionalInformation,
    SectionType,
)


@pytest.fixture
def journeys_apis():
    return JourneyApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(JourneyApiClient, "get_navitia_api")
def test_list_covered_areas_with_region_id(
    mock_get_navitia_api: MagicMock, journeys_apis: JourneyApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/journeys.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    journeys = journeys_apis.list_journeys_with_region_id(
        region_id="bar", request=JourneyRequest()
    )

    # Then
    assert len(journeys) == 1
    assert isinstance(journeys[0], Journey)


@patch.object(JourneyApiClient, "get_navitia_api")
def test_list_covered_areas_with_resource_path(
    mock_get_navitia_api: MagicMock, journeys_apis: JourneyApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/journeys.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    journeys = journeys_apis.list_journeys_with_resource_path(
        resource_path="bar", request=JourneyRequest()
    )

    # Then
    assert len(journeys) == 1
    assert isinstance(journeys[0], Journey)


@patch.object(JourneyApiClient, "get_navitia_api")
def test_list_covered_areas(
    mock_get_navitia_api: MagicMock, journeys_apis: JourneyApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/journeys.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    request = JourneyRequest(from_="foo")
    journeys = journeys_apis.list_journeys(request=request)

    # Then
    assert len(journeys) == 1
    assert isinstance(journeys[0], Journey)


@patch.object(JourneyApiClient, "get_navitia_api")
def test_list_empty_add_poi_infos_parameter(
    mock_get_navitia_api: MagicMock, journeys_apis: JourneyApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/journeys.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response
    expected_url = "https://api.navitia.io/v1/journeys?datetime=2024-06-01T00%3A00%3A00&datetime_represents=departure&traveler_type=standard&data_freshness=realtime&language=en-GB&depth=1&max_duration_to_pt=1800&walking_speed=1.12&bike_speed=4.1&bss_speed=4.1&car_speed=16.8&min_nb_journeys=1&max_nb_journeys=1&count=10&max_nb_transfers=10&min_nb_transfers=0&max_duration=86400&wheelchair=False&direct_path=indifferent&debug=False&free_radius_from=0&free_radius_to=0&timeframe_duration=0&is_journey_schedules=False&park_mode=none&from=foo"

    # When
    request = JourneyRequest(datetime_=datetime(2024, 6, 1), from_="foo")
    journeys_apis.list_journeys(request=request)

    # Then
    mock_get_navitia_api.assert_called_with(expected_url)


@patch.object(JourneyApiClient, "get_navitia_api")
def test_list_add_poi_infos_parameter(
    mock_get_navitia_api: MagicMock, journeys_apis: JourneyApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/journeys.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response
    expected_url = "https://api.navitia.io/v1/journeys?datetime=2024-06-01T00%3A00%3A00&datetime_represents=departure&traveler_type=standard&data_freshness=realtime&language=en-GB&depth=1&max_duration_to_pt=1800&walking_speed=1.12&bike_speed=4.1&bss_speed=4.1&car_speed=16.8&min_nb_journeys=1&max_nb_journeys=1&count=10&max_nb_transfers=10&min_nb_transfers=0&max_duration=86400&wheelchair=False&direct_path=indifferent&debug=False&free_radius_from=0&free_radius_to=0&timeframe_duration=0&is_journey_schedules=False&park_mode=none&from=foo&add_poi_infos%5B%5D=bss_stands&add_poi_infos%5B%5D=car_parks"

    # When
    request = JourneyRequest(
        datetime_=datetime(2024, 6, 1),
        from_="foo",
        add_poi_infos=["bss_stands", "car_parks"],
    )
    journeys_apis.list_journeys(request=request)

    # Then
    mock_get_navitia_api.assert_called_with(expected_url)


def _load_journey_payload() -> dict:
    with open("tests/test_data/journeys.json", encoding="utf-8") as file:
        return json.load(file)["journeys"][0]


@pytest.mark.parametrize(
    "section_type, expected",
    [
        ("on_demand_transport", SectionType.ON_DEMAND_TRANSPORT),
        ("ridesharing", SectionType.RIDESHARING),
    ],
)
def test_journey_parses_doc_section_types(
    section_type: str, expected: SectionType
) -> None:
    # Given
    payload = _load_journey_payload()
    payload["sections"][1]["type"] = section_type

    # When
    journey = Journey.from_payload(payload)

    # Then
    assert journey.sections[1].type is expected


def test_journey_without_sections_fare_tags() -> None:
    # Given: isochrone-style journey, as returned when only `from` or `to` is set
    payload = _load_journey_payload()
    for key in ("sections", "fare", "tags"):
        del payload[key]

    # When
    journey = Journey.from_payload(payload)

    # Then
    assert journey.sections == []
    assert journey.fare is None
    assert journey.tags == []
    assert journey.duration == payload["duration"]


def test_journey_section_stop_date_times_and_base_date_times() -> None:
    # Given
    payload = _load_journey_payload()

    # When
    journey = Journey.from_payload(payload)

    # Then
    pt_section = journey.sections[1]
    assert pt_section.base_departure_date_time == datetime(2024, 5, 22, 18, 21)
    assert pt_section.base_arrival_date_time == datetime(2024, 5, 22, 19, 10)
    assert pt_section.stop_date_times is not None
    assert len(pt_section.stop_date_times) == 21
    last_stop = pt_section.stop_date_times[-1]
    assert last_stop.base_departure_date_time == datetime(2024, 5, 22, 19, 11)
    assert last_stop.arrival_date_time == datetime(2024, 5, 22, 19, 10)
    assert last_stop.data_freshness is None
    assert last_stop.stop_point is not None
    assert last_stop.stop_point.id == "stop_point:SNCF:87758607:RapidTransit"
    waiting_section = journey.sections[2]
    assert waiting_section.stop_date_times is None
    assert waiting_section.base_departure_date_time is None


def test_journey_section_additional_informations_list() -> None:
    # Given
    payload = _load_journey_payload()
    payload["sections"][1]["additional_informations"] = [
        "has_date_time_estimated",
        "odt_with_stop_time",
    ]
    payload["sections"][3]["additional_informations"] = []

    # When
    journey = Journey.from_payload(payload)

    # Then
    section = journey.sections[1]
    assert section.additional_informations is (
        SectionAdditionalInformation.HAS_DATE_TIME_ESTIMATED
    )
    assert section.additional_informations_list == [
        SectionAdditionalInformation.HAS_DATE_TIME_ESTIMATED,
        SectionAdditionalInformation.ODT_WITH_STOP_TIME,
    ]
    assert journey.sections[3].additional_informations is None
    assert journey.sections[3].additional_informations_list == []
    assert journey.sections[0].additional_informations_list is None


def test_journey_without_links_type_status() -> None:
    # Given
    payload = _load_journey_payload()
    for key in ("links", "type", "status"):
        del payload[key]

    # When
    journey = Journey.from_payload(payload)

    # Then
    assert journey.links == []
    assert journey.type == ""
    assert journey.status == ""
