from abc import ABC, abstractmethod
from typing import Any, Generic, Sequence, TypeVar
from urllib.parse import quote

from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.base_entity_request import BasePTEntityRequest
from navitia_client.entities.response.company import Company
from navitia_client.entities.response.disruption import Disruption
from navitia_client.entities.response.line_and_route import Line, Route
from navitia_client.entities.response.network import Network
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.physical_mode import CommercialMode, PhysicalMode
from navitia_client.entities.response.stop_area import StopArea, StopPoint
from navitia_client.entities.response.vehicle_journey import VehicleJourney

TEntity = TypeVar(
    "TEntity",
    Network,
    Line,
    Route,
    StopPoint,
    StopArea,
    CommercialMode,
    PhysicalMode,
    Disruption,
    Company,
    VehicleJourney,
)


class AsyncEntityApi(Generic[TEntity], ABC):
    """Abstract base class for API clients dealing with entities in the Navitia API.

    This class provides common functionality for all PT entity API clients including
    methods to fetch entities by region, coordinates, or ID.

    Attributes:
        entity_name: Name of the entity.
        base_navitia_url: Base URL of the Navitia API.
        get_navitia_api: Method to get the Navitia API.
    """

    entity_name: str
    base_navitia_url: str
    get_navitia_api: Any

    @staticmethod
    @abstractmethod
    def _generate_filter_query(filters: dict[str, Any]) -> str:
        """Generate the query string for the given filters (provided by AsyncApiBaseClient)."""
        raise NotImplementedError

    @staticmethod
    @abstractmethod
    def _get_entity_from_response(raw_entity_response: Any) -> Sequence[TEntity]:
        """Extract entity instances from the raw API response.

        Args:
            raw_entity_response: Raw API response containing entity data.

        Returns:
            List of entity instances.
        """
        raise NotImplementedError

    async def _get_entity_results(
        self, url: str, entity: str, filters: dict[str, Any]
    ) -> NavitiaResponse[TEntity]:
        """Fetch entity results from the API.

        Args:
            url: API endpoint URL.
            entity: Name of the entity.
            filters: Dictionary of filters.

        Returns:
            List of entity instances, in a NavitiaResponse.
        """
        query_string = self._generate_filter_query(filters)
        response = await self.get_navitia_api(url + query_string)
        payload = response.json()
        # The result key is not envelope: /disruptions would fill both.
        envelope = {key: value for key, value in payload.items() if key != entity}
        return AsyncApiBaseClient._build_response(
            envelope, self._get_entity_from_response(payload[entity])
        )

    @staticmethod
    def _entity_filters(request: BasePTEntityRequest) -> dict[str, Any]:
        """Build the query filters sent for this collection.

        Args:
            request: Request parameters for filtering.

        Returns:
            Dictionary of filters.
        """
        return request.to_filters()

    async def list_entity_collection_from_parent(
        self,
        region_id: str,
        parent_collection: str,
        parent_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[TEntity]:
        """List entities attached to a parent object in a given region.

        Calls /coverage/{region_id}/{parent_collection}/{parent_id}/{collection},
        e.g. the routes of a line or the lines of a stop area.

        Args:
            region_id: ID of the region.
            parent_collection: Collection of the parent object (e.g. 'lines').
            parent_id: ID of the parent object.
            request: Request parameters for filtering.

        Returns:
            List of entities, in a NavitiaResponse.

        Raises:
            ValueError: If a path segment is empty, '.' or '..'.
        """
        parts = (region_id, parent_collection, parent_id)
        # quote() leaves "." and ".." as is and the HTTP client would collapse them.
        if any(part in ("", ".", "..") for part in parts):
            raise ValueError("Path segments must not be empty, '.' or '..'")
        # Keep ':' readable (Navitia ids such as line:RAT:M1); encode the rest,
        # including '/', so a value cannot add or change path segments.
        segments = "/".join(quote(part, safe=":") for part in parts)
        url = f"{self.base_navitia_url}/coverage/{segments}/{self.entity_name}"
        return await self._get_entity_results(
            url, self.entity_name, self._entity_filters(request)
        )

    @abstractmethod
    async def list_entity_collection_from_region(
        self,
        region_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[TEntity]:
        """List entities for a given region.

        Args:
            region_id: ID of the region.
            request: Request parameters for filtering.

        Returns:
            List of entities, in a NavitiaResponse.
        """
        raise NotImplementedError

    @abstractmethod
    async def get_entity_by_id(
        self,
        region_id: str,
        object_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[TEntity]:
        """Get an entity by its ID in a given region.

        Args:
            region_id: ID of the region.
            object_id: ID of the entity.
            request: Request parameters for filtering.

        Returns:
            List of entities, in a NavitiaResponse.
        """
        raise NotImplementedError

    @abstractmethod
    async def list_entity_collection_from_coordinates(
        self,
        lon: float,
        lat: float,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[TEntity]:
        """List entities for given geographic coordinates.

        Args:
            lon: Longitude.
            lat: Latitude.
            request: Request parameters for filtering.

        Returns:
            List of entities, in a NavitiaResponse.
        """
        raise NotImplementedError

    @abstractmethod
    async def get_entity_by_id_and_coordinates(
        self,
        lon: float,
        lat: float,
        object_id: str,
        request: BasePTEntityRequest,
    ) -> NavitiaResponse[TEntity]:
        """Get an entity by its ID for given geographic coordinates.

        Args:
            lon: Longitude.
            lat: Latitude.
            object_id: ID of the entity.
            request: Request parameters for filtering.

        Returns:
            List of entities, in a NavitiaResponse.
        """
        raise NotImplementedError
