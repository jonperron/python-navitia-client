from dataclasses import dataclass, field
from typing import Self

from httpx import AsyncClient, Limits

from navitia_client.client.aio.apis.access_point_apis import AsyncAccessPointsApiClient
from navitia_client.client.aio.apis.api_base_client import (
    DEFAULT_TIMEOUT,
    build_http_client,
)
from navitia_client.client.aio.apis.arrival_apis import AsyncArrivalApiClient
from navitia_client.client.aio.apis.contributors_apis import AsyncContributorsApiClient
from navitia_client.client.aio.apis.coverage_apis import AsyncCoverageApiClient
from navitia_client.client.aio.apis.datasets_apis import AsyncDatasetsApiClient
from navitia_client.client.aio.apis.departure_apis import AsyncDepartureApiClient
from navitia_client.client.aio.apis.direct_stop_point_apis import (
    AsyncDirectStopPointsApiClient,
)
from navitia_client.client.aio.apis.equipment_report_apis import (
    AsyncEquipmentReportsApiClient,
)
from navitia_client.client.aio.apis.freefloatings_nearby_apis import (
    AsyncFreefloatingsNearbyApiClient,
)
from navitia_client.client.aio.apis.inverted_geocoding_apis import (
    AsyncInvertedGeocodingApiClient,
)
from navitia_client.client.aio.apis.isochrone_apis import AsyncIsochronesApiClient
from navitia_client.client.aio.apis.journeys_apis import AsyncJourneyApiClient
from navitia_client.client.aio.apis.line_report_apis import AsyncLineReportsApiClient
from navitia_client.client.aio.apis.mobility_scenario_apis import (
    AsyncMobilityScenariosApiClient,
)
from navitia_client.client.aio.apis.place_apis import AsyncPlacesApiClient
from navitia_client.client.aio.apis.places_nearby_apis import AsyncPlacesNearbyApiClient
from navitia_client.client.aio.apis.public_transport_objects_apis import (
    AsyncPublicTransportObjectsApiClient,
)
from navitia_client.client.aio.apis.public_transportation_apis import (
    AsyncCommercialModeApiClient,
    AsyncCompanyApiClient,
    AsyncDisruptionApiClient,
    AsyncLineApiClient,
    AsyncNetworkApiClient,
    AsyncPhysicalModeApiClient,
    AsyncRouteApiClient,
    AsyncStopAreaApiClient,
    AsyncVehicleJourneyApiClient,
)
from navitia_client.client.aio.apis.public_transportation_apis.stop_point_apis import (
    AsyncStopPointApiClient,
)
from navitia_client.client.aio.apis.route_schedules_apis import (
    AsyncRouteSchedulesApiClient,
)
from navitia_client.client.aio.apis.stop_schedules_apis import (
    AsyncStopSchedulesApiClient,
)
from navitia_client.client.aio.apis.terminus_schedules_apis import (
    AsyncTerminusSchedulesApiClient,
)
from navitia_client.client.aio.apis.traffic_report_apis import (
    AsyncTrafficReportsApiClient,
)
from navitia_client.client.aio.raw.raw_client import AsyncRawClient

BASE_NAVITIA_URL: str = "https://api.navitia.io/v1/"


