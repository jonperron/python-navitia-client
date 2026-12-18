from dataclasses import dataclass
from typing import Any, Sequence


@dataclass
class DirectStopPoints:
    """Stop points reachable without transfer from an origin stop point on a line.

    Navitia returns only the id of each accessible stop point.
    """

    from_stop_point_id: str
    accessible_stop_point_ids: Sequence[str]

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "DirectStopPoints":
        return cls(
            from_stop_point_id=payload["from_stop_point_id"],
            accessible_stop_point_ids=[
                stop_point["id"]
                for stop_point in payload.get("accessible_stop_points", [])
            ],
        )
