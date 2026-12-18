# Places

A client class to interact with the Navitia API for fetching place information.

Official documentation: <https://doc.navitia.io/#places>

Property: `NavitiaClient.places`

Methods

```python

    list_places(region_id: str, request: PlaceRequest) -> NavitiaResponse[Place]
        Retrieves places matching the request within a coverage (`/coverage/{region_id}/places`).

    list_global_places(request: PlaceRequest) -> NavitiaResponse[Place]
        Retrieves places matching the request without a coverage (beta `/places`).
```

Request object: `navitia_client.entities.request.place.PlaceRequest`

```python

    PlaceRequest(
        query: str,                                    # q
        type: Sequence[str] = ("stop_area", "address", "poi", "administrative_region"),  # type[]
        disable_geojson: bool = False,                 # disable_geojson (sent only when True)
        depth: int = 1,                                # depth
        from_lon_lat: Optional[Tuple[float, float]] = None,  # from=lon;lat
        poi_types: Optional[Sequence[str]] = None,     # poi_types[]
        *,
        count: int = 10,                               # count
        start_page: int = 0,                           # not sent: the endpoint is not paginated
    )
```
