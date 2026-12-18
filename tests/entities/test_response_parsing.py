import copy
import json
from datetime import datetime
from typing import Any

import pytest

from navitia_client.entities.response import (
    AccessPoint,
    Context,
    Coord,
    Disruption,
    StopPoint,
)
from navitia_client.entities.response.arrival import Arrival
from navitia_client.entities.response.departure import Departure
from navitia_client.entities.response.poi import POI, POIType
from navitia_client.entities.response.pt_datetime import PTDatetime
from navitia_client.entities.response.traffic_report import TrafficReport
from navitia_client.entities.response.address import Address
from navitia_client.entities.response.administrative_region import Region
from navitia_client.entities.response.free_floating import FreeFloating
from navitia_client.entities.response.journey import (
    Section,
    SectionAdditionalInformation,
)
from navitia_client.entities.response.stop_datetime import StopDateTime
from navitia_client.entities.response.stop_schedule import (
    AdditionalInformationEnum,
    StopSchedule,
)


def _load(name: str) -> dict[str, Any]:
    with open(f"tests/test_data/{name}.json", encoding="utf-8") as file:
        return json.load(file)


def test_coord_values_are_floats() -> None:
    # Given / When
    coord = Coord.from_payload({"lon": "6.8565", "lat": "43.43137"})

    # Then
    assert coord == Coord(lon=6.8565, lat=43.43137)
    assert isinstance(coord.lon, float)


@pytest.mark.parametrize("coord", [None, "missing"])
def test_stop_point_tolerates_null_or_missing_coords(coord: Any) -> None:
    # Given: coords null (or absent) on the stop point, its area and regions
    payload = copy.deepcopy(_load("stop_points")["stop_points"][0])
    targets = [payload, payload["stop_area"], *payload["administrative_regions"]]
    for target in targets:
        if coord == "missing":
            del target["coord"]
        else:
            target["coord"] = coord

    # When
    stop_point = StopPoint.from_payload(payload)

    # Then
    assert stop_point.coord is None
    assert stop_point.stop_area is not None
    assert stop_point.stop_area.coord is None
    assert stop_point.administrative_regions
    assert all(r.coord is None for r in stop_point.administrative_regions)


def test_stop_point_keeps_present_coords() -> None:
    # Given
    payload = _load("stop_points")["stop_points"][0]

    # When
    stop_point = StopPoint.from_payload(payload)

    # Then
    assert stop_point.coord == Coord(lon=6.8565, lat=43.43137)


def test_address_access_point_and_free_floating_tolerate_null_coord() -> None:
    # Given
    address = {
        "id": "2.37;48.84",
        "name": "Rue X",
        "label": "Rue X (Paris)",
        "coord": None,
        "house_number": 0,
    }
    access_point = {"id": "access_point:1", "name": "Exit", "coord": None}
    free_floating = copy.deepcopy(_load("freefloatings_nearby")["free_floatings"][0])
    free_floating["coord"] = None

    # When / Then
    assert Address.from_payload(address).coord is None
    assert AccessPoint.from_payload(access_point).coord is None
    assert FreeFloating.from_payload(free_floating).coord is None


@pytest.mark.parametrize("base", ["missing", None])
def test_stop_date_time_without_base_times(base: Any) -> None:
    # Given: a realtime-added stop has no (or null) base_* date times
    payload: dict[str, Any] = {
        "arrival_date_time": "20241201T101000",
        "departure_date_time": "20241201T101100",
        "data_freshness": "realtime",
    }
    if base is None:
        payload["base_arrival_date_time"] = None
        payload["base_departure_date_time"] = None

    # When
    stop_date_time = StopDateTime.from_payload(payload)

    # Then
    assert stop_date_time.base_arrival_date_time is None
    assert stop_date_time.base_departure_date_time is None
    assert stop_date_time.arrival_date_time.minute == 10


def test_section_skips_unknown_additional_informations() -> None:
    # Given
    section = next(
        s
        for j in _load("journeys")["journeys"]
        for s in j["sections"]
        if s.get("additional_informations")
    )
    section = {**section, "additional_informations": ["new_value", "regular"]}

    # When
    parsed = Section.from_payload(section)

    # Then
    assert parsed.additional_informations == SectionAdditionalInformation.REGULAR
    assert parsed.additional_informations_list == [SectionAdditionalInformation.REGULAR]


@pytest.mark.parametrize(
    "value, expected",
    [
        ("terminus", AdditionalInformationEnum.TERMINUS),
        ("new_value", None),
        (None, None),
    ],
)
def test_stop_schedule_additional_informations(
    value: Any, expected: AdditionalInformationEnum | None
) -> None:
    # Given
    payload = {
        **_load("stop_schedules")["stop_schedules"][0],
        "additional_informations": value,
    }

    # When
    parsed = StopSchedule.from_payload(payload)

    # Then
    assert parsed.additional_informations == expected


