# Direct stop points

API client for fetching direct stop points: given a stop point and a line, the stop points reachable without any transfer from the origin stop point, on any trip of the line. Not enabled on every coverage.

Official documentation: <https://doc.navitia.io/#direct-stop-points>

Property: `NavitiaClient.direct_stop_points`

Methods:

```python

    list_direct_stop_points(
        region_id: str, request: DirectStopPointRequest
    ) -> NavitiaResponse[DirectStopPoints]
        Lists the stop points directly accessible from an origin stop point (`/coverage/{region_id}/direct_stop_points`).

```

`DirectStopPointRequest` fields: `stop_point_id: str`, `line_id: str` (both required). There is no `count` or `start_page`: the endpoint is not paginated.

`results` holds one `DirectStopPoints`, with fields `from_stop_point_id: str`, `accessible_stop_point_ids: Sequence[str]`.
