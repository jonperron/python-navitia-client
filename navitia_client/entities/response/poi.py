from dataclasses import dataclass
from typing import Any, Optional

from .base_entity import BaseEntity
from .stand import Stands, StandStatus


@dataclass
class POIType(BaseEntity):
    pass


@dataclass
class POI(BaseEntity):
    label: str
    poi_type: POIType
    stands: Optional[Stands]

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
        )
