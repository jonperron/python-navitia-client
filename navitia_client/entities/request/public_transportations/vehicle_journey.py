from dataclasses import dataclass, field
from typing import Any, Dict, Optional


from navitia_client.entities.request.base_entity_request import BasePTEntityRequest


@dataclass
class VehicleJourneyRequest(BasePTEntityRequest):
    """
    Request class for VehicleJourney entity queries.

    Inherits all parameters from BasePTEntityRequest:
    - count: Maximum number of results (default is 10)
    - start_page: Page number to start from (default is 0)
    - depth: Search depth (default is 1)
    - odt: ODT level filter (default is "all"), sent as odt_level on lines only
    - distance: Maximum search distance (default is 200)
    - headsign: Optional line headsign
    - since: Optional datetime filter (for vehicle_journeys and disruptions)
    - until: Optional datetime filter (for vehicle_journeys and disruptions)
    - disable_geojson: Whether to disable GeoJSON in response (default is False)
    - disable_disruption: Whether to disable disruption info (default is False)
    - filter: Optional Navitia filter on the collection

    Adds:
    - data_freshness: Optional "base_schedule" or "realtime", used with
      since/until (Navitia default is base_schedule)
    """

    data_freshness: Optional[str] = field(default=None, kw_only=True)

    def to_filters(self) -> Dict[str, Any]:
        filters = super().to_filters()
        if self.data_freshness is not None:
            filters["data_freshness"] = self.data_freshness
        return filters
