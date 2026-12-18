# Public Transport objects

A client class to interact with the Navitia API for fetching public transport objects.

Official documentation: <https://doc.navitia.io/#pt-objects>

Property: `NavitiaClient.pt_objects`

Methods

```python

    list_public_transport_objects(
        region_id: str, request: PublicTransportObjectRequest
    ) -> NavitiaResponse[PtObject]
        Retrieves public transport objects matching the request within a coverage (`/coverage/{region_id}/pt_objects`).

    list_public_transport_objects_by_resource_path(
        region_id: str, resource_path: str, request: PublicTransportObjectRequest
    ) -> NavitiaResponse[PtObject]
        Retrieves public transport objects under a resource path, e.g. `networks/network:RAT:1` (`/coverage/{region_id}/{resource_path}/pt_objects`).
```

Request object: `navitia_client.entities.request.public_transport_object.PublicTransportObjectRequest`

```python

    PublicTransportObjectRequest(
        query: str,                                    # q
        type: Sequence[str] = ("network", "commercial_mode", "line", "route", "stop_area"),  # type[]
        disable_disruption: bool = False,              # disable_disruption (sent only when True)
        depth: int = 1,                                # depth
        post_query_filter: Optional[str] = None,       # filter
    )
```

`PtObject.quality` is `Optional[int]`: it is `None` when Navitia omits it.
