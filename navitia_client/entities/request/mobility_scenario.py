from dataclasses import dataclass
from typing import Any

from .base_entity_request import BaseEntityRequest


@dataclass
class MobilityScenarioRequest(BaseEntityRequest):
    """
    Request class for Mobility Scenarios queries.

    The endpoint takes no parameter and is not paginated: count and start_page
    are not sent.
    """

    def to_filters(self) -> dict[str, Any]:
        """
        Converts the MobilityScenarioRequest instance into a dictionary of filters.

        Returns
        -------
        dict[str, Any]
            An empty dictionary: the endpoint takes no query parameter.
        """
        return {}
