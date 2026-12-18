from navitia_client.client.apis.access_point_apis import _encode_path
from navitia_client.client.apis.api_base_client import ApiBaseClient
from navitia_client.entities.request.direct_stop_point import DirectStopPointRequest
from navitia_client.entities.response.direct_stop_points import DirectStopPoints


class DirectStopPointsApiClient(ApiBaseClient):
    """Client class to interact with the Navitia API for fetching direct stop points.

    Given a stop point and a line, lists the stop points reachable without any
    transfer from the origin stop point, on any trip of the line. Not enabled
    on every coverage.

    See https://doc.navitia.io/#direct-stop-points
    """

    def list_direct_stop_points(
        self, region_id: str, request: DirectStopPointRequest
    ) -> DirectStopPoints:
        """List the stop points directly accessible from an origin stop point
        (/coverage/{region_id}/direct_stop_points).

        Args:
            region_id: The region ID (coverage identifier).
            request: The request object with the origin stop point and the line.

        Returns:
            A DirectStopPoints object.

        Raises:
            ValueError: If region_id is empty, '.' or '..'.
        """
        url = f"{self.base_navitia_url}/coverage/{_encode_path(region_id)}/direct_stop_points"
        results = self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        return DirectStopPoints.from_payload(results.json()["direct_stop_points"])
