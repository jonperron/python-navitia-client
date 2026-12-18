# Commercial modes

API client for handling 'CommercialMode' entities in the Navitia API.

Official documentation: <https://doc.navitia.io/#pt-ref>

Property: `NavitiaClient.commercial_modes`

Methods:

```python

    list_entity_collection_from_region(
        region_id: str, request: BasePTEntityRequest
    ) -> Tuple[Sequence[CommercialMode], Pagination]
        Lists commercial modes in a coverage (`/coverage/{region_id}/commercial_modes`).

    get_entity_by_id(
        region_id: str, object_id: str, request: BasePTEntityRequest
    ) -> Tuple[Sequence[CommercialMode], Pagination]
        Retrieves a commercial mode by its ID in a coverage (`/coverage/{region_id}/commercial_modes/{object_id}`).

    list_entity_collection_from_coordinates(
        lon: float, lat: float, request: BasePTEntityRequest
    ) -> Tuple[Sequence[CommercialMode], Pagination]
        Lists commercial modes around coordinates (`/coverage/{lon};{lat}/commercial_modes`).

    get_entity_by_id_and_coordinates(
        lon: float, lat: float, object_id: str, request: BasePTEntityRequest
    ) -> Tuple[Sequence[CommercialMode], Pagination]
        Retrieves a commercial mode by its ID around coordinates (`/coverage/{lon};{lat}/commercial_modes/{object_id}`).

    list_entity_collection_from_parent(
        region_id: str, parent_collection: str, parent_id: str, request: BasePTEntityRequest
    ) -> Tuple[Sequence[CommercialMode], Pagination]
        Lists commercial modes attached to a parent object (`/coverage/{region_id}/{parent_collection}/{parent_id}/commercial_modes`),
        e.g. `parent_collection="lines"`, `parent_id="line:RAT:M1"`. Segments are percent-encoded (':' kept);
        raises ValueError if one is empty, '.' or '..'.
```

Request object: `navitia_client.entities.request.public_transportations.CommercialModeRequest` (keyword arguments only)

```python

    CommercialModeRequest(
        start_page: int = 0,                 # start_page
        count: int = 10,                     # count
        depth: int = 1,                      # depth
        disable_geojson: bool = False,       # disable_geojson
        odt: str = "all",                    # not sent on this collection (odt_level is lines only)
        distance: int = 200,                 # distance
        headsign: Optional[str] = None,      # headsign (sent only when set)
        since: Optional[str] = None,         # since (sent only when set; vehicle_journeys and disruptions)
        until: Optional[str] = None,         # until (sent only when set; vehicle_journeys and disruptions)
        disable_disruption: bool = False,    # disable_disruption (sent only when True)
        filter: Optional[str] = None,        # filter, e.g. "line.code=1" (sent only when set)
    )
```
