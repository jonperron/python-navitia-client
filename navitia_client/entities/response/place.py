from dataclasses import dataclass
from typing import Any, Optional

from .address import Address
from .administrative_region import AdministrativeRegion
from .base_entity import BaseEntity
from .poi import POI
from .stop_area import StopArea, StopPoint


@dataclass
class PlaceEmbeddedType:
    administrative_region: AdministrativeRegion
    stop_area: StopArea
    stop_point: StopPoint
    address: Address
    poi: POI


@dataclass
class Place(BaseEntity):
    quality: Optional[int]  # deprecated by Navitia, may be absent
    embedded_type: str
    stop_area: Optional[StopArea]
    stop_point: Optional[StopPoint]
    address: Optional[Address] = None
    poi: Optional[POI] = None
    administrative_region: Optional[AdministrativeRegion] = None
    distance: Optional[int] = None  # meters, sent by places_nearby only

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Place":
        return cls(
            id=payload["id"],
            name=payload["name"],
            embedded_type=payload["embedded_type"],
            quality=payload.get("quality"),
            stop_area=StopArea.from_payload(payload["stop_area"])
            if "stop_area" in payload
            else None,
            stop_point=StopPoint.from_payload(payload["stop_point"])
            if "stop_point" in payload
            else None,
            address=Address.from_payload(payload["address"])
            if "address" in payload
            else None,
            poi=POI.from_payload(payload["poi"]) if "poi" in payload else None,
            administrative_region=AdministrativeRegion.from_payload(
                payload["administrative_region"]
            )
            if "administrative_region" in payload
            else None,
            distance=int(payload["distance"]) if "distance" in payload else None,
        )
