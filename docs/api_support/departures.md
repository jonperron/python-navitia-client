# Departures

A client class to interact with the Navitia API for fetching departures.

Official documentation: <https://doc.navitia.io/#departures>

Property: `NavitiaClient.departures`

Methods

```python

    list_departures_by_region_id_and_path(
        region_id: str, resource_path: str, request: DepartureRequest
    ) -> Tuple[Sequence[Departure], Pagination]
        Retrieves departures for a resource in a coverage (`/coverage/{region_id}/{resource_path}/departures`).

    list_departures_by_coordinates(
        region_lon: float, region_lat: float, lon: float, lat: float,
        request: DepartureRequest
    ) -> Tuple[Sequence[Departure], Pagination]
        Retrieves departures around coordinates (`/coverage/{region_lon};{region_lat}/coords/{lon};{lat}/departures`).
```

Request object: `navitia_client.entities.request.departure.DepartureRequest`

```python

    DepartureRequest(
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
