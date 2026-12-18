from dataclasses import dataclass
from typing import Any, Optional, Sequence

from .administrative_region import AdministrativeRegion
from .base_entity import BaseEntity
from .coord import Coord
from .stand import Stands, StandStatus


@dataclass
class POIType(BaseEntity):
    pass


@dataclass
class POI(BaseEntity):
    label: str
    poi_type: POIType
    stands: Optional[Stands] = None
    coord: Optional[Coord] = None
    administrative_regions: Optional[Sequence[AdministrativeRegion]] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "POI":
        stands = payload.get("stands")
        return cls(
            id=payload["id"],
            name=payload["name"],
            label=payload["label"],
            poi_type=POIType(
                id=payload["poi_type"]["id"], name=payload["poi_type"]["name"]
            ),
            # stands is only sent for bike-sharing stations
            stands=Stands(
                available_places=stands["available_places"],
                available_bikes=stands["available_bikes"],
                total_stands=stands["total_stands"],
                status=StandStatus(stands["status"]),
            )
            if stands
            else None,
            coord=Coord.from_payload(payload["coord"])
            if payload.get("coord") is not None
            else None,
            administrative_regions=[
                AdministrativeRegion.from_payload(region)
                for region in payload["administrative_regions"]
            ]
            if payload.get("administrative_regions") is not None
            else None,
        )
