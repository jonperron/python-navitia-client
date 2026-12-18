# Terminus schedules

A client class to interact with the Navitia API for fetching terminus schedules.

Official documentation: <https://doc.navitia.io/#terminus-schedules>

Property: `NavitiaClient.terminus_schedules`

Methods

```python

    list_terminus_schedules_by_region_id_and_path(
        region_id: str, resource_path: str, request: TerminusScheduleRequest
    ) -> Tuple[Sequence[TerminusSchedule], Pagination]
        Retrieves terminus schedules for a resource in a coverage (`/coverage/{region_id}/{resource_path}/terminus_schedules`).

    list_terminus_schedules_by_coordinates(
        region_lon: float, region_lat: float, lon: float, lat: float,
        request: TerminusScheduleRequest
    ) -> Tuple[Sequence[TerminusSchedule], Pagination]
        Retrieves terminus schedules around coordinates (`/coverage/{region_lon};{region_lat}/coords/{lon};{lat}/terminus_schedules`).
```

Request object: `navitia_client.entities.request.terminus_schedule.TerminusScheduleRequest`

```python

    TerminusScheduleRequest(
        from_datetime: datetime = datetime.now(),  # evaluated per request
        duration: int = 86400,
        depth: int = 1,
        items_per_schedule: Optional[int] = None,
        forbidden_uris: Optional[Sequence[str]] = None,
        data_freshness: str = "realtime",
        disable_geojson: bool = False,
        direction_type: str = "all",
        *,
        count: int = 10,
        start_page: int = 0,
    )
```

`items_per_schedule` defaults to `None`: the parameter is omitted, so Navitia applies its own default.

Each schedule `date_times` entry (`PTDatetime`) exposes `date_time` and `base_date_time` (`Optional[datetime]`, `None` when the key is absent or Navitia sends an empty value) and `data_freshness` (`Optional[str]`, `None` when the key is absent).
