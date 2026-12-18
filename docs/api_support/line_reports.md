# Line reports

A client class to interact with the Navitia API for fetching line reports.

Official documentation: <https://doc.navitia.io/#line-reports>

Property: `NavitiaClient.line_reports`

Methods

```python

    list_line_reports(
        request: LineReportRequest,
        region_id: Optional[str] = None,
        resource_path: Optional[str] = None,
    ) -> NavitiaResponse[LineReport]
        Retrieves line reports for a region (`/coverage/{region_id}/line_reports`), or for a resource
        in it when `resource_path` is set (`/coverage/{region_id}/{resource_path}/line_reports`).
```

`results` holds the reports; the disruptions they reference are in `.disruptions`.

Request object: `navitia_client.entities.request.line_report.LineReportRequest`

```python

    LineReportRequest(
        since: Optional[datetime] = None,
        until: Optional[datetime] = None,
        depth: int = 1,
        forbidden_uris: Optional[Sequence[str]] = None,
        disable_geojson: bool = False,
        *,
        count: int = 10,
        start_page: int = 0,  # start_page not sent
    )
```
