# Mobility scenarios

API client for fetching mobility scenarios: geographic zones, each with named journey parameter scenarios and the events during which they apply. Not enabled on every coverage: it needs a specific configuration.

Official documentation: <https://doc.navitia.io/#mobility-scenarios>

Property: `NavitiaClient.mobility_scenarios`

Methods:

```python

    list_mobility_scenarios(
        region_id: str, request: MobilityScenarioRequest
    ) -> NavitiaResponse[MobilityScenario]
        Lists the mobility scenarios of a coverage (`/coverage/{region_id}/mobility_scenarios`).

```

`MobilityScenarioRequest` has no field of its own and sends no query parameter. `start_page` and `count` are inherited from `BaseEntityRequest` but not sent: the endpoint is not paginated.

`MobilityScenario` fields: `id: str`, `name: str | None`, `shape: dict[str, Any]` (GeoJSON FeatureCollection, as returned), `scenarios: dict[str, dict[str, Any]]` (scenario name -> journey parameters), `events: Sequence[MobilityEvent]`.

`MobilityEvent` fields: `from_datetime: datetime`, `to_datetime: datetime`, `departure_scenario: str | None`, `arrival_scenario: str | None`.