@pytest.mark.parametrize("entity", [Arrival, Departure])
def test_arrival_and_departure_tolerate_null_optional_fields(entity: Any) -> None:
    # Given: optional keys present with an explicit JSON null
    payload = copy.deepcopy(_load("arrivals")["arrivals"][0])
    payload["display_informations"] = None
    payload["stop_date_time"]["links"] = None
    payload["stop_date_time"]["stop_point"] = None

    # When
    parsed = entity.from_payload(payload)

    # Then
    assert parsed.display_informations is None
    assert parsed.stop_date_time.links is None
    assert parsed.stop_date_time.stop_point is None


def test_traffic_report_tolerates_null_collections() -> None:
    # Given
    payload = copy.deepcopy(_load("traffic_reports")["traffic_reports"][0])
    payload.update(vehicle_journeys=None, lines=None, stop_areas=None)

    # When
    parsed = TrafficReport.from_payload(payload)

    # Then
    assert parsed.vehicle_journeys is None
    assert parsed.lines is None
    assert parsed.stop_areas is None


def test_pt_datetime_maps_date_time_and_base_date_time() -> None:
    # Given: a delayed stop, so the realtime and base times differ
    payload = {
        "additional_informations": [],
        "links": [],
        "date_time": "20240510T122500",
        "base_date_time": "20240510T122200",
        "data_freshness": "realtime",
    }

    # When
    parsed = PTDatetime.from_payload(payload)

    # Then
    assert parsed.date_time == datetime(2024, 5, 10, 12, 25)
    assert parsed.base_date_time == datetime(2024, 5, 10, 12, 22)
    assert parsed.data_freshness == "realtime"


def test_poi_parses_coord_and_administrative_regions() -> None:
    # Given
    payload = next(
        p["poi"] for p in _load("places")["places"] if p["embedded_type"] == "poi"
    )

    # When
    poi = POI.from_payload(payload)

    # Then
    assert poi.coord == Coord.from_payload(payload["coord"])
    assert poi.administrative_regions is not None
    assert [r.id for r in poi.administrative_regions] == [
        r["id"] for r in payload["administrative_regions"]
    ]


def test_poi_defaults_optional_fields_to_none() -> None:
    # When
    poi = POI(
        id="poi:1", name="Mairie", label="Mairie", poi_type=POIType(id="t", name="t")
    )

    # Then
    assert poi.stands is None
    assert poi.coord is None
    assert poi.administrative_regions is None


def test_poi_with_empty_coord_raises() -> None:
    # Given: a non-null coord always carries lon and lat
    payload = {"id": "poi:1", "name": "M", "label": "M", "coord": {}}
    payload["poi_type"] = {"id": "t", "name": "t"}

    # When / Then
    with pytest.raises(KeyError):
        POI.from_payload(payload)


def test_region_without_name_has_none_name() -> None:
    # Given
    payload = {"id": "sandbox"}

    # When
    region = Region.from_payload(payload)

    # Then
    assert region.name is None


def test_context_from_payload_parses_mobility_scenarios() -> None:
    with open("tests/test_data/journeys.json", encoding="utf-8") as file:
        payload = json.load(file)["context"]
    with open("tests/test_data/mobility_scenarios.json", encoding="utf-8") as file:
        payload["mobility_scenarios"] = json.load(file)

    context = Context.from_payload(payload)

    assert context.timezone == "Europe/Paris"
    assert context.current_datetime == datetime(2024, 5, 22, 18, 19, 35)
    assert context.car_direct_path == payload["car_direct_path"]
    assert context.mobility_scenarios is not None
    assert [s.id for s in context.mobility_scenarios] == ["id:shape_name"]


def test_context_from_empty_payload() -> None:
    assert Context.from_payload({}) == Context()


@pytest.mark.parametrize(
    "mobility_scenarios",
    [[{"name": "Stade de France"}], {"id:1": {"name": "no shape"}}, "foo"],
)
def test_context_unexpected_mobility_scenarios_shape_gives_none(
    mobility_scenarios: object,
) -> None:
    context = Context.from_payload(
        {"timezone": "Europe/Paris", "mobility_scenarios": mobility_scenarios}
    )

    assert context.timezone == "Europe/Paris"
    assert context.mobility_scenarios is None


def test_disruption_from_payload_prints_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with open("tests/test_data/disruption.json", encoding="utf-8") as file:
        payload = json.load(file)["disruptions"][0]

    Disruption.from_payload(payload)

    assert capsys.readouterr().out == ""
