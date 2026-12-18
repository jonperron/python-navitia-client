# Free-floatings nearby

A client class to interact with the Navitia API for fetching free-floating vehicles (bikes, scooters, cars...)
near a place. Not available to all providers: the coverage needs a free-floating data provider.

Official documentation: <https://doc.navitia.io/#freefloatings-nearby-api>

Property: `NavitiaClient.freefloatings_nearby`

Methods

```python

    list_freefloatings_nearby(
        region_id: str, lon: float, lat: float, request: FreefloatingsNearbyRequest
    ) -> NavitiaResponse[FreeFloating]
        Retrieves free-floatings near coordinates in a coverage (`/coverage/{region_id}/coords/{lon};{lat}/freefloatings_nearby`).

    list_freefloatings_nearby_with_resource_path(
        region_id: str, resource_path: str, request: FreefloatingsNearbyRequest
    ) -> NavitiaResponse[FreeFloating]
        Retrieves free-floatings near a resource in a coverage (`/coverage/{region_id}/{resource_path}/freefloatings_nearby`).

    list_freefloatings_nearby_by_coordinates(
        region_lon: float, region_lat: float, lon: float, lat: float,
        request: FreefloatingsNearbyRequest = FreefloatingsNearbyRequest()
    ) -> NavitiaResponse[FreeFloating]
        Retrieves free-floatings near coordinates, the region being guessed from coordinates (`/coverage/{region_lon};{region_lat}/coords/{lon};{lat}/freefloatings_nearby`).

    list_freefloatings_nearby_by_coordinates_only(
        lon: float, lat: float,
        request: FreefloatingsNearbyRequest = FreefloatingsNearbyRequest()
    ) -> NavitiaResponse[FreeFloating]
        Retrieves free-floatings near coordinates only (`/coord/{lon};{lat}/freefloatings_nearby`).
```

Request object: `navitia_client.entities.request.freefloatings_nearby.FreefloatingsNearbyRequest`

```python

    FreefloatingsNearbyRequest(
        distance: int = 500,
        type: Optional[Sequence[str]] = None,  # sent as type[]
        *,
        count: int = 10,
        start_page: int = 0,
    )
```
