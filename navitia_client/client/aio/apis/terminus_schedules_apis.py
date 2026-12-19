from typing import Any, Sequence
from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.terminus_schedule import TerminusScheduleRequest
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.stop_schedule import TerminusSchedule


class AsyncTerminusSchedulesApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching terminus schedules.

    See https://doc.navitia.io/#terminus-schedules
    """

    @staticmethod
    def _get_terminus_schedule_objects_from_response(
        response: Any,
    ) -> Sequence[TerminusSchedule]:
        """Transform raw API response data into a list of TerminusSchedule objects.

        Args:
            response: The raw API response data.

        Returns:
            A sequence of TerminusSchedule objects.
        """
        terminus_schedules = []
        for terminus_schedule_data in response:
            terminus_schedules.append(
                TerminusSchedule.from_payload(terminus_schedule_data)
            )

        return terminus_schedules

    async def _get_stop_schedules(
        self, url: str, filters: dict
    ) -> NavitiaResponse[TerminusSchedule]:
        """Retrieve terminus schedules from the Navitia API based on provided URL and filters.

        Args:
            url: The URL for the API request.
            filters: Filters to apply to the API request.

        Returns:
            A NavitiaResponse of TerminusSchedule objects.
        """
        results = await self.get_navitia_api(url + self._generate_filter_query(filters))
        payload = results.json()
        raw_results = payload["terminus_schedules"]
        return self._build_response(
            payload,
            self._get_terminus_schedule_objects_from_response(raw_results),
        )

    async def list_terminus_schedules_by_region_id_and_path(
        self,
        region_id: str,
        resource_path: str,
        request: TerminusScheduleRequest,
    ) -> NavitiaResponse[TerminusSchedule]:
        """Retrieve terminus schedules for a specified region and resource path.

        Args:
            region_id: The region ID.
            resource_path: The resource path.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of TerminusSchedule objects.
        """
        request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id, *self._split_resource_path(resource_path))}/terminus_schedules"

        return await self._get_stop_schedules(request_url, request.to_filters())

    async def list_terminus_schedules_by_coordinates(
        self,
        region_lon: float,
        region_lat: float,
        lon: float,
        lat: float,
        request: TerminusScheduleRequest,
    ) -> NavitiaResponse[TerminusSchedule]:
        """Retrieve terminus schedules for a specified set of coordinates.

        Args:
            region_lon: The longitude of the region.
            region_lat: The latitude of the region.
            lon: The longitude of the coordinates.
            lat: The latitude of the coordinates.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of TerminusSchedule objects.
        """
        self._check_coordinates(region_lon, region_lat)
        self._check_coordinates(lon, lat)
        request_url = f"{self.base_navitia_url}/coverage/{region_lon};{region_lat}/coords/{lon};{lat}/terminus_schedules"

        return await self._get_stop_schedules(request_url, request.to_filters())
