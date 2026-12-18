from dataclasses import dataclass
from typing import Any, Dict

from .base_entity_request import BaseEntityRequest


@dataclass
class DirectStopPointRequest(BaseEntityRequest):
    """
    Request class for Direct Stop Points queries.

    The endpoint is not paginated: count and start_page are not sent.

    Attributes
    ----------
    stop_point_id : str
        The origin stop point URI (e.g. "stop_point:RAT:SP:DENFE2").
    line_id : str
        The line to consider (e.g. "line:RAT:M1").
    """

    stop_point_id: str
    line_id: str

    def to_filters(self) -> Dict[str, Any]:
        """
        Converts the DirectStopPointRequest instance into a dictionary of filters.

        Returns
        -------
        Dict[str, Any]
            A dictionary representation of the request filters.
        """
        return {"stop_point_id": self.stop_point_id, "line_id": self.line_id}
