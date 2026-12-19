from typing import Any, Sequence
from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.place import Place


class AsyncInvertedGeocodingApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for performing inverted geocoding operations.

    See https://doc.navitia.io/#coord
    """

    @staticmethod
    def _get_regions_from_response(response: Any) -> Sequence[Place]:
        """Convert raw response data into a list of Place objects.

        Args:
            response: The raw response data from the API containing places' information.

        Returns:
            A list of Place objects created from the raw response data.
        """
        entities = []
        for entity_data in response:
            entities.append(Place.from_payload(entity_data))

        return entities

    async def get_address_and_region_from_coordinates(
        self, lon: float, lat: float
    ) -> NavitiaResponse[Place]:
        """Retrieve address and region information based on given coordinates.

        Args:
            lon: The longitude of the location.
            lat: The latitude of the location.

        Returns:
            A NavitiaResponse of Place objects representing the address and region information.
        """
        self._check_coordinates(lon, lat)
        result = await self.get_navitia_api(
            f"{self.base_navitia_url}/places/{lon};{lat}",
        )
        payload = result.json()
        places = self._get_regions_from_response(payload["places"])
        return self._build_response(payload, places)

    async def get_address_and_region_from_id(self, id: str) -> NavitiaResponse[Place]:
        """Retrieve address and region information based on a given place ID.

        Args:
            id: The identifier of the place.

        Returns:
            A NavitiaResponse of Place objects representing the address and region information.
        """
        result = await self.get_navitia_api(
            f"{self.base_navitia_url}/places/{self._encode_path(id)}"
        )
        payload = result.json()
        places = self._get_regions_from_response(payload["places"])
        return self._build_response(payload, places)

    async def get_address_from_region_coordinates_and_coordinates(
        self, region_lon: float, region_lat: float, lon: float, lat: float
    ) -> NavitiaResponse[Place]:
        """Retrieve address information based on region coordinates and specific coordinates.

        Args:
            region_lon: The longitude of the region.
            region_lat: The latitude of the region.
            lon: The longitude of the specific location.
            lat: The latitude of the specific location.

        Returns:
            A NavitiaResponse of Place objects representing the address information.
        """
        self._check_coordinates(region_lon, region_lat)
        self._check_coordinates(lon, lat)
        result = await self.get_navitia_api(
            f"{self.base_navitia_url}/coverage/{region_lon};{region_lat}/places/{lon};{lat}"
        )
        payload = result.json()
        places = self._get_regions_from_response(payload["places"])
        return self._build_response(payload, places)

    async def get_address_from_region_coordinates_and_id(
        self, region_lon: float, region_lat: float, id: str
    ) -> NavitiaResponse[Place]:
        """Retrieve address information based on region coordinates and a specific place ID.

        Args:
            region_lon: The longitude of the region.
            region_lat: The latitude of the region.
            id: The identifier of the place.

        Returns:
            A NavitiaResponse of Place objects representing the address information.
        """
        self._check_coordinates(region_lon, region_lat)
        result = await self.get_navitia_api(
            f"{self.base_navitia_url}/coverage/{region_lon};{region_lat}/places/{self._encode_path(id)}"
        )
        payload = result.json()
        places = self._get_regions_from_response(payload["places"])
        return self._build_response(payload, places)

    async def get_address_from_region_id_and_coordinates(
        self, region_id: str, lon: float, lat: float
    ) -> NavitiaResponse[Place]:
        """Retrieve address information based on a region ID and specific coordinates.

        Args:
            region_id: The identifier of the region.
            lon: The longitude of the specific location.
            lat: The latitude of the specific location.

        Returns:
            A NavitiaResponse of Place objects representing the address information.
        """
        self._check_coordinates(lon, lat)
        result = await self.get_navitia_api(
            f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/places/{lon};{lat}"
        )
        payload = result.json()
        places = self._get_regions_from_response(payload["places"])
        return self._build_response(payload, places)

    async def get_address_from_region_id_and_id(
        self, region_id: str, id: str
    ) -> NavitiaResponse[Place]:
        """Retrieve address information based on a region ID and a specific place ID.

        Args:
            region_id: The identifier of the region.
            id: The identifier of the place.

        Returns:
            A NavitiaResponse of Place objects representing the address information.
        """
        result = await self.get_navitia_api(
            f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/places/{self._encode_path(id)}"
        )
        payload = result.json()
        places = self._get_regions_from_response(payload["places"])
        return self._build_response(payload, places)
