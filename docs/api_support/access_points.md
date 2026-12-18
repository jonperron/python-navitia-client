# Access points

API client for fetching access points: the physical entries and exits (entrances, elevators, escalators, etc.) connecting the street to public transport stations.

Official documentation: <https://doc.navitia.io/#access-points-api>

Property: `NavitiaClient.access_points`

Methods:

```python

    list_access_points(
        region_id: str, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]
        Lists access points of a region (`/coverage/{region_id}/access_points`).

    list_access_points_by_coordinates(
        region_lon: float, region_lat: float, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]
        Lists access points, the region being guessed from coordinates (`/coverage/{lon;lat}/access_points`).

    list_access_points_with_resource_path(
        region_id: str, resource_path: str, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]
        Lists access points filtered by a parent resource, e.g. 'stop_points/stop_point:SA:1' (`/coverage/{region_id}/{resource_path}/access_points`).

    list_access_points_by_coordinates_with_resource_path(
        region_lon: float, region_lat: float, resource_path: str,
        request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]
        Lists access points filtered by a parent resource, the region being guessed from coordinates (`/coverage/{lon;lat}/{resource_path}/access_points`).

    list_access_points_by_coordinates_only(
        lon: float, lat: float, request: AccessPointRequest
    ) -> Tuple[Sequence[AccessPoint], Pagination]
        Lists access points near coordinates (`/coord/{lon;lat}/access_points`).

```

`AccessPointRequest` fields: `depth: int = 1`, `filter: Optional[str] = None`, `forbidden_uris: Optional[Sequence[str]] = None`, plus `start_page` and `count` from `BaseEntityRequest`.
