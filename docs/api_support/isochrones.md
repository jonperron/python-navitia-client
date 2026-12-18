# Isochrones

A client class to interact with the Navitia API for fetching isochrones: the areas reachable within given durations.

Official documentation: <https://doc.navitia.io/#isochrones-api>

Property: `NavitiaClient.isochrones`

Methods

```python

    list_isochrones_with_region_id(region_id: str, request: IsochroneRequest) -> NavitiaResponse[Isochrone]
        Fetches isochrones within a coverage (`/coverage/{region_id}/isochrones`).

    list_isochrones(request: IsochroneRequest) -> NavitiaResponse[Isochrone]
        Fetches isochrones without a coverage (`/isochrones`).
```

Request object: `navitia_client.entities.request.isochrone.IsochroneRequest`

At least one of `from_` ("departure after" isochrone) or `to` ("arrival before"
isochrone) is required; otherwise `ValueError` is raised. If both are set, both
are sent and Navitia ignores `to`.

```python

    IsochroneRequest(
        from_: Optional[str] = None,                       # from
        start_datetime: datetime = datetime.now(),         # datetime
        boundary_duration: Sequence[int] = [],             # boundary_duration[]
        to: Optional[str] = None,                          # to
        first_section_mode: Optional[Sequence[str]] = None,  # first_section_mode[]
        last_section_mode: Optional[Sequence[str]] = None,   # last_section_mode[]
        min_duration: Optional[int] = None,                # min_duration
        max_duration: Optional[int] = None,                # max_duration
        forbidden_uris: Optional[Sequence[str]] = None,    # forbidden_uris[]
    )
```

Response object: `navitia_client.entities.response.isochrones.Isochrone`

Only `geojson` is always present; `from_` is set for a "departure after"
isochrone and `to` for an "arrival before" one.

```python

    Isochrone(
        from_: Optional[Place] = None,
        geojson: Any = None,
        max_date_time: Optional[datetime] = None,
        max_duration: Optional[int] = None,
        min_date_time: Optional[datetime] = None,
        min_duration: Optional[int] = None,
        requested_date_time: Optional[datetime] = None,
        to: Optional[Place] = None,
    )
```
