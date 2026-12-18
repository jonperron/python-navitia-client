# Places nearby

A client class to interact with the Navitia API for fetching nearby places information.

Official documentation: <https://doc.navitia.io/#places-nearby>

Property: `NavitiaClient.places_nearby`

Methods

```python

    list_objects_by_region_id_and_path(
        region_id: str, resource_path: str, request: PlacesNearbyRequest
    ) -> Tuple[Sequence[Place], Pagination]
        Retrieves places nearby a resource in a coverage (`/coverage/{region_id}/{resource_path}/places_nearby`).

    list_objects_by_region_id_and_coordinates(
        region_id: str, lon: float, lat: float, request: PlacesNearbyRequest
    ) -> Tuple[Sequence[Place], Pagination]
        Retrieves places nearby coordinates in a coverage (`/coverage/{region_id}/coords/{lon};{lat}/places_nearby`).

    list_objects_by_coordinates(
        region_lon: float, region_lat: float, lon: float, lat: float,
        request: PlacesNearbyRequest
    ) -> Tuple[Sequence[Place], Pagination]
        Retrieves places nearby coordinates, the region being guessed from coordinates (`/coverage/{region_lon};{region_lat}/coords/{lon};{lat}/places_nearby`).

    list_objects_by_object_coordinates_only(
        lon: float, lat: float, request: PlacesNearbyRequest
    ) -> Tuple[Sequence[Place], Pagination]
        Retrieves places nearby coordinates only (`/coord/{lon};{lat}/places_nearby`).
```

Request object: `navitia_client.entities.request.places_nearby.PlacesNearbyRequest`

```python

    PlacesNearbyRequest(
        distance: int = 500,
        type: Sequence[str] = ("stop_area", "stop_point", "poi"),
        admin_uri: Optional[Sequence[str]] = None,
        filter: Optional[str] = None,
        disable_geojson: bool = False,
        disable_disruption: bool = False,
        depth: int = 1,
        add_poi_infos: Sequence[str] = ("bss_stands", "car_park"),
        *,
        count: int = 10,
        start_page: int = 0,
    )
```
