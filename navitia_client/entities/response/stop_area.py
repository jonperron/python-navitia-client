from dataclasses import dataclass
from typing import Any, Optional, Sequence


from .base_entity import BaseEntity
from .coord import Coord
from .administrative_region import AdministrativeRegion
from .code import Code
from .pathway import Pathway


@dataclass
class StopArea(BaseEntity):
    label: str
    coord: Optional[Coord]
    administrative_regions: Optional[Sequence[AdministrativeRegion]]
    stop_points: Optional[Sequence["StopPoint"]]
    codes: Optional[Sequence[Code]] = None
    geojson: Optional[dict[str, Any]] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "StopArea":
        administrative_regions = (
            [
                AdministrativeRegion.from_payload(region)
                for region in payload["administrative_regions"]
            ]
            if "administrative_regions" in payload
            else None
        )

        stop_points = (
            [
                StopPoint.from_payload(stop_point)
                for stop_point in payload["stop_points"]
            ]
            if "stop_points" in payload
            else None
        )

        return cls(
            id=payload["id"],
            name=payload["name"],
            label=payload["label"],
            coord=Coord.from_payload(payload["coord"])
            if payload.get("coord")
            else None,
            administrative_regions=administrative_regions,
            stop_points=stop_points,
            codes=Code.list_from_payload(payload),
            geojson=payload.get("geojson"),
        )


@dataclass
class StopPoint(BaseEntity):
    label: str
    coord: Optional[Coord]
    administrative_regions: Optional[Sequence[AdministrativeRegion]]
    equipments: Sequence[str]
    stop_area: Optional[StopArea]
    codes: Optional[Sequence[Code]] = None
    geojson: Optional[dict[str, Any]] = None
    access_points: Optional[Sequence[Pathway]] = None

    @classmethod
    def from_payload(
        cls,
        payload: dict[str, Any],
    ) -> "StopPoint":
        administrative_regions = (
            [
                AdministrativeRegion.from_payload(region)
                for region in payload["administrative_regions"]
            ]
            if "administrative_regions" in payload
            else None
        )

        stop_area = (
            StopArea.from_payload(payload["stop_area"])
            if "stop_area" in payload
            else None
        )
        return cls(
            id=payload["id"],
            name=payload["name"],
            label=payload["label"],
            coord=Coord.from_payload(payload["coord"])
            if payload.get("coord")
            else None,
            administrative_regions=administrative_regions,
            equipments=payload["equipments"],
            stop_area=stop_area,
            codes=Code.list_from_payload(payload),
            geojson=payload.get("geojson"),
            access_points=[
                Pathway.from_payload(data) for data in payload["access_points"]
            ]
            if "access_points" in payload
            else None,
        )
