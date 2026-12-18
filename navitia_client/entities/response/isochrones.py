from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

from navitia_client.entities.response.place import Place


def _parse_datetime(value: Optional[str]) -> Optional[datetime]:
    return datetime.strptime(value, "%Y%m%dT%H%M%S") if value else None


def _parse_place(value: Optional[dict[str, Any]]) -> Optional[Place]:
    return Place.from_payload(value) if value else None


@dataclass
class Isochrone:
    """One isochrone step: a multi-polygon reachable within a duration.

    Only `geojson` is always present (KeyError if missing); `from_` is set
    for a "departure after" isochrone and `to` for an "arrival before" one.
    """

    from_: Optional[Place] = None
    geojson: Any = None
    max_date_time: Optional[datetime] = None
    max_duration: Optional[int] = None
    min_date_time: Optional[datetime] = None
    min_duration: Optional[int] = None
    requested_date_time: Optional[datetime] = None
    to: Optional[Place] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Isochrone":
        return cls(
            from_=_parse_place(payload.get("from")),
            geojson=payload["geojson"],  # the one key the doc always shows
            max_date_time=_parse_datetime(payload.get("max_date_time")),
            max_duration=payload.get("max_duration"),
            min_date_time=_parse_datetime(payload.get("min_date_time")),
            min_duration=payload.get("min_duration"),
            requested_date_time=_parse_datetime(payload.get("requested_date_time")),
            to=_parse_place(payload.get("to")),
        )
