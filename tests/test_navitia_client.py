from typing import Any

import httpx
import pytest

import navitia_client.client.apis.api_base_client as sync_api_base_client
from navitia_client.client.apis.arrival_apis import ArrivalApiClient
from navitia_client.client.apis.contributors_apis import ContributorsApiClient
from navitia_client.client.apis.coverage_apis import CoverageApiClient
from navitia_client.client.apis.datasets_apis import DatasetsApiClient
from navitia_client.client.apis.departure_apis import DepartureApiClient
from navitia_client.client.apis.access_point_apis import AccessPointsApiClient
from navitia_client.client.apis.direct_stop_point_apis import DirectStopPointsApiClient
from navitia_client.client.apis.mobility_scenario_apis import (
    MobilityScenariosApiClient,
)
from navitia_client.client.apis.equipment_report_apis import EquipmentReportsApiClient
from navitia_client.client.apis.freefloatings_nearby_apis import (
    FreefloatingsNearbyApiClient,
)
from navitia_client.client.apis.inverted_geocoding_apis import (
    InvertedGeocodingApiClient,
)
from navitia_client.client.apis.isochrone_apis import IsochronesApiClient
from navitia_client.client.apis.journeys_apis import JourneyApiClient
from navitia_client.client.apis.line_report_apis import LineReportsApiClient
from navitia_client.client.apis.place_apis import PlacesApiClient
from navitia_client.client.apis.places_nearby_apis import PlacesNearbyApiClient
from navitia_client.client.apis.public_transport_objects_apis import (
    PublicTransportObjectsApiClient,
)
from navitia_client.client.apis.public_transportation_apis import (
    CommercialModeApiClient,
    CompanyApiClient,
    DisruptionApiClient,
    LineApiClient,
    NetworkApiClient,
    PhysicalModeApiClient,
    RouteApiClient,
    StopAreaApiClient,
    VehicleJourneyApiClient,
)
from navitia_client.client.apis.public_transportation_apis.stop_point_apis import (
    StopPointApiClient,
)
from navitia_client.client.apis.route_schedules_apis import RouteSchedulesApiClient
from navitia_client.client.apis.stop_schedules_apis import StopSchedulesApiClient
from navitia_client.client.apis.terminus_schedules_apis import (
    TerminusSchedulesApiClient,
)
from navitia_client.client.apis.traffic_report_apis import TrafficReportsApiClient
from navitia_client.client.raw.raw_client import RawClient
from navitia_client.client.navitia_client import NavitiaClient


@pytest.fixture
def navitia_client():
    auth_token = "test_token"
    base_navitia_url = "http://api.navitia.io/v1/"
    return NavitiaClient(auth_token=auth_token, base_navitia_url=base_navitia_url)


def test_coverage_client(navitia_client):
    assert isinstance(navitia_client.coverage, CoverageApiClient)


def test_datasets_client(navitia_client):
    assert isinstance(navitia_client.datasets, DatasetsApiClient)


def test_contributors_client(navitia_client):
    assert isinstance(navitia_client.contributors, ContributorsApiClient)


def test_networks_client(navitia_client):
    assert isinstance(navitia_client.networks, NetworkApiClient)


def test_companies_client(navitia_client):
    assert isinstance(navitia_client.companies, CompanyApiClient)


def test_commercial_modes_client(navitia_client):
    assert isinstance(navitia_client.commercial_modes, CommercialModeApiClient)


def test_physical_modes_client(navitia_client):
    assert isinstance(navitia_client.physical_modes, PhysicalModeApiClient)


def test_stop_areas_client(navitia_client):
    assert isinstance(navitia_client.stop_areas, StopAreaApiClient)


def test_stop_points_client(navitia_client):
    assert isinstance(navitia_client.stop_points, StopPointApiClient)


def test_lines_client(navitia_client):
    assert isinstance(navitia_client.lines, LineApiClient)


def test_routes_client(navitia_client):
    assert isinstance(navitia_client.routes, RouteApiClient)


def test_disruptions_client(navitia_client):
    assert isinstance(navitia_client.disruptions, DisruptionApiClient)


def test_vehicle_journeys_client(navitia_client):
    assert isinstance(navitia_client.vehicle_journeys, VehicleJourneyApiClient)


def test_pt_objects_client(navitia_client):
    assert isinstance(navitia_client.pt_objects, PublicTransportObjectsApiClient)


def test_places_client(navitia_client):
    assert isinstance(navitia_client.places, PlacesApiClient)


def test_places_nearby_client(navitia_client):
    assert isinstance(navitia_client.places_nearby, PlacesNearbyApiClient)


def test_inverted_geocoding_client(navitia_client):
    assert isinstance(navitia_client.inverted_geocoding, InvertedGeocodingApiClient)


