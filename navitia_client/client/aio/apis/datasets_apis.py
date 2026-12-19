from typing import Any, Sequence

from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.dataset import DatasetRequest
from navitia_client.entities.response.dataset import Dataset
from navitia_client.entities.response import NavitiaResponse


class AsyncDatasetsApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching dataset information.

    See https://doc.navitia.io/#datasets
    """

    @staticmethod
    def _get_datasets_from_response(raw_datasets_response: Any) -> Sequence[Dataset]:
        """Convert raw response data into a list of Dataset objects.

        Args:
            raw_datasets_response: The raw response data from the API containing datasets' information.

        Returns:
            A list of Dataset objects created from the raw response data.
        """
        return [Dataset.from_payload(dataset) for dataset in raw_datasets_response]

    async def list_datasets(
        self, region_id: str, request: DatasetRequest
    ) -> NavitiaResponse[Dataset]:
        """Retrieve a list of datasets for a specified region from the Navitia API.

        Args:
            region_id: The identifier of the region to fetch datasets from.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Dataset objects.
        """
        url = (
            f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/datasets"
        )
        results = await self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        payload = results.json()
        raw_results = payload["datasets"]
        return self._build_response(
            payload, AsyncDatasetsApiClient._get_datasets_from_response(raw_results)
        )

    async def get_dataset_by_id(
        self, region_id: str, dataset_id: str, request: DatasetRequest
    ) -> NavitiaResponse[Dataset]:
        """Retrieve information about a specific dataset by its ID within a region.

        Args:
            region_id: The identifier of the region to fetch the dataset from.
            dataset_id: The identifier of the dataset to fetch.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Dataset objects.
        """
        url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/datasets/{self._encode_path(dataset_id)}"
        results = await self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        payload = results.json()
        raw_results = payload["datasets"]
        return self._build_response(
            payload, AsyncDatasetsApiClient._get_datasets_from_response(raw_results)
        )
