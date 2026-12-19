from typing import Any, Sequence
from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.arrival import ArrivalRequest
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.arrival import Arrival


class AsyncArrivalApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching arrival information.

    See https://doc.navitia.io/#arrivals
    """

    @staticmethod
    def _get_arrival_objects_from_response(
        response: Any,
    ) -> Sequence[Arrival]:
        """Convert raw response data into a list of Arrival objects.

        Args:
            response: The raw response data from the API containing arrivals' information.

        Returns:
            A list of Arrival objects created from the raw response data.
        """

        arrivals = []
        for arrival_data in response:
            arrivals.append(Arrival.from_payload(arrival_data))

        return arrivals

    async def _get_arrivals(self, url: str, filters: dict) -> NavitiaResponse[Arrival]:
        """Fetch arrivals based on a given URL and filters.

        Args:
            url: The URL for the API request.
            filters: The filters to apply to the API request.

        Returns:
            A NavitiaResponse of Arrival objects.
        """
        results = await self.get_navitia_api(url + self._generate_filter_query(filters))
        payload = results.json()
        raw_results = payload["arrivals"]
        return self._build_response(
            payload, self._get_arrival_objects_from_response(raw_results)
        )

    async def list_arrivals_by_region_id_and_path(
        self,
        region_id: str,
        resource_path: str,
        request: ArrivalRequest,
    ) -> NavitiaResponse[Arrival]:
        """Retrieve a list of arrivals for a specific region and resource path.

        Args:
            region_id: The identifier of the region to fetch arrivals from.
            resource_path: The resource path within the region to fetch arrivals for.
            request: The ArrivalRequest containing filters and parameters for the query.

        Returns:
            A NavitiaResponse of Arrival objects.
        """
        request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id, *self._split_resource_path(resource_path))}/arrivals"

        return await self._get_arrivals(request_url, request.to_filters())

    async def list_arrivals_by_coordinates(
        self,
        region_lon: float,
        region_lat: float,
        lon: float,
        lat: float,
        request: ArrivalRequest,
    ) -> NavitiaResponse[Arrival]:
        """Retrieve a list of arrivals for specific coordinates.

        Args:
            region_lon: The longitude of the region to fetch arrivals from.
            region_lat: The latitude of the region to fetch arrivals from.
            lon: The longitude of the specific location to fetch arrivals for.
            lat: The latitude of the specific location to fetch arrivals for.
            request: The ArrivalRequest containing filters and parameters for the query.

        Returns:
            A NavitiaResponse of Arrival objects.
        """
        # List of objects near the resource, navitia guesses the region from coordinates
        self._check_coordinates(region_lon, region_lat)
        self._check_coordinates(lon, lat)
        request_url = f"{self.base_navitia_url}/coverage/{region_lon};{region_lat}/coords/{lon};{lat}/arrivals"

        return await self._get_arrivals(request_url, request.to_filters())
