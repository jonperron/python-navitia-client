from typing import Any, Sequence
from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.place import PlaceRequest
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.place import Place


class AsyncPlacesApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching place information.

    See https://doc.navitia.io/#places
    """

    @staticmethod
    def _get_pt_objects_from_response(response: Any) -> Sequence[Place]:
        """Transform raw API response data into a list of Place objects.

        Args:
            response: The raw API response data.

        Returns:
            A list of Place objects.
        """
        entities = []
        for entity_data in response:
            entities.append(Place.from_payload(entity_data))
        return entities

    async def list_places(
        self,
        region_id: str,
        request: PlaceRequest,
    ) -> NavitiaResponse[Place]:
        """Retrieve a list of places based on the provided query and region ID.

        Args:
            region_id: The region ID.
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Place objects matching the query.
        """
        return await self._list_places(
            f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/places",
            request,
        )

    async def list_global_places(self, request: PlaceRequest) -> NavitiaResponse[Place]:
        """Retrieve a list of places without a coverage (beta ``/places``).

        Args:
            request: The request object containing query parameters.

        Returns:
            A NavitiaResponse of Place objects matching the query.
        """
        return await self._list_places(f"{self.base_navitia_url}/places", request)

    async def _list_places(
        self, request_url: str, request: PlaceRequest
    ) -> NavitiaResponse[Place]:
        results = await self.get_navitia_api(
            request_url + self._generate_filter_query(request.to_filters())
        )
        payload = results.json()
        raw_results = payload["places"]
        return self._build_response(
            payload, self._get_pt_objects_from_response(raw_results)
        )
