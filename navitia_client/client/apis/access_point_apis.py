from typing import Sequence, Tuple
from urllib.parse import quote

from navitia_client.client.apis.api_base_client import ApiBaseClient
from navitia_client.entities.request.access_point import AccessPointRequest
from navitia_client.entities.response import Pagination
from navitia_client.entities.response.access_point import AccessPoint


def _encode_path(*segments: str) -> str:
    """Percent-encode each path segment, '/' included, and join them with '/'.

    Raises:
        ValueError: If a segment is empty, '.' or '..'.
    """
    # quote() leaves "." and ".." as is and requests would collapse them.
    if any(segment in ("", ".", "..") for segment in segments):
        raise ValueError("Path segments must not be empty, '.' or '..'")
    # Keep ':' readable (Navitia ids such as stop_point:SA:1); encode the rest.
    return "/".join(quote(segment, safe=":") for segment in segments)


def _coords(lon: float, lat: float) -> str:
    """Format a lon;lat path segment; float() rejects anything but a number."""
    return f"{float(lon)};{float(lat)}"


class AccessPointsApiClient(ApiBaseClient):
    """Client class to interact with the Navitia API for fetching access points.

    Access points are the physical entries and exits (entrances, elevators,
    escalators, etc.) connecting the street to public transport stations.

    See https://doc.navitia.io/#access-points-api
    """

    def _get_access_points(
        self, url: str, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]:
        """Retrieve access points from the Navitia API.

        Args:
            url: The URL for the API request, without query string.
            request: The request object containing query parameters.

        Returns:
            A tuple containing sequences of AccessPoint objects and Pagination object.
        """
        results = self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        access_points = [
            AccessPoint.from_payload(data) for data in results.json()["access_points"]
        ]
        pagination = Pagination.from_payload(results.json()["pagination"])
        return access_points, pagination

    def list_access_points(
        self, region_id: str, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]:
        """List all access points of a region (/coverage/{region_id}/access_points).

        Args:
            region_id: The region ID (coverage identifier).
            request: The request object containing query parameters.

        Returns:
            A tuple containing sequences of AccessPoint objects and Pagination object.

        Raises:
            ValueError: If region_id is empty, '.' or '..'.
        """
        url = (
            f"{self.base_navitia_url}/coverage/{_encode_path(region_id)}/access_points"
        )
        return self._get_access_points(url, request)

    def list_access_points_by_coordinates(
        self, region_lon: float, region_lat: float, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]:
        """List access points, navitia guesses the region from coordinates
        (/coverage/{lon;lat}/access_points).

        Args:
            region_lon: The longitude used to identify the region.
            region_lat: The latitude used to identify the region.
            request: The request object containing query parameters.

        Returns:
            A tuple containing sequences of AccessPoint objects and Pagination object.
        """
        url = f"{self.base_navitia_url}/coverage/{_coords(region_lon, region_lat)}/access_points"
        return self._get_access_points(url, request)

    def list_access_points_with_resource_path(
        self, region_id: str, resource_path: str, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]:
        """List access points filtered by a parent resource
        (/coverage/{region_id}/{resource_path}/access_points).

        Args:
            region_id: The region ID (coverage identifier).
            resource_path: The parent resource path, e.g.
                'stop_points/stop_point:SA:1' or 'lines/line:A'.
            request: The request object containing query parameters.

        Returns:
            A tuple containing sequences of AccessPoint objects and Pagination object.

        Raises:
            ValueError: If a path segment is empty, '.' or '..'.
        """
        path = _encode_path(region_id, *resource_path.split("/"))
        url = f"{self.base_navitia_url}/coverage/{path}/access_points"
        return self._get_access_points(url, request)

    def list_access_points_by_coordinates_with_resource_path(
        self,
        region_lon: float,
        region_lat: float,
        resource_path: str,
        request: AccessPointRequest,
    ) -> Tuple[Sequence[AccessPoint], Pagination]:
        """List access points filtered by a parent resource, navitia guesses the
        region from coordinates (/coverage/{lon;lat}/{resource_path}/access_points).

        Args:
            region_lon: The longitude used to identify the region.
            region_lat: The latitude used to identify the region.
            resource_path: The parent resource path, e.g. 'lines/line:A'.
            request: The request object containing query parameters.

        Returns:
            A tuple containing sequences of AccessPoint objects and Pagination object.

        Raises:
            ValueError: If a path segment is empty, '.' or '..'.
        """
        path = _encode_path(*resource_path.split("/"))
        url = f"{self.base_navitia_url}/coverage/{_coords(region_lon, region_lat)}/{path}/access_points"
        return self._get_access_points(url, request)

    def list_access_points_by_coordinates_only(
        self, lon: float, lat: float, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]:
        """List access points near coordinates (/coord/{lon;lat}/access_points).

        Args:
            lon: The longitude coordinate.
            lat: The latitude coordinate.
            request: The request object containing query parameters.

        Returns:
            A tuple containing sequences of AccessPoint objects and Pagination object.
        """
        url = f"{self.base_navitia_url}/coord/{_coords(lon, lat)}/access_points"
        return self._get_access_points(url, request)
