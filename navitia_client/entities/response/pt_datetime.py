from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional, Sequence

from navitia_client.entities.response.link import Link


@dataclass
class PTDatetime:
    additional_informations: Sequence[str]
    departure_date_time: Optional[datetime]
    arrival_date_time: Optional[datetime]
    links: Sequence[Link]
    date_time: Optional[datetime] = None
    base_date_time: Optional[datetime] = None
    data_freshness: Optional[str] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "PTDatetime":
        return cls(
            additional_informations=[
                additional_information
                for additional_information in payload["additional_informations"]
            ],
            departure_date_time=datetime.strptime(
                payload["departure_date_time"], "%Y%m%d"
            )
            if "departure_date_time" in payload
            else None,
            arrival_date_time=datetime.strptime(payload["arrival_date_time"], "%Y%m%d")
            if "arrival_date_time" in payload
            else None,
            links=[Link.from_payload(link) for link in payload["links"]],
            date_time=_parse_date_time(payload.get("date_time")),
            base_date_time=_parse_date_time(payload.get("base_date_time")),
            data_freshness=payload.get("data_freshness"),
        )


def _parse_date_time(value: Optional[str]) -> Optional[datetime]:
    # Route schedule rows send "" where a vehicle journey does not stop.
    return datetime.strptime(value, "%Y%m%dT%H%M%S") if value else None
