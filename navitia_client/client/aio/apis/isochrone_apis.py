from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.isochrone import IsochroneRequest
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.isochrones import Isochrone


class AsyncIsochronesApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching isochrones data.

    See https://doc.navitia.io/#isochrones-api
    """

    async def _get_traffic_reports(
        self, url: str, filters: dict
    ) -> NavitiaResponse[Isochrone]:
        """Fetch isochrone data based on the provided URL and filters.

        Args:
            url: The API endpoint URL for fetching isochrone data.
            filters: The query parameters for filtering the isochrone data.

        Returns:
            A NavitiaResponse of Isochrone objects created from the API response.
        """
        results = await self.get_navitia_api(url + self._generate_filter_query(filters))
        payload = results.json()
        isochrones = [Isochrone.from_payload(data) for data in payload["isochrones"]]
        return self._build_response(payload, isochrones)

    async def list_isochrones_with_region_id(
        self,
        region_id: str,
        request: IsochroneRequest,
    ) -> NavitiaResponse[Isochrone]:
        """Fetch isochrones data for a specific region based on various parameters.

        Args:
            region_id: The identifier of the region.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Isochrone objects representing the isochrone data.
        """
        request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/isochrones"
        return await self._get_traffic_reports(request_url, request.to_filters())

    async def list_isochrones(
        self,
        request: IsochroneRequest,
    ) -> NavitiaResponse[Isochrone]:
        """Fetch isochrones data based on various parameters.

        Args:
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Isochrone objects representing the isochrone data.
        """
        request_url = f"{self.base_navitia_url}/isochrones"
        return await self._get_traffic_reports(request_url, request.to_filters())
