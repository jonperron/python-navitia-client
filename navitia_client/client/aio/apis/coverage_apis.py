from typing import Any, Sequence

from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.coverage import CoverageRequest
from navitia_client.entities.response.administrative_region import Region
from navitia_client.entities.response import NavitiaResponse


class AsyncCoverageApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching coverage area information.

    See https://doc.navitia.io/#coverage
    """

    @staticmethod
    def _get_regions_from_response(raw_regions_response: Any) -> Sequence[Region]:
        """Convert raw response data into a list of Region objects.

        Args:
            raw_regions_response: The raw response data from the API containing regions' information.

        Returns:
            A list of Region objects created from the raw response data.
        """
        regions = []
        for region_data in raw_regions_response:
            regions.append(Region.from_payload(region_data))
        return regions

    async def list_covered_areas(
        self,
        request: CoverageRequest,
    ) -> NavitiaResponse[Region]:
        """Retrieve a list of covered areas from the Navitia API.

        Args:
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Region objects.
        """
        url = f"{self.base_navitia_url}/coverage"
        results = await self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        payload = results.json()
        result_regions = payload["regions"]
        regions = AsyncCoverageApiClient._get_regions_from_response(result_regions)
        return self._build_response(payload, regions)

    async def get_coverage_by_region_id(
        self, region_id: str, request: CoverageRequest
    ) -> NavitiaResponse[Region]:
        """Retrieve information about a specific region by its ID.

        Args:
            region_id: The identifier of the region to fetch information about.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Region objects.
        """
        url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}"
        results = await self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        payload = results.json()
        result_regions = payload["regions"]
        regions = AsyncCoverageApiClient._get_regions_from_response(result_regions)
        return self._build_response(payload, regions)

    async def get_coverage_by_region_coordinates_and_coordinates(
        self, lon: float, lat: float, request: CoverageRequest
    ) -> NavitiaResponse[Region]:
        """Retrieve information about a region based on coordinates.

        Args:
            lon: The longitude of the location to fetch information about.
            lat: The latitude of the location to fetch information about.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Region objects.
        """
        self._check_coordinates(lon, lat)
        url = f"{self.base_navitia_url}/coverage/{lon};{lat}"
        results = await self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        payload = results.json()
        result_regions = payload["regions"]
        regions = AsyncCoverageApiClient._get_regions_from_response(result_regions)
        return self._build_response(payload, regions)
