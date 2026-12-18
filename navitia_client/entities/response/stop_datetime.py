from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional, Sequence

from navitia_client.entities.response.link import Link
from navitia_client.entities.response.stop_area import StopPoint


@dataclass
class StopDateTime:
    additional_informations: Optional[Sequence[str]]
    arrival_date_time: datetime
    base_arrival_date_time: Optional[datetime]
    base_departure_date_time: Optional[datetime]
    data_freshness: Optional[str]
    departure_date_time: datetime
    links: Optional[Sequence[Link]]
    stop_point: Optional[StopPoint] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "StopDateTime":
        return cls(
            additional_informations=payload.get("additional_informations"),
            arrival_date_time=datetime.strptime(
                payload["arrival_date_time"], "%Y%m%dT%H%M%S"
            ),
            # absent on stops added by realtime
            base_arrival_date_time=datetime.strptime(
                payload["base_arrival_date_time"], "%Y%m%dT%H%M%S"
            )
            if payload.get("base_arrival_date_time")
            else None,
            # absent on stops added by realtime
            base_departure_date_time=datetime.strptime(
                payload["base_departure_date_time"], "%Y%m%dT%H%M%S"
            )
            if payload.get("base_departure_date_time")
            else None,
            data_freshness=payload.get("data_freshness"),
            departure_date_time=datetime.strptime(
                payload["departure_date_time"], "%Y%m%dT%H%M%S"
            ),
            links=[Link.from_payload(link) for link in payload["links"]]
            if payload.get("links") is not None
            else None,
            stop_point=StopPoint.from_payload(payload["stop_point"])
            if payload.get("stop_point") is not None
            else None,
        )
