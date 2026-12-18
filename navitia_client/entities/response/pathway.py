from dataclasses import dataclass
from typing import Any, Optional

from .base_entity import BaseEntity
from .coord import Coord


@dataclass
class Pathway(BaseEntity):
    """Indoor route from a stop point to an access point.

    Carries the access point fields plus the passage details. Found in a stop
    point's `access_points` array and in the `vias` of journey walking
    sections. length is in centimeters, traversal_time in seconds, min_width
    in centimeters.
    """

    is_entrance: Optional[bool]
    is_exit: Optional[bool]
    length: Optional[int]
    traversal_time: Optional[int]
    coord: Optional[Coord] = None
    access_point_code: Optional[str] = None
    embedded_type: Optional[str] = None
    pathway_mode: Optional[int] = None
    stair_count: Optional[int] = None
    max_slope: Optional[int] = None
    min_width: Optional[int] = None
    signposted_as: Optional[str] = None
    reversed_signposted_as: Optional[str] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Pathway":
        return cls(
            id=payload["id"],
            name=payload.get("name", ""),
            is_entrance=payload.get("is_entrance"),
            is_exit=payload.get("is_exit"),
            length=payload.get("length"),
            traversal_time=payload.get("traversal_time"),
            coord=Coord.from_payload(payload["coord"])
            if payload.get("coord")
            else None,
            access_point_code=payload.get("access_point_code"),
            embedded_type=payload.get("embedded_type"),
            pathway_mode=payload.get("pathway_mode"),
            stair_count=payload.get("stair_count"),
            max_slope=payload.get("max_slope"),
            min_width=payload.get("min_width"),
            signposted_as=payload.get("signposted_as"),
            reversed_signposted_as=payload.get("reversed_signposted_as"),
        )
