from typing import Any, Sequence
from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.client.aio.apis.public_transportation_apis.entity_apis import (
    AsyncEntityApi,
)
from navitia_client.entities.request.base_entity_request import BasePTEntityRequest
from navitia_client.entities.response.line_and_route import Line
from navitia_client.entities.response import NavitiaResponse


class AsyncLineApiClient(AsyncApiBaseClient, AsyncEntityApi[Line]):
    """API client for handling 'Line' entities in the Navitia API.

    See https://doc.navitia.io/#pt-ref

    Attributes:
        entity_name: Name of the entity ('lines').
        get_navitia_api: Method to get the Navitia API.
    """

    entity_name: str = "lines"
    get_navitia_api = AsyncApiBaseClient.get_navitia_api

    @staticmethod
    def _get_entity_from_response(raw_entity_response: Any) -> Sequence[Line]:
        """Extract Line entities from the raw API response.

        Args:
            raw_entity_response: Raw API response containing line data.

        Returns:
            List of Line instances.
        """
        entities = []
        for entity in raw_entity_response:
            entities.append(Line.from_payload(entity))
        return entities

    @staticmethod
    def _entity_filters(request: BasePTEntityRequest) -> dict[str, Any]:
        # odt_level only applies to /lines (Navitia doc, PT referential).
        return {**request.to_filters(), "odt_level": request.odt}

    async def list_entity_collection_from_region(
        self,
        region_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[Line]:
        """List lines for a given region.

        Args:
            region_id: ID of the region.
            request: Request parameters for filtering.

        Returns:
            List of Line instances, in a NavitiaResponse.
        """
        url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/{self.entity_name}"
        return await self._get_entity_results(
            url, self.entity_name, self._entity_filters(request)
        )

    async def get_entity_by_id(
        self,
        region_id: str,
        object_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[Line]:
        """Get a line by its ID in a given region.

        Args:
            region_id: ID of the region.
            object_id: ID of the line.
            request: Request parameters for filtering.

        Returns:
            List of Line instances, in a NavitiaResponse.
        """
        url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/{self.entity_name}/{self._encode_path(object_id)}"
        return await self._get_entity_results(
            url, self.entity_name, self._entity_filters(request)
        )

    async def list_entity_collection_from_coordinates(
        self,
        lon: float,
        lat: float,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[Line]:
        """List lines for given geographic coordinates.

        Args:
            lon: Longitude.
            lat: Latitude.
            request: Request parameters for filtering.

        Returns:
            List of Line instances, in a NavitiaResponse.
        """
        self._check_coordinates(lon, lat)
        url = f"{self.base_navitia_url}/coverage/{lon};{lat}/{self.entity_name}"
        return await self._get_entity_results(
            url, self.entity_name, self._entity_filters(request)
        )

    async def get_entity_by_id_and_coordinates(
        self,
        lon: float,
        lat: float,
        object_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[Line]:
        """Get a line by its ID for given geographic coordinates.

        Args:
            lon: Longitude.
            lat: Latitude.
            object_id: ID of the line.
            request: Request parameters for filtering.

        Returns:
            List of Line instances, in a NavitiaResponse.
        """
        self._check_coordinates(lon, lat)
        url = f"{self.base_navitia_url}/coverage/{lon};{lat}/{self.entity_name}/{self._encode_path(object_id)}"
        return await self._get_entity_results(
            url, self.entity_name, self._entity_filters(request)
        )