def test_route_schedules_client(navitia_client):
    assert isinstance(navitia_client.route_schedules, RouteSchedulesApiClient)


def test_stop_schedules_client(navitia_client):
    assert isinstance(navitia_client.stop_schedules, StopSchedulesApiClient)


def test_terminus_schedules_client(navitia_client):
    assert isinstance(navitia_client.terminus_schedules, TerminusSchedulesApiClient)


def test_departures_client(navitia_client):
    assert isinstance(navitia_client.departures, DepartureApiClient)


def test_arrivals_client(navitia_client):
    assert isinstance(navitia_client.arrivals, ArrivalApiClient)


def test_line_reports_client(navitia_client):
    assert isinstance(navitia_client.line_reports, LineReportsApiClient)


def test_traffic_reports_client(navitia_client):
    assert isinstance(navitia_client.traffic_reports, TrafficReportsApiClient)


def test_equipment_reports_client(navitia_client):
    assert isinstance(navitia_client.equipment_reports, EquipmentReportsApiClient)


def test_access_points_client(navitia_client):
    assert isinstance(navitia_client.access_points, AccessPointsApiClient)


def test_direct_stop_points_client(navitia_client):
    assert isinstance(navitia_client.direct_stop_points, DirectStopPointsApiClient)


def test_mobility_scenarios_client(navitia_client):
    assert isinstance(navitia_client.mobility_scenarios, MobilityScenariosApiClient)


def test_freefloatings_nearby_client(navitia_client):
    assert isinstance(navitia_client.freefloatings_nearby, FreefloatingsNearbyApiClient)


def test_journeys_client(navitia_client):
    assert isinstance(navitia_client.journeys, JourneyApiClient)


def test_isochrones_client(navitia_client):
    assert isinstance(navitia_client.isochrones, IsochronesApiClient)


def test_raw_client(navitia_client):
    assert isinstance(navitia_client.raw, RawClient)


def _client_properties() -> list[str]:
    return [
        name
        for name, value in vars(NavitiaClient).items()
        if isinstance(value, property)
    ]


def test_every_client_shares_one_http_client(navitia_client):
    # When
    sessions = [getattr(navitia_client, name).session for name in _client_properties()]

    # Then
    assert "raw" in _client_properties()
    assert all(session is navitia_client.http_client for session in sessions)


def test_shared_http_client_sends_token_and_follows_redirects():
    # Given
    client = NavitiaClient(auth_token="foobar", timeout=7)

    # Then
    assert client.http_client.headers["Authorization"] == "foobar"
    assert client.http_client.follow_redirects is True
    assert client.journeys.timeout == 7
    assert client.raw.timeout == 7


def test_http_client_is_not_in_repr_nor_equality():
    # Given
    client = NavitiaClient(auth_token="foobar")

    # Then
    assert client == NavitiaClient(auth_token="foobar")
    assert "http_client" not in repr(client)
    assert "foobar" not in repr(client)


def test_close_closes_the_http_client(navitia_client):
    # When
    navitia_client.close()

    # Then
    assert navitia_client.http_client.is_closed


def test_context_manager_closes_the_http_client():
    # When
    with NavitiaClient(auth_token="foobar") as client:
        # Then
        assert isinstance(client, NavitiaClient)
        assert not client.http_client.is_closed
    assert client.http_client.is_closed


def _record_http_client_kwargs(
    monkeypatch: pytest.MonkeyPatch,
) -> list[dict[str, object]]:
    # Records what build_http_client passes, rather than reading httpx internals.
    calls: list[dict[str, object]] = []

    def record(**kwargs: Any) -> httpx.Client:
        calls.append(kwargs)
        return httpx.Client(**kwargs)

    monkeypatch.setattr(sync_api_base_client, "Client", record)
    return calls


def test_default_client_keeps_httpx_default_pool_limits(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Given
    calls = _record_http_client_kwargs(monkeypatch)

    # When
    client = NavitiaClient("foobar")

    # Then: no limits argument, so httpx applies its own defaults
    assert client.limits is None
    assert len(calls) == 1
    assert "limits" not in calls[0]


def test_limits_reach_the_shared_http_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Given
    calls = _record_http_client_kwargs(monkeypatch)
    limits = httpx.Limits(max_connections=5, max_keepalive_connections=2)

    # When
    client = NavitiaClient("foobar", "https://example.org/v1/", 7, limits)

    # Then
    assert client.base_navitia_url == "https://example.org/v1/"
    assert client.timeout == 7
    assert client.limits is limits
    assert len(calls) == 1
    assert calls[0]["limits"] is limits
    assert all(
        getattr(client, name).session is client.http_client
        for name in _client_properties()
    )
