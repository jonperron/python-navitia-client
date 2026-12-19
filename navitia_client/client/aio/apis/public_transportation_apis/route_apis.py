from typing import Any, Sequence
from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.client.aio.apis.public_transportation_apis.entity_apis import (
    AsyncEntityApi,
)
from navitia_client.entities.request.base_entity_request import BasePTEntityRequest
from navitia_client.entities.response.line_and_route import Route
from navitia_client.entities.response import NavitiaResponse


class AsyncRouteApiClient(AsyncApiBaseClient, AsyncEntityApi[Route]):
    """API client for handling 'Route' entities in the Navitia API.

    See https://doc.navitia.io/#pt-ref

    Attributes:
        entity_name: Name of the entity ('routes').
        get_navitia_api: Method to get the Navitia API.
    """

    entity_name: str = "routes"
    get_navitia_api = AsyncApiBaseClient.get_navitia_api

    @staticmethod
    def _get_entity_from_response(raw_entity_response: Any) -> Sequence[Route]:
        """Extract Route entities from the raw API response.

        Args:
            raw_entity_response: Raw API response containing route data.

        Returns:
            List of Route instances.
        """
        entities = []
        for entity in raw_entity_response:
            entities.append(Route.from_payload(entity))
        return entities

    async def list_entity_collection_from_region(
        self,
        region_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[Route]:
        """List routes for a given region.

        Args:
            region_id: ID of the region.
            request: Request parameters for filtering.

        Returns:
            List of Route instances, in a NavitiaResponse.
        """
        url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/{self.entity_name}"
        return await self._get_entity_results(
            url,
            self.entity_name,
            request.to_filters(),
        )

    async def get_entity_by_id(
        self,
        region_id: str,
        object_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[Route]:
        """Get a route by its ID in a given region.

        Args:
            region_id: ID of the region.
            object_id: ID of the route.
            request: Request parameters for filtering.

        Returns:
            List of Route instances, in a NavitiaResponse.
        """
        url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/{self.entity_name}/{self._encode_path(object_id)}"
        return await self._get_entity_results(
            url,
            self.entity_name,
            request.to_filters(),
        )

    async def list_entity_collection_from_coordinates(
        self,
        lon: float,
        lat: float,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[Route]:
        """List routes for given geographic coordinates.

        Args:
            lon: Longitude.
            lat: Latitude.
            request: Request parameters for filtering.

        Returns:
            List of Route instances, in a NavitiaResponse.
        """
        self._check_coordinates(lon, lat)
        url = f"{self.base_navitia_url}/coverage/{lon};{lat}/{self.entity_name}"
        return await self._get_entity_results(
            url,
            self.entity_name,
            request.to_filters(),
        )

    async def get_entity_by_id_and_coordinates(
        self,
        lon: float,
        lat: float,
        object_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[Route]:
        """Get a route by its ID for given geographic coordinates.

        Args:
            lon: Longitude.
            lat: Latitude.
            object_id: ID of the route.
            request: Request parameters for filtering.

        Returns:
            List of Route instances, in a NavitiaResponse.
        """
        self._check_coordinates(lon, lat)
        url = f"{self.base_navitia_url}/coverage/{lon};{lat}/{self.entity_name}/{self._encode_path(object_id)}"
        return await self._get_entity_results(
            url,
            self.entity_name,
            request.to_filters(),
        )
