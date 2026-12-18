# Traffic reports

A client class to interact with the Navitia API for fetching traffic reports.

Official documentation: <https://doc.navitia.io/#traffic-reports>

Property: `NavitiaClient.traffic_reports`

Methods

```python

    list_traffic_reports(
        request: TrafficReportRequest,
        region_id: Optional[str] = None,
        resource_path: Optional[str] = None,
    ) -> NavitiaResponse[TrafficReport]
        Retrieves traffic reports for a region (`/coverage/{region_id}/traffic_reports`), or for a resource
        in it when `resource_path` is set (`/coverage/{region_id}/{resource_path}/traffic_reports`).
```

`results` holds the reports; the disruptions they reference are in `.disruptions`.

Request object: `navitia_client.entities.request.traffic_report.TrafficReportRequest`

```python

    TrafficReportRequest(
        since: Optional[datetime] = None,
        until: Optional[datetime] = None,
        depth: int = 1,
        forbidden_uris: Optional[Sequence[str]] = None,
        disable_geojson: bool = False,
        *,
        count: int = 10,
        start_page: int = 0,  # start_page sent only when set
    )
```
