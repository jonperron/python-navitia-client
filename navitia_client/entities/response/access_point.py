from dataclasses import dataclass
from typing import Any, Optional

from .base_entity import BaseEntity
from .coord import Coord


@dataclass
class AccessPoint(BaseEntity):
    """Physical entry or exit connecting the street to a station.

    embedded_type is "pt_access_point" (linked to a stop point) or
    "poi_access_point" (linked to a POI).
    """

    coord: Optional[Coord]
    access_point_code: str
    embedded_type: Optional[str] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "AccessPoint":
        return cls(
            id=payload["id"],
            name=payload.get("name", ""),
            coord=Coord.from_payload(payload["coord"])
            if payload.get("coord")
            else None,
            access_point_code=payload.get("access_point_code", ""),
            embedded_type=payload.get("embedded_type"),
        )
