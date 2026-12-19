from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.direct_stop_point import DirectStopPointRequest
from navitia_client.entities.response import DirectStopPoints, NavitiaResponse


class AsyncDirectStopPointsApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching direct stop points.

    Given a stop point and a line, lists the stop points reachable without any
    transfer from the origin stop point, on any trip of the line. Not enabled
    on every coverage.

    See https://doc.navitia.io/#direct-stop-points
    """

    async def list_direct_stop_points(
        self, region_id: str, request: DirectStopPointRequest
    ) -> NavitiaResponse[DirectStopPoints]:
        """List the stop points directly accessible from an origin stop point
        (/coverage/{region_id}/direct_stop_points).

        Args:
            region_id: The region ID (coverage identifier).
            request: The request object with the origin stop point and the line.

        Returns:
            A NavitiaResponse holding one DirectStopPoints object.

        Raises:
            ValueError: If region_id is empty, '.' or '..'.
        """
        url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/direct_stop_points"
        results = await self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        payload = results.json()
        return self._build_response(
            payload, [DirectStopPoints.from_payload(payload["direct_stop_points"])]
        )
