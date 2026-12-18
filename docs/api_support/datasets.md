# Datasets

A client class to interact with the Navitia API for fetching dataset information.

Official documentation: <https://doc.navitia.io/#datasets>

Property: `NavitiaClient.datasets`

Methods:

```python
    list_datasets(region_id: str, request: DatasetRequest) -> Tuple[Sequence[Dataset], Pagination]
        Retrieves a list of datasets for a specified region from the Navitia API.

    get_dataset_by_id(region_id: str, dataset_id: str, request: DatasetRequest) -> Tuple[Sequence[Dataset], Pagination]
        Retrieves information about a specific dataset by its ID within a region.
```

Request object: `navitia_client.entities.request.dataset.DatasetRequest` (keyword arguments only)

```python

    DatasetRequest(*, count: int = 10, start_page: int = 0)
```
