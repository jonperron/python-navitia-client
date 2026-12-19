from typing import Any, Sequence
from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.public_transport_object import (
    PublicTransportObjectRequest,
)
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.pt_object import PtObject


class AsyncPublicTransportObjectsApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching public transport objects.

    See https://doc.navitia.io/#pt-objects
    """

    @staticmethod
    def _get_pt_objects_from_response(response: Any) -> Sequence[PtObject]:
        """Transform raw API response data into a list of PtObject objects.

        Args:
            response: The raw API response data.

        Returns:
            A sequence of PtObject objects.
        """
        pt_objects = []
        for pt_objects_data in response:
            pt_objects.append(PtObject.from_payload(pt_objects_data))

        return pt_objects

    async def list_public_transport_objects(
        self,
        region_id: str,
        request: PublicTransportObjectRequest,
    ) -> NavitiaResponse[PtObject]:
        """Retrieve a list of public transport objects for a specified region.

        Args:
            region_id: The region ID.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of PtObject objects.
        """
        request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/pt_objects"
        return await self._list_pt_objects(request_url, request)

    async def list_public_transport_objects_by_resource_path(
        self,
        region_id: str,
        resource_path: str,
        request: PublicTransportObjectRequest,
    ) -> NavitiaResponse[PtObject]:
        """Retrieve the public transport objects under a resource path of a region.

        Args:
            region_id: The region ID.
            resource_path: The resource path, e.g. ``networks/network:RAT:1``.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of PtObject objects.
        """
        request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id, *self._split_resource_path(resource_path))}/pt_objects"
        return await self._list_pt_objects(request_url, request)

    async def _list_pt_objects(
        self, request_url: str, request: PublicTransportObjectRequest
    ) -> NavitiaResponse[PtObject]:
        results = await self.get_navitia_api(
            request_url + self._generate_filter_query(request.to_filters())
        )
        payload = results.json()
        raw_results = payload["pt_objects"]
        return self._build_response(
            payload, self._get_pt_objects_from_response(raw_results)
        )
