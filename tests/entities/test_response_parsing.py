import copy
import json
from typing import Any

import pytest

from navitia_client.entities.response import AccessPoint, Coord, StopPoint
from navitia_client.entities.response.address import Address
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