@dataclass
class AsyncNavitiaClient:
    """
    Navitia API client for accessing various endpoints.

    Its connection pool must not be shared across a fork: create the client in
    each process after the fork, and close it there.

    Attributes
    ----------
    auth_token : str
        Authorization token for accessing the API, read once when the client
        is built: to change it, build a new AsyncNavitiaClient.
    base_navitia_url : str
        Base URL of the Navitia API.
    timeout : float | None
        Seconds to wait for the server on each request (default 30); None
        waits forever.
    limits : httpx.Limits | None
        Connection pool limits of the shared HTTP client; None (default) keeps
        the httpx defaults (100 connections, 20 keep-alive).
    http_client : httpx.AsyncClient
        HTTP client shared by every API client, built from auth_token. Close
        it with aclose(), or let `async with` close it.

    Methods
    -------
    aclose() -> None:
        Close the shared HTTP client.
    coverage -> AsyncCoverageApiClient:
        Get an instance of AsyncCoverageApiClient for accessing coverage-related endpoints.
    datasets -> AsyncDatasetsApiClient:
        Get an instance of AsyncDatasetsApiClient for accessing dataset-related endpoints.
    contributors -> AsyncContributorsApiClient:
        Get an instance of AsyncContributorsApiClient for accessing contributor-related endpoints.
    networks -> AsyncNetworkApiClient:
        Get an instance of AsyncNetworkApiClient for accessing network-related endpoints.
    companies -> AsyncCompanyApiClient:
        Get an instance of AsyncCompanyApiClient for accessing company-related endpoints.
    commercial_modes -> AsyncCommercialModeApiClient:
        Get an instance of AsyncCommercialModeApiClient for accessing commercial mode-related endpoints.
    physical_modes -> AsyncPhysicalModeApiClient:
        Get an instance of AsyncPhysicalModeApiClient for accessing physical mode-related endpoints.
    stop_areas -> AsyncStopAreaApiClient:
        Get an instance of AsyncStopAreaApiClient for accessing stop area-related endpoints.
    stop_points -> AsyncStopPointApiClient:
        Get an instance of AsyncStopPointApiClient for accessing stop point-related endpoints.
    lines -> AsyncLineApiClient:
        Get an instance of AsyncLineApiClient for accessing line-related endpoints.
    routes -> AsyncRouteApiClient:
        Get an instance of AsyncRouteApiClient for accessing route-related endpoints.
    disruptions -> AsyncDisruptionApiClient:
        Get an instance of AsyncDisruptionApiClient for accessing disruption-related endpoints.
    vehicle_journeys -> AsyncVehicleJourneyApiClient:
        Get an instance of AsyncVehicleJourneyApiClient for accessing vehicle journey-related endpoints.
    pt_objects -> AsyncPublicTransportObjectsApiClient:
        Get an instance of AsyncPublicTransportObjectsApiClient for accessing public transport object-related endpoints.
    places -> AsyncPlacesApiClient:
        Get an instance of AsyncPlacesApiClient for accessing places-related endpoints.
    places_nearby -> AsyncPlacesNearbyApiClient:
        Get an instance of AsyncPlacesNearbyApiClient for accessing nearby places-related endpoints.
    inverted_geocoding -> AsyncInvertedGeocodingApiClient:
        Get an instance of AsyncInvertedGeocodingApiClient for accessing inverted geocoding-related endpoints.
    route_schedules -> AsyncRouteSchedulesApiClient:
        Get an instance of AsyncRouteSchedulesApiClient for accessing route schedules-related endpoints.
    stop_schedules -> AsyncStopSchedulesApiClient:
        Get an instance of AsyncStopSchedulesApiClient for accessing stop schedules-related endpoints.
    terminus_schedules -> AsyncTerminusSchedulesApiClient:
        Get an instance of AsyncTerminusSchedulesApiClient for accessing terminus schedules-related endpoints.
    departures -> AsyncDepartureApiClient:
        Get an instance of AsyncDepartureApiClient for accessing departure-related endpoints.
    arrivals -> AsyncArrivalApiClient:
        Get an instance of AsyncArrivalApiClient for accessing arrival-related endpoints.
    line_reports -> AsyncLineReportsApiClient:
        Get an instance of AsyncLineReportsApiClient for accessing line reports-related endpoints.
    traffic_reports -> AsyncTrafficReportsApiClient:
        Get an instance of AsyncTrafficReportsApiClient for accessing traffic reports-related endpoints.
    equipment_reports -> AsyncEquipmentReportsApiClient:
        Get an instance of AsyncEquipmentReportsApiClient for accessing equipment reports-related endpoints.
    freefloatings_nearby -> AsyncFreefloatingsNearbyApiClient:
        Get an instance of AsyncFreefloatingsNearbyApiClient for accessing freefloatings nearby-related endpoints.
    access_points -> AsyncAccessPointsApiClient:
        Get an instance of AsyncAccessPointsApiClient for accessing access points-related endpoints.
    direct_stop_points -> AsyncDirectStopPointsApiClient:
        Get an instance of AsyncDirectStopPointsApiClient for accessing direct stop points-related endpoints.
    mobility_scenarios -> AsyncMobilityScenariosApiClient:
        Get an instance of AsyncMobilityScenariosApiClient for accessing mobility scenarios-related endpoints.
    journeys -> AsyncJourneyApiClient:
        Get an instance of AsyncJourneyApiClient for accessing journey-related endpoints.
    isochrones -> AsyncIsochronesApiClient:
        Get an instance of AsyncIsochronesApiClient for accessing isochrone-related endpoints.
    """

    auth_token: str = field(repr=False)
    base_navitia_url: str = BASE_NAVITIA_URL
    timeout: float | None = DEFAULT_TIMEOUT
    limits: Limits | None = None
    http_client: AsyncClient = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        self.http_client = build_http_client(self.auth_token, limits=self.limits)

    async def aclose(self) -> None:
        """Close the HTTP connections shared by every API client."""
        await self.http_client.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()

    @property
    def coverage(self) -> AsyncCoverageApiClient:
        """Get an instance of AsyncCoverageApiClient for accessing coverage-related endpoints."""
        return AsyncCoverageApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def datasets(self) -> AsyncDatasetsApiClient:
        """Get an instance of AsyncDatasetsApiClient for accessing dataset-related endpoints."""
        return AsyncDatasetsApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def contributors(self) -> AsyncContributorsApiClient:
        """Get an instance of AsyncContributorsApiClient for accessing contributor-related endpoints."""
        return AsyncContributorsApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def networks(self) -> AsyncNetworkApiClient:
        """Get an instance of AsyncNetworkApiClient for accessing network-related endpoints."""
        return AsyncNetworkApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def companies(self) -> AsyncCompanyApiClient:
        """Get an instance of AsyncCompanyApiClient for accessing company-related endpoints."""
        return AsyncCompanyApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def commercial_modes(self) -> AsyncCommercialModeApiClient:
        """Get an instance of AsyncCommercialModeApiClient for accessing commercial mode-related endpoints."""
        return AsyncCommercialModeApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def physical_modes(self) -> AsyncPhysicalModeApiClient:
        """Get an instance of AsyncPhysicalModeApiClient for accessing physical mode-related endpoints."""
        return AsyncPhysicalModeApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def stop_areas(self) -> AsyncStopAreaApiClient:
        """Get an instance of AsyncStopAreaApiClient for accessing stop area-related endpoints."""
        return AsyncStopAreaApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def stop_points(self) -> AsyncStopPointApiClient:
        """Get an instance of AsyncStopPointApiClient for accessing stop point-related endpoints."""
        return AsyncStopPointApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def lines(self) -> AsyncLineApiClient:
        """Get an instance of AsyncLineApiClient for accessing line-related endpoints."""
        return AsyncLineApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def routes(self) -> AsyncRouteApiClient:
        """Get an instance of AsyncRouteApiClient for accessing route-related endpoints."""
        return AsyncRouteApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def disruptions(self) -> AsyncDisruptionApiClient:
        """Get an instance of AsyncDisruptionApiClient for accessing disruption-related endpoints."""
        return AsyncDisruptionApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def vehicle_journeys(self) -> AsyncVehicleJourneyApiClient:
        """Get an instance of AsyncVehicleJourneyApiClient for accessing vehicle-related endpoints."""
        return AsyncVehicleJourneyApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def pt_objects(self) -> AsyncPublicTransportObjectsApiClient:
        """Get an instance of AsyncPublicTransportObjectsApiClient for accessing public-transport-related endpoints."""
        return AsyncPublicTransportObjectsApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def places(self) -> AsyncPlacesApiClient:
        """Get an instance of AsyncPlacesApiClient for accessing places-related endpoints"""
        return AsyncPlacesApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def places_nearby(self) -> AsyncPlacesNearbyApiClient:
        """Get an instance of AsyncPlacesNearbyApiClient for accessing nearby-places-related endpoints."""
        return AsyncPlacesNearbyApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def inverted_geocoding(self) -> AsyncInvertedGeocodingApiClient:
        """Get an instance of AsyncInvertedGeocodingApiClient for accessing inverted-geocoding-related endpoints."""
        return AsyncInvertedGeocodingApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def route_schedules(self) -> AsyncRouteSchedulesApiClient:
        """Get an instance of AsyncRouteSchedulesApiClient for accessing routes-related endpoints."""
        return AsyncRouteSchedulesApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def stop_schedules(self) -> AsyncStopSchedulesApiClient:
        """Get an instance of AsyncStopSchedulesApiClient for accessing stop-schedules-related endpoints."""
        return AsyncStopSchedulesApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def terminus_schedules(self) -> AsyncTerminusSchedulesApiClient:
        """Get an instance of AsyncTerminusSchedulesApiClient for accessing terminate-schedules-related endpoints."""
        return AsyncTerminusSchedulesApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def departures(self) -> AsyncDepartureApiClient:
        """Get an instance of AsyncDepartureApiClient for accessing departures-related endpoints."""
        return AsyncDepartureApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def arrivals(self) -> AsyncArrivalApiClient:
        """Get an instance of AsyncArrivalApiClient for accessing arrivals-related endpoints."""
        return AsyncArrivalApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def line_reports(self) -> AsyncLineReportsApiClient:
        """Get an instance of AsyncLineReportsApiClient for accessing line-reports-related endpoints."""
        return AsyncLineReportsApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def traffic_reports(self) -> AsyncTrafficReportsApiClient:
        """Get an instance of AsyncTrafficReportsApiClient for accessing traffic-reports-related endpoints."""
        return AsyncTrafficReportsApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def equipment_reports(self) -> AsyncEquipmentReportsApiClient:
        """Get an instance of AsyncEquipmentReportsApiClient for accessing equipment-reports-related endpoints."""
        return AsyncEquipmentReportsApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def freefloatings_nearby(self) -> AsyncFreefloatingsNearbyApiClient:
        """Get an instance of AsyncFreefloatingsNearbyApiClient for accessing nearby free-floating vehicle endpoints."""
        return AsyncFreefloatingsNearbyApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def access_points(self) -> AsyncAccessPointsApiClient:
        """Get an instance of AsyncAccessPointsApiClient for accessing access-points-related endpoints."""
        return AsyncAccessPointsApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def direct_stop_points(self) -> AsyncDirectStopPointsApiClient:
        """Get an instance of AsyncDirectStopPointsApiClient for accessing direct-stop-points-related endpoints."""
        return AsyncDirectStopPointsApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def mobility_scenarios(self) -> AsyncMobilityScenariosApiClient:
        """Get an instance of AsyncMobilityScenariosApiClient for accessing mobility-scenarios-related endpoints."""
        return AsyncMobilityScenariosApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def journeys(self) -> AsyncJourneyApiClient:
        """Get an instance of AsyncJourneyApiClient for accessing journey-related endpoints."""
        return AsyncJourneyApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def isochrones(self) -> AsyncIsochronesApiClient:
        """Get an instance of AsyncIsochronesApiClient for accessing isochrones-related endpoints."""
        return AsyncIsochronesApiClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )

    @property
    def raw(self) -> AsyncRawClient:
        """Get an instance of AsyncRawClient for accessing APIs and get raw response"""
        return AsyncRawClient(
            auth_token=self.auth_token,
            base_navitia_url=self.base_navitia_url,
            timeout=self.timeout,
            http_client=self.http_client,
        )
