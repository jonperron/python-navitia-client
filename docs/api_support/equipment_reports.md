# Equipment reports

A client class to interact with the Navitia API for fetching the state of equipments (lifts, escalators...)
per stop area and per line. Not available to all providers: the coverage needs an equipment data provider.

Official documentation: <https://doc.navitia.io/#equipment-reports>

Property: `NavitiaClient.equipment_reports`

Methods

```python

    list_equipment_reports(
        region_id: str, request: EquipmentReportRequest
    ) -> NavitiaResponse[EquipmentReports]
        Retrieves equipment reports for a region (`/coverage/{region_id}/equipment_reports`).

    list_equipment_reports_with_resource_path(
        region_id: str, resource_path: str, request: EquipmentReportRequest
    ) -> NavitiaResponse[EquipmentReports]
        Retrieves equipment reports for a resource in a region (`/coverage/{region_id}/{resource_path}/equipment_reports`).
```

Request object: `navitia_client.entities.request.equipment_report.EquipmentReportRequest`

```python

    EquipmentReportRequest(
        depth: int = 1,
        filter: Optional[str] = None,
        forbidden_uris: Optional[Sequence[str]] = None,  # sent as forbidden_uris[]
        *,
        count: int = 10,
        start_page: int = 0,
    )
```
