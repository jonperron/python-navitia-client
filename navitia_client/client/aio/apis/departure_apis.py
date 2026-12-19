from typing import Any, Sequence
from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.departure import DepartureRequest
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.departure import Departure


class AsyncDepartureApiClient(AsyncApiBaseClient):
    """Client for interacting with the Navitia API to retrieve departure schedules.

    See https://doc.navitia.io/#departures
    """

    @staticmethod
    def _get_departure_objects_from_response(
        response: Any,
    ) -> Sequence[Departure]:
        """Convert raw response data into a list of Departure objects.

        Args:
            response: The raw response data from the API containing departures' information.

        Returns:
            A list of Departure objects created from the raw response data.
        """
        departures = []
        for departure_data in response:
            departures.append(Departure.from_payload(departure_data))

        return departures

    async def _get_departures(
        self,
        url: str,
        filters: dict,
    ) -> NavitiaResponse[Departure]:
        """Fetch departures from the Navitia API based on the provided URL and filters.

        Args:
            url: The URL to fetch departures from.
            filters: A dictionary of filters to apply to the query.

        Returns:
            A NavitiaResponse of Departure objects.
        """
        results = await self.get_navitia_api(url + self._generate_filter_query(filters))
        payload = results.json()
        raw_results = payload["departures"]
        return self._build_response(
            payload, self._get_departure_objects_from_response(raw_results)
        )

    async def list_departures_by_region_id_and_path(
        self,
        region_id: str,
        resource_path: str,
        request: DepartureRequest,
    ) -> NavitiaResponse[Departure]:
        """Retrieve a list of departures for a specified region and resource path.

        Args:
            region_id: The identifier of the region to fetch departures from.
            resource_path: The resource path to fetch departures for.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Departure objects.
        """
        request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id, *self._split_resource_path(resource_path))}/departures"

        return await self._get_departures(request_url, request.to_filters())

    async def list_departures_by_coordinates(
        self,
        region_lon: float,
        region_lat: float,
        lon: float,
        lat: float,
        request: DepartureRequest,
    ) -> NavitiaResponse[Departure]:
        """Retrieve a list of departures for a specified region and coordinates.

        Args:
            region_lon: The longitude of the region.
            region_lat: The latitude of the region.
            lon: The longitude of the specific location.
            lat: The latitude of the specific location.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Departure objects.
        """
        self._check_coordinates(region_lon, region_lat)
        self._check_coordinates(lon, lat)
        request_url = f"{self.base_navitia_url}/coverage/{region_lon};{region_lat}/coords/{lon};{lat}/departures"

        return await self._get_departures(request_url, request.to_filters())
