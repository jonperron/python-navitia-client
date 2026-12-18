#  Coverage

A client class to interact with the Navitia API for fetching coverage area information.

Official documentation: <https://doc.navitia.io/#coverage>

Property: `NavitiaClient.coverage`


Methods:

```python
    list_covered_areas(request: CoverageRequest) -> Tuple[Sequence[Region], Pagination]
        Retrieves a list of covered areas from the Navitia API.

    get_coverage_by_region_id(region_id: str, request: CoverageRequest) -> Tuple[Sequence[Region], Pagination]
        Retrieves information about a specific region by its ID.

    get_coverage_by_region_coordinates_and_coordinates(lon: float, lat: float, request: CoverageRequest) -> Tuple[Sequence[Region], Pagination]
        Retrieves information about a region based on coordinates.
```

Request object: `navitia_client.entities.request.coverage.CoverageRequest` (keyword arguments only)

```python

    CoverageRequest(*, count: int = 10, start_page: int = 0)
```
