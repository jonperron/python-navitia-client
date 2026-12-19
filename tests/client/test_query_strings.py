"""Assert the URL and query string each client actually sends.

Values carry reserved characters (``&``, ``#``, spaces, ``:``) and
sequences, so a missing URL encoding or sequence expansion shows up here.
"""

import inspect
from datetime import datetime, timedelta, timezone
from typing import Any, Callable
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

import pytest

from navitia_client import NavitiaClient
from navitia_client.client.raw.raw_client import RawClient
from navitia_client.entities import request
from navitia_client.entities.request.base_entity_request import BasePTEntityRequest
from navitia_client.entities.request.public_transportations import (
    LineRequest,
    VehicleJourneyRequest,
)

DT = datetime(2026, 1, 2, 3, 4, 5)
FU = ["line:A&B"]


def _pt_request() -> BasePTEntityRequest:
    pt_request = BasePTEntityRequest()
    pt_request.headsign = "A&B #1"
    return pt_request


# PT referential (Navitia doc, "Public Transportation Objects"): odt is sent
# as odt_level, and only on /lines; the other collections no longer send it.
CASES = [
    (
        "arrivals",
        "list_arrivals_by_region_id_and_path",
        ("sandbox", "stop_areas/sa:1"),
        lambda: request.ArrivalRequest(from_datetime=DT, forbidden_uris=FU),
        "https://api.navitia.io/v1/coverage/sandbox/stop_areas/sa:1/arrivals?from_datetime=20260102T030405&duration=86400&depth=1&count=10&start_page=0&data_freshness=realtime&direction_type=all&forbidden_uris%5B%5D=line%3AA%26B",
    ),
    (
        "departures",
        "list_departures_by_region_id_and_path",
        ("sandbox", "stop_areas/sa:1"),
        lambda: request.DepartureRequest(from_datetime=DT, forbidden_uris=FU),
        "https://api.navitia.io/v1/coverage/sandbox/stop_areas/sa:1/departures?from_datetime=20260102T030405&duration=86400&depth=1&count=10&start_page=0&data_freshness=realtime&direction_type=all&forbidden_uris%5B%5D=line%3AA%26B",
    ),
    (
        "stop_schedules",
        "list_stop_schedules_by_region_id_and_path",
        ("sandbox", "stop_areas/sa:1"),
        lambda: request.StopScheduleRequest(from_datetime=DT, forbidden_uris=FU),
        "https://api.navitia.io/v1/coverage/sandbox/stop_areas/sa:1/stop_schedules?from_datetime=20260102T030405&duration=86400&depth=1&count=10&start_page=0&data_freshness=realtime&direction_type=all&forbidden_uris%5B%5D=line%3AA%26B",
    ),
    (
        "route_schedules",
        "list_route_schedules_by_region_id_and_path",
        ("sandbox", "lines/l:1"),
        lambda: request.RouteScheduleRequest(from_datetime=DT, forbidden_uris=FU),
        "https://api.navitia.io/v1/coverage/sandbox/lines/l:1/route_schedules?from_datetime=20260102T030405&duration=86400&depth=1&count=10&start_page=0&data_freshness=base_schedule&direction_type=all&forbidden_uris%5B%5D=line%3AA%26B",
    ),
    (
        "terminus_schedules",
        "list_terminus_schedules_by_region_id_and_path",
        ("sandbox", "stop_areas/sa:1"),
        lambda: request.TerminusScheduleRequest(from_datetime=DT, forbidden_uris=FU),
        "https://api.navitia.io/v1/coverage/sandbox/stop_areas/sa:1/terminus_schedules?from_datetime=20260102T030405&duration=86400&depth=1&count=10&start_page=0&data_freshness=realtime&direction_type=all&forbidden_uris%5B%5D=line%3AA%26B",
    ),
    (
        "equipment_reports",
        "list_equipment_reports",
        ("sandbox",),
        lambda: request.EquipmentReportRequest(filter="line.code=A&B"),
        "https://api.navitia.io/v1/coverage/sandbox/equipment_reports?count=10&depth=1&start_page=0&filter=line.code%3DA%26B",
    ),
    (
        "access_points",
        "list_access_points",
        ("sandbox",),
        lambda: request.AccessPointRequest(filter="line.code=A&B", forbidden_uris=FU),
        "https://api.navitia.io/v1/coverage/sandbox/access_points?count=25&depth=1&start_page=0&filter=line.code%3DA%26B&forbidden_uris%5B%5D=line%3AA%26B",
    ),
    (
        "access_points",
        "list_access_points_by_coordinates",
        (2.37, 48.84),
        lambda: request.AccessPointRequest(depth=2),
        "https://api.navitia.io/v1/coverage/2.37;48.84/access_points?count=25&depth=2&start_page=0",
    ),
    (
        "access_points",
        "list_access_points_with_resource_path",
        ("sandbox", "stop_points/sp:A B#1"),
        lambda: request.AccessPointRequest(),
        "https://api.navitia.io/v1/coverage/sandbox/stop_points/sp:A%20B%231/access_points?count=25&depth=1&start_page=0",
    ),
    (
        "access_points",
        "list_access_points_by_coordinates_with_resource_path",
        (2.37, 48.84, "lines/line:A?B"),
        lambda: request.AccessPointRequest(),
        "https://api.navitia.io/v1/coverage/2.37;48.84/lines/line:A%3FB/access_points?count=25&depth=1&start_page=0",
    ),
    (
        "access_points",
        "list_access_points_by_coordinates_only",
        (2.37, 48.84),
        lambda: request.AccessPointRequest(),
        "https://api.navitia.io/v1/coord/2.37;48.84/access_points?count=25&depth=1&start_page=0",
    ),
    (
        "direct_stop_points",
        "list_direct_stop_points",
        ("sandbox",),
        lambda: request.DirectStopPointRequest(
            stop_point_id="stop_point:A&B #1", line_id="line:A B"
        ),
        "https://api.navitia.io/v1/coverage/sandbox/direct_stop_points?stop_point_id=stop_point%3AA%26B+%231&line_id=line%3AA+B",
    ),
    (
        "direct_stop_points",
        "list_direct_stop_points",
        ("a/b",),
        lambda: request.DirectStopPointRequest("stop_point:1", "line:1"),
        "https://api.navitia.io/v1/coverage/a%2Fb/direct_stop_points?stop_point_id=stop_point%3A1&line_id=line%3A1",
    ),
    (
        "mobility_scenarios",
        "list_mobility_scenarios",
        ("sandbox",),
        lambda: request.MobilityScenarioRequest(),
        "https://api.navitia.io/v1/coverage/sandbox/mobility_scenarios",
    ),
    (
        "mobility_scenarios",
        "list_mobility_scenarios",
        ("a/b #1",),
        lambda: request.MobilityScenarioRequest(),
        "https://api.navitia.io/v1/coverage/a%2Fb%20%231/mobility_scenarios",
    ),
    (
        "freefloatings_nearby",
        "list_freefloatings_nearby",
        ("sandbox", 2.37, 48.84),
        lambda: request.FreefloatingsNearbyRequest(type=("bike", "scooter")),
        "https://api.navitia.io/v1/coverage/sandbox/coords/2.37;48.84/freefloatings_nearby?distance=500&count=10&start_page=0&type%5B%5D=bike&type%5B%5D=scooter",
    ),
    (
        "isochrones",
        "list_isochrones_with_region_id",
        ("sandbox",),
        lambda: request.IsochroneRequest(from_="2.37;48.84", start_datetime=DT),
        "https://api.navitia.io/v1/coverage/sandbox/isochrones?datetime=2026-01-02T03%3A04%3A05&from=2.37%3B48.84",
    ),
    (
        "isochrones",
        "list_isochrones",
        (),
        lambda: request.IsochroneRequest(
            to="2.37;48.84",
            start_datetime=DT,
            min_duration=600,
            max_duration=3600,
            forbidden_uris=FU,
        ),
        "https://api.navitia.io/v1/isochrones?datetime=2026-01-02T03%3A04%3A05&to=2.37%3B48.84&min_duration=600&max_duration=3600&forbidden_uris%5B%5D=line%3AA%26B",
    ),
    (
        "journeys",
        "list_journeys_with_region_id",
        ("sandbox",),
        lambda: request.JourneyRequest(from_="2.37;48.84", datetime_=DT),
        "https://api.navitia.io/v1/coverage/sandbox/journeys?datetime=2026-01-02T03%3A04%3A05&datetime_represents=departure&depth=1&min_nb_transfers=0&direct_path=indifferent&debug=False&free_radius_from=0&free_radius_to=0&timeframe_duration=0&is_journey_schedules=False&park_mode=none&from=2.37%3B48.84",
    ),
    (
        "places",
        "list_places",
        ("sandbox",),
        lambda: request.PlaceRequest(query="Rue A&B #2"),
        "https://api.navitia.io/v1/coverage/sandbox/places?q=Rue+A%26B+%232&type%5B%5D=stop_area&type%5B%5D=address&type%5B%5D=poi&type%5B%5D=administrative_region&depth=1&count=10",
    ),
    (
        "places",
        "list_places",
        ("sandbox",),
        lambda: request.PlaceRequest(
            query="velib",
            type=["poi"],
            poi_types=["poi_type:amenity:bicycle_rental"],
            from_lon_lat=(2.37, 48.84),
        ),
        "https://api.navitia.io/v1/coverage/sandbox/places?q=velib&type%5B%5D=poi&depth=1&count=10&poi_types%5B%5D=poi_type%3Aamenity%3Abicycle_rental&from=2.37%3B48.84",
    ),
    (
        "places",
        "list_global_places",
        (),
        lambda: request.PlaceRequest(query="Rue A&B #2"),
        "https://api.navitia.io/v1/places?q=Rue+A%26B+%232&type%5B%5D=stop_area&type%5B%5D=address&type%5B%5D=poi&type%5B%5D=administrative_region&depth=1&count=10",
    ),
    (
        "places_nearby",
        "list_objects_by_region_id_and_coordinates",
        ("sandbox", 2.37, 48.84),
        lambda: request.PlacesNearbyRequest(filter="line.code=A&B"),
        "https://api.navitia.io/v1/coverage/sandbox/coords/2.37;48.84/places_nearby?start_page=0&count=10&depth=1&type%5B%5D=stop_area&type%5B%5D=stop_point&type%5B%5D=poi&distance=500&add_poi_infos%5B%5D=bss_stands&add_poi_infos%5B%5D=car_park&filter=line.code%3DA%26B",
    ),
    (
        "places_nearby",
        "list_objects_by_region_id_and_path",
        ("sandbox", "stop_areas/stop_area:A"),
        lambda: request.PlacesNearbyRequest(admin_uri=["admin:fr:75056"]),
        "https://api.navitia.io/v1/coverage/sandbox/stop_areas/stop_area:A/places_nearby?start_page=0&count=10&depth=1&type%5B%5D=stop_area&type%5B%5D=stop_point&type%5B%5D=poi&distance=500&add_poi_infos%5B%5D=bss_stands&add_poi_infos%5B%5D=car_park&admin_uri%5B%5D=admin%3Afr%3A75056",
    ),
    (
        "places_nearby",
        "list_objects_by_coordinates",
        (2.3, 48.8, 2.37, 48.84),
        request.PlacesNearbyRequest,
        "https://api.navitia.io/v1/coverage/2.3;48.8/coords/2.37;48.84/places_nearby?start_page=0&count=10&depth=1&type%5B%5D=stop_area&type%5B%5D=stop_point&type%5B%5D=poi&distance=500&add_poi_infos%5B%5D=bss_stands&add_poi_infos%5B%5D=car_park",
    ),
    (
        "places_nearby",
        "list_objects_by_object_coordinates_only",
        (2.37, 48.84),
        request.PlacesNearbyRequest,
        "https://api.navitia.io/v1/coord/2.37;48.84/places_nearby?start_page=0&count=10&depth=1&type%5B%5D=stop_area&type%5B%5D=stop_point&type%5B%5D=poi&distance=500&add_poi_infos%5B%5D=bss_stands&add_poi_infos%5B%5D=car_park",
    ),
    (
        "pt_objects",
        "list_public_transport_objects",
        ("sandbox",),
        lambda: request.PublicTransportObjectRequest(query="A&B #1"),
        "https://api.navitia.io/v1/coverage/sandbox/pt_objects?q=A%26B+%231&type%5B%5D=network&type%5B%5D=commercial_mode&type%5B%5D=line&type%5B%5D=route&type%5B%5D=stop_area&depth=1",
    ),
    (
        "pt_objects",
        "list_public_transport_objects_by_resource_path",
        ("sandbox", "networks/network:A"),
        lambda: request.PublicTransportObjectRequest(
            query="A&B #1",
            type=["line"],
            disable_disruption=True,
            post_query_filter="line.code=A&B",
        ),
        "https://api.navitia.io/v1/coverage/sandbox/networks/network:A/pt_objects?q=A%26B+%231&type%5B%5D=line&depth=1&disable_disruption=True&filter=line.code%3DA%26B",
    ),
    (
        "coverage",
        "get_coverage_by_region_id",
        ("sandbox",),
        lambda: request.CoverageRequest(),
        "https://api.navitia.io/v1/coverage/sandbox?count=10&start_page=0",
    ),
    (
        "contributors",
        "list_contributors",
        ("sandbox",),
        lambda: request.ContributorRequest(),
        "https://api.navitia.io/v1/coverage/sandbox/contributors?count=10&start_page=0",
    ),
    (
        "datasets",
        "list_datasets",
        ("sandbox",),
        lambda: request.DatasetRequest(),
        "https://api.navitia.io/v1/coverage/sandbox/datasets?count=10&start_page=0",
    ),
    (
        "commercial_modes",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/commercial_modes?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
    (
        "companies",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/companies?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
    (
        "disruptions",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/disruptions?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
    (
        "lines",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/lines?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231&odt_level=all",
    ),
    (
        "networks",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/networks?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
    (
        "physical_modes",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/physical_modes?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
    (
        "routes",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/routes?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
    (
        "stop_areas",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/stop_areas?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
    (
        "stop_points",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/stop_points?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
    (
        "vehicle_journeys",
        "list_entity_collection_from_region",
        ("sandbox",),
        _pt_request,
        "https://api.navitia.io/v1/coverage/sandbox/vehicle_journeys?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&headsign=A%26B+%231",
    ),
]


@pytest.mark.parametrize(
    "client_name, method, args, build_request, expected_url", CASES
)
def test_client_sends_encoded_query(
    client_name: str,
    method: str,
    args: tuple[Any, ...],
    build_request: Callable[[], Any],
    expected_url: str,
) -> None:
    # Given
    client = getattr(NavitiaClient(auth_token="foobar"), client_name)

    # When: stop right after the request is built, before parsing
    with patch.object(
        type(client), "get_navitia_api", side_effect=RuntimeError
    ) as mock_get_navitia_api:
        with pytest.raises(RuntimeError):
            getattr(client, method)(*args, build_request())

    # Then
    mock_get_navitia_api.assert_called_once_with(expected_url)


# Reports take the request first, then the region: called by keyword here.
@pytest.mark.parametrize(
    "client_name, method, build_request, expected_url",
    [
        (
            "line_reports",
            "list_line_reports",
            lambda: request.LineReportRequest(forbidden_uris=FU),
            "https://api.navitia.io/v1/coverage/sandbox/line_reports?count=25&depth=1&forbidden_uris%5B%5D=line%3AA%26B",
        ),
        (
            "traffic_reports",
            "list_traffic_reports",
            lambda: request.TrafficReportRequest(forbidden_uris=FU),
            "https://api.navitia.io/v1/coverage/sandbox/traffic_reports?count=10&depth=1&forbidden_uris%5B%5D=line%3AA%26B",
        ),
    ],
)
def test_report_clients_send_region_and_doc_count(
    client_name: str,
    method: str,
    build_request: Callable[[], Any],
    expected_url: str,
) -> None:
    # Given
    client = getattr(NavitiaClient(auth_token="foobar"), client_name)

    # When: stop right after the request is built, before parsing
    with patch.object(
        type(client), "get_navitia_api", side_effect=RuntimeError
    ) as mock_get_navitia_api:
        with pytest.raises(RuntimeError):
            getattr(client, method)(request=build_request(), region_id="sandbox")

    # Then
    mock_get_navitia_api.assert_called_once_with(expected_url)


@pytest.mark.parametrize(
    "client_name, method, build_request",
    [
        ("line_reports", "list_line_reports", request.LineReportRequest),
        ("traffic_reports", "list_traffic_reports", request.TrafficReportRequest),
    ],
)
def test_report_clients_require_region_id(
    client_name: str, method: str, build_request: Callable[[], Any]
) -> None:
    # Given
    client = getattr(NavitiaClient(auth_token="foobar"), client_name)

    # When / Then: no request reaches /coverage/None
    with patch.object(type(client), "get_navitia_api") as mock_get_navitia_api:
        with pytest.raises(TypeError, match="region_id"):
            getattr(client, method)(build_request())
    mock_get_navitia_api.assert_not_called()


@pytest.mark.parametrize(
    "base_navitia_url", ["https://api.navitia.io/v1", "https://api.navitia.io/v1/"]
)
@pytest.mark.parametrize(
    "endpoint", ["coverage/sandbox/places", "/coverage/sandbox/places"]
)
def test_raw_client_sends_encoded_query(base_navitia_url: str, endpoint: str) -> None:
    # Given
    raw_client = RawClient("foobar", base_navitia_url)

    # When
    with patch.object(raw_client.session, "get") as mock_get:
        raw_client.call_api(endpoint, {"q": "A&B #1", "type[]": ("poi", "address")})

    # Then
    mock_get.assert_called_once_with(
        "https://api.navitia.io/v1/coverage/sandbox/places/?q=A%26B+%231&type%5B%5D=poi&type%5B%5D=address",
        timeout=30.0,
    )


@pytest.mark.parametrize(
    "request_cls",
    [
        request.ArrivalRequest,
        request.DepartureRequest,
        request.StopScheduleRequest,
        request.RouteScheduleRequest,
        request.TerminusScheduleRequest,
    ],
)
def test_from_datetime_keeps_utc_offset(request_cls: Any) -> None:
    aware = DT.replace(tzinfo=timezone(timedelta(hours=1)))
    assert request_cls(from_datetime=aware).to_filters()["from_datetime"] == (
        "20260102T030405+0100"
    )


def test_place_and_freefloatings_requests_paging_sent() -> None:
    # Given
    place_request = request.PlaceRequest(query="gare", count=3)
    freefloatings_request = request.FreefloatingsNearbyRequest(count=3, start_page=2)

    # When / Then
    assert place_request.to_filters()["count"] == 3
    assert freefloatings_request.to_filters()["start_page"] == 2


def test_vehicle_journey_request_positional_arg_raises_type_error() -> None:
    with pytest.raises(TypeError):
        VehicleJourneyRequest(10)  # type: ignore


def test_base_pt_fields_can_be_set_and_reach_the_query() -> None:
    # Given
    client = NavitiaClient(auth_token="foobar").lines
    line_request = LineRequest(
        count=3,
        start_page=2,
        depth=2,
        odt="zonal",
        distance=50,
        headsign="A&B",
        since="20260102T030405",
        until="20260103T030405",
        disable_geojson=True,
        disable_disruption=True,
        filter="line.code=A&B #1",
    )

    # When
    with patch.object(
        type(client), "get_navitia_api", side_effect=RuntimeError
    ) as mock_get_navitia_api:
        with pytest.raises(RuntimeError):
            client.list_entity_collection_from_region("sandbox", line_request)

    # Then
    mock_get_navitia_api.assert_called_once_with(
        "https://api.navitia.io/v1/coverage/sandbox/lines?start_page=2&count=3&depth=2&disable_geojson=True&distance=50&headsign=A%26B&since=20260102T030405&until=20260103T030405&disable_disruption=True&filter=line.code%3DA%26B+%231&odt_level=zonal"
    )


@pytest.mark.parametrize(
    "method, args, path",
    [
        ("get_entity_by_id", ("sandbox", "line:1"), "sandbox/lines/line:1"),
        ("list_entity_collection_from_coordinates", (2.37, 48.84), "2.37;48.84/lines"),
        (
            "get_entity_by_id_and_coordinates",
            (2.37, 48.84, "line:1"),
            "2.37;48.84/lines/line:1",
        ),
        (
            "list_entity_collection_from_parent",
            ("sandbox", "networks", "network:1"),
            "sandbox/networks/network:1/lines",
        ),
    ],
)
def test_every_lines_route_sends_odt_level(
    method: str, args: tuple[Any, ...], path: str
) -> None:
    # Given
    client = NavitiaClient(auth_token="foobar").lines

    # When
    with patch.object(
        type(client), "get_navitia_api", side_effect=RuntimeError
    ) as mock_get_navitia_api:
        with pytest.raises(RuntimeError):
            getattr(client, method)(*args, LineRequest(odt="scheduled"))

    # Then
    mock_get_navitia_api.assert_called_once_with(
        f"https://api.navitia.io/v1/coverage/{path}?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&odt_level=scheduled"
    )


def test_vehicle_journeys_send_data_freshness_when_set() -> None:
    # Given
    client = NavitiaClient(auth_token="foobar").vehicle_journeys
    vj_request = VehicleJourneyRequest(data_freshness="realtime")

    # When
    with patch.object(
        type(client), "get_navitia_api", side_effect=RuntimeError
    ) as mock_get_navitia_api:
        with pytest.raises(RuntimeError):
            client.list_entity_collection_from_region("sandbox", vj_request)

    # Then
    mock_get_navitia_api.assert_called_once_with(
        "https://api.navitia.io/v1/coverage/sandbox/vehicle_journeys?start_page=0&count=10&depth=1&disable_geojson=False&distance=200&data_freshness=realtime"
    )


def test_base_count_and_start_page_can_be_set() -> None:
    journey_request = request.JourneyRequest(from_="2.37;48.84", count=3)
    place_request = request.PlaceRequest("A", count=5, start_page=1)

    assert journey_request.to_filters()["count"] == 3
    assert (place_request.query, place_request.count) == ("A", 5)
    assert place_request.start_page == 1


# PT referential nested access (Navitia doc, "Public Transportation Objects",
# e.g. /coverage/sandbox/lines/line:RAT:M1/routes): every segment is encoded.
@pytest.mark.parametrize(
    "client_name, collection",
    [
        ("commercial_modes", "commercial_modes"),
        ("companies", "companies"),
        ("disruptions", "disruptions"),
        ("lines", "lines"),
        ("networks", "networks"),
        ("physical_modes", "physical_modes"),
        ("routes", "routes"),
        ("stop_areas", "stop_areas"),
        ("stop_points", "stop_points"),
        ("vehicle_journeys", "vehicle_journeys"),
    ],
)
def test_pt_ref_nested_path_encodes_segments(client_name: str, collection: str) -> None:
    # Given
    client = getattr(NavitiaClient(auth_token="foobar"), client_name)

    # When
    with patch.object(
        type(client), "get_navitia_api", side_effect=RuntimeError
    ) as mock_get_navitia_api:
        with pytest.raises(RuntimeError):
            client.list_entity_collection_from_parent(
                "my region", "stop_areas", "sa:A&B/../#1?x", BasePTEntityRequest()
            )

    # Then
    odt_level = "&odt_level=all" if collection == "lines" else ""
    mock_get_navitia_api.assert_called_once_with(
        "https://api.navitia.io/v1/coverage/my%20region/stop_areas/"
        f"sa:A%26B%2F..%2F%231%3Fx/{collection}?start_page=0&count=10&depth=1"
        f"&disable_geojson=False&distance=200{odt_level}"
    )


def _path_methods() -> list[tuple[str, str]]:
    """Every client method that puts a caller-supplied string in the URL path."""
    names = ("region_id", "resource_path", "object_id", "parent_id", "id", "dataset_id")
    client = NavitiaClient(auth_token="foobar")
    return [
        (client_name, method_name)
        for client_name, prop in vars(NavitiaClient).items()
        if isinstance(prop, property) and client_name != "raw"
        for method_name, method in inspect.getmembers(
            type(getattr(client, client_name)), inspect.isfunction
        )
        if not method_name.startswith("_")
        and set(names) & set(inspect.signature(method).parameters)
    ]


PATH_VALUES = {
    "region_id": "my region",
    "resource_path": "stop_areas/sa:A#1",
    "object_id": "sa:A#1",
    "parent_id": "sa:A#1",
    "id": "sa:A#1",
    "dataset_id": "sa:A#1",
    "parent_collection": "stop_areas",
}


def _path_kwargs(method: Callable[..., Any], **overrides: str) -> dict[str, Any]:
    kwargs: dict[str, Any] = {}
    for name, param in inspect.signature(method).parameters.items():
        if name in PATH_VALUES:
            kwargs[name] = overrides.get(name, PATH_VALUES[name])
        elif name == "request":
            kwargs[name] = MagicMock(**{"to_filters.return_value": {}})
        elif param.annotation is float:
            kwargs[name] = 2.37
    return kwargs


def _sent_path(method: Callable[..., Any], kwargs: dict[str, Any]) -> str:
    with patch.object(
        type(getattr(method, "__self__")), "get_navitia_api", side_effect=RuntimeError
    ) as mock_get_navitia_api:
        with pytest.raises(RuntimeError):
            method(**kwargs)
    return mock_get_navitia_api.call_args.args[0].split("?")[0]


@pytest.mark.parametrize("client_name, method_name", _path_methods())
def test_client_encodes_path_segments(client_name: str, method_name: str) -> None:
    # Given: path values with characters that must not reach the URL raw
    client = getattr(NavitiaClient(auth_token="foobar"), client_name)
    method = getattr(client, method_name)
    kwargs = _path_kwargs(method)

    # When
    path = _sent_path(method, kwargs)

    # Then: '/' inside resource_path stays a separator, the rest is encoded
    assert " " not in path and "#" not in path
    if "region_id" in kwargs:
        assert "/coverage/my%20region/" in path + "/"
    if {"resource_path", "object_id", "parent_id", "id", "dataset_id"} & set(kwargs):
        assert "sa:A%231" in path
    if "resource_path" in kwargs:
        assert "/stop_areas/sa:A%231" in path


RESOURCE_PATH_METHODS = [
    (client_name, method_name)
    for client_name, method_name in _path_methods()
    if "resource_path"
    in inspect.signature(
        getattr(getattr(NavitiaClient(auth_token="foobar"), client_name), method_name)
    ).parameters
]


@pytest.mark.parametrize("client_name, method_name", RESOURCE_PATH_METHODS)
@pytest.mark.parametrize(
    "resource_path",
    ["/lines/l:B", "lines/l:B/", "//lines/l:B//"],
)
def test_resource_path_leading_and_trailing_slashes_are_stripped(
    client_name: str, method_name: str, resource_path: str
) -> None:
    # Given
    method = getattr(
        getattr(NavitiaClient(auth_token="foobar"), client_name), method_name
    )

    # When
    path = _sent_path(method, _path_kwargs(method, resource_path=resource_path))

    # Then: same URL as without the slashes, and the path really was used
    assert path == _sent_path(method, _path_kwargs(method, resource_path="lines/l:B"))
    assert "/lines/l:B/" in path


@pytest.mark.parametrize("client_name, method_name", RESOURCE_PATH_METHODS)
@pytest.mark.parametrize(
    "resource_path", ["/", "//", "lines//l1", "lines/../x", "lines/./x", "/../x/"]
)
def test_resource_path_with_bad_inner_segment_raises(
    client_name: str, method_name: str, resource_path: str
) -> None:
    # Given
    method = getattr(
        getattr(NavitiaClient(auth_token="foobar"), client_name), method_name
    )
    kwargs = _path_kwargs(method, resource_path=resource_path)

    # When / Then
    with patch.object(type(getattr(method, "__self__")), "get_navitia_api") as mock:
        with pytest.raises(ValueError):
            method(**kwargs)
    mock.assert_not_called()


@pytest.mark.parametrize(
    ("kwargs", "timeout"),
    [({}, 30.0), ({"timeout": None}, None), ({"timeout": 4.5}, 4.5)],
)
def test_navitia_client_timeout_reaches_session_get(
    kwargs: dict[str, Any], timeout: float | None
) -> None:
    # Given
    navitia_client = NavitiaClient("foobar", **kwargs)
    coverage, raw = navitia_client.coverage, navitia_client.raw

    # When
    with patch.object(
        navitia_client.http_client, "get", side_effect=[RuntimeError, None]
    ) as session_get:
        with pytest.raises(RuntimeError):
            coverage.list_covered_areas(request.CoverageRequest())
        raw.call_api("coverage", {})

    # Then: both send through the shared client, each with the timeout
    assert [call.kwargs for call in session_get.call_args_list] == [
        {"timeout": timeout},
        {"timeout": timeout},
    ]


JOURNEY_UNSET_BY_DEFAULT = (
    "traveler_type",
    "data_freshness",
    "language",
    "min_nb_journeys",
    "max_nb_journeys",
    "count",
    # Navitia fills these from the coverage settings or the traveler_type profile.
    "max_duration_to_pt",
    "walking_speed",
    "bike_speed",
    "bss_speed",
    "car_speed",
    "max_nb_transfers",
    "max_duration",
    "wheelchair",
)


def _journeys_query(journey_request: request.JourneyRequest) -> dict[str, list[str]]:
    client = NavitiaClient(auth_token="foobar").journeys
    with patch.object(
        type(client), "get_navitia_api", side_effect=RuntimeError
    ) as mock_get_navitia_api:
        with pytest.raises(RuntimeError):
            client.list_journeys_with_region_id("sandbox", journey_request)
    url = mock_get_navitia_api.call_args.args[0]
    return parse_qs(urlsplit(url).query, keep_blank_values=True)


def test_journeys_default_request_leaves_navitia_defaults_unset() -> None:
    # Given / When
    query = _journeys_query(request.JourneyRequest(from_="a", datetime_=DT))

    # Then
    assert not set(JOURNEY_UNSET_BY_DEFAULT) & query.keys()


def test_journeys_send_navitia_defaulted_fields_when_set() -> None:
    # Given / When
    query = _journeys_query(
        request.JourneyRequest(
            from_="a",
            datetime_=DT,
            traveler_type="slow_walker",
            data_freshness="realtime",
            language="en-GB",
            min_nb_journeys=2,
            max_nb_journeys=5,
            count=3,
            max_duration_to_pt=600,
            walking_speed=1.5,
            bike_speed=5.0,
            bss_speed=4.5,
            car_speed=11.11,
            max_nb_transfers=2,
            max_duration=3600,
            wheelchair=True,
        )
    )

    # Then
    assert {key: query[key] for key in JOURNEY_UNSET_BY_DEFAULT} == {
        "traveler_type": ["slow_walker"],
        "data_freshness": ["realtime"],
        "language": ["en-GB"],
        "min_nb_journeys": ["2"],
        "max_nb_journeys": ["5"],
        "count": ["3"],
        "max_duration_to_pt": ["600"],
        "walking_speed": ["1.5"],
        "bike_speed": ["5.0"],
        "bss_speed": ["4.5"],
        "car_speed": ["11.11"],
        "max_nb_transfers": ["2"],
        "max_duration": ["3600"],
        "wheelchair": ["True"],
    }


def test_journeys_send_wheelchair_false_when_set() -> None:
    # Given / When
    query = _journeys_query(
        request.JourneyRequest(from_="a", datetime_=DT, wheelchair=False)
    )

    # Then: an explicit False still overrides traveler_type=wheelchair
    assert query["wheelchair"] == ["False"]
