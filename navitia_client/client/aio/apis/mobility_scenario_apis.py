from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.entities.request.mobility_scenario import MobilityScenarioRequest
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.mobility_scenario import MobilityScenario


class AsyncMobilityScenariosApiClient(AsyncApiBaseClient):
    """Client class to interact with the Navitia API for fetching mobility scenarios.

    Mobility scenarios define geographic zones and time-bounded events that
    override journey parameters when computing journeys. Not enabled on every
    coverage.

    See https://doc.navitia.io/#mobility-scenarios
    """

    async def list_mobility_scenarios(
        self, region_id: str, request: MobilityScenarioRequest
    ) -> NavitiaResponse[MobilityScenario]:
        """List the mobility scenarios of a region
        (/coverage/{region_id}/mobility_scenarios).

        Args:
            region_id: The region ID (coverage identifier).
            request: The request object; the endpoint takes no parameter.

        Returns:
            A NavitiaResponse of MobilityScenario objects, in the order Navitia
            returns them.

        Raises:
            ValueError: If region_id is empty, '.' or '..'.
        """
        url = f"{self.base_navitia_url}/coverage/{self._encode_path(region_id)}/mobility_scenarios"
        results = await self.get_navitia_api(
            url + self._generate_filter_query(request.to_filters())
        )
        # The payload is keyed by scenario id, with no envelope around it.
        return NavitiaResponse(
            results=[
                MobilityScenario.from_payload(scenario_id, payload)
                for scenario_id, payload in results.json().items()
            ]
        )
