# Journeys

A client class to interact with the Navitia API for fetching journey data.

Official documentation: <https://doc.navitia.io/#journeys>

Property: `NavitiaClient.journeys`

Methods

```python

    list_journeys(request: JourneyRequest) -> NavitiaResponse[Journey]
        Fetches journeys without a coverage (`/journeys`).

    list_journeys_with_region_id(region_id: str, request: JourneyRequest) -> NavitiaResponse[Journey]
        Fetches journeys within a coverage (`/coverage/{region_id}/journeys`).

    list_journeys_with_resource_path(resource_path: str, request: JourneyRequest) -> NavitiaResponse[Journey]
        Fetches journeys for a resource path (`/coverage/{resource_path}/journeys`).
```

Request object: `navitia_client.entities.request.journey.JourneyRequest`
(see `navitia_client/entities/request/journey.py` for each field's meaning)

```python

    JourneyRequest(
        from_: Optional[str] = None,
        to_: Optional[str] = None,
        datetime_: datetime = datetime.now(),  # evaluated per request
        datetime_represents: str = "departure",
        traveler_type: Optional[str] = None,  # sent only when set
        data_freshness: Optional[str] = None,  # sent only when set; Navitia default: base_schedule
        forbidden_uris: Optional[Sequence[str]] = None,
        allowed_id: Optional[Sequence[str]] = None,
        first_section_mode: Optional[Sequence[str]] = None,
        last_section_mode: Optional[Sequence[str]] = None,
        language: Optional[str] = None,  # sent only when set; Navitia default: fr-FR
        depth: int = 1,
        max_duration_to_pt: Optional[int] = None,  # sent only when set; Navitia default: per mode, from the coverage
        walking_speed: Optional[float] = None,  # sent only when set; Navitia default: 1.12
        bike_speed: Optional[float] = None,  # sent only when set; Navitia default: 4.1
        bss_speed: Optional[float] = None,  # sent only when set; Navitia default: 4.1
        car_speed: Optional[float] = None,  # sent only when set; Navitia default: 11.11
        min_nb_journeys: Optional[int] = None,  # sent only when set
        max_nb_journeys: Optional[int] = None,  # sent only when set
        max_nb_transfers: Optional[int] = None,  # sent only when set; Navitia default: 10
        min_nb_transfers: int = 0,
        max_duration: Optional[int] = None,  # sent only when set; Navitia default: 86400
        wheelchair: Optional[bool] = None,  # sent only when set
        direct_path: str = "indifferent",
        direct_path_mode: Optional[Sequence[str]] = None,
        add_poi_infos: Optional[Sequence[str]] = None,
        debug: bool = False,
        free_radius_from: int = 0,
        free_radius_to: int = 0,
        timeframe_duration: int = 0,
        park_mode: ParkMode = ParkMode.NONE,
        is_journey_schedules: bool = False,
        bike_use_hills: Optional[float] = None,
        walking_use_hills: Optional[float] = None,
        bike_avoid_bad_surfaces: Optional[float] = None,
        walking_step_penalty: Optional[float] = None,
        bike_maneuver_penalty: Optional[float] = None,
        bike_use_living_streets: Optional[float] = None,
        *,
        count: Optional[int] = None,  # sent only when set
        start_page: int = 0,
    )
```

Parameters left unset are filled by Navitia from the coverage settings or
the `traveler_type` profile (speeds in m/s, durations in seconds). With only
one of `from_`/`to_`, the `max_duration` default is the isochrone one.

Response notes

- The `NavitiaResponse` carries the journeys in `results`, the referenced
  disruptions in `disruptions`, and a `context`. `context.mobility_scenarios`
  is always `None` today: Navitia does not send it in journeys responses (the
  field is kept for when it does).
- `Journey.links`, `type` and `status` default to `[]`, `""` and `""` when absent.
- `Section` has optional `stop_date_times` (`Sequence[StopDateTime]`),
  `base_departure_date_time` and `base_arrival_date_time`, and optional
  `vias` (`Sequence[Pathway]`, the access points walked through to enter or
  leave a station).
- `Section.additional_informations` is the full list of values
  (`Sequence[SectionAdditionalInformation]`), `None` when absent.
- `StopDateTime.data_freshness` is optional, and `StopDateTime` has an
  optional `stop_point` (`StopPoint`).
