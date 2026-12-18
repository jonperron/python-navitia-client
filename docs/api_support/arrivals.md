# Arrivals

A client class to interact with the Navitia API for fetching arrivals.

Official documentation: <https://doc.navitia.io/#arrivals>

Property: `NavitiaClient.arrivals`

Methods

```python

    list_arrivals_by_region_id_and_path(
        region_id: str, resource_path: str, request: ArrivalRequest
    ) -> Tuple[Sequence[Arrival], Pagination]
        Retrieves arrivals for a resource in a coverage (`/coverage/{region_id}/{resource_path}/arrivals`).

    list_arrivals_by_coordinates(
        region_lon: float, region_lat: float, lon: float, lat: float,
        request: ArrivalRequest
    ) -> Tuple[Sequence[Arrival], Pagination]
        Retrieves arrivals around coordinates (`/coverage/{region_lon};{region_lat}/coords/{lon};{lat}/arrivals`).
```

Request object: `navitia_client.entities.request.arrival.ArrivalRequest`

```python

    ArrivalRequest(
        from_datetime: datetime = datetime.now(),  # evaluated per request
        duration: int = 86400,
        depth: int = 1,
        forbidden_uris: Optional[Sequence[str]] = None,
        data_freshness: str = "realtime",
        disable_geojson: bool = False,
        direction_type: str = "all",
        *,
        count: int = 10,
        start_page: int = 0,
    )
```
