from dataclasses import dataclass
from typing import Any, Optional

from navitia_client.entities.response.display_information import DisplayInformation
from navitia_client.entities.response.line_and_route import Route
from navitia_client.entities.response.stop_area import StopPoint
from navitia_client.entities.response.stop_datetime import StopDateTime


@dataclass
class Departure:
    route: Route
    stop_date_time: StopDateTime
    stop_point: StopPoint
    display_informations: Optional[DisplayInformation] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Departure":
        return cls(
            route=Route.from_payload(payload["route"]),
            stop_point=StopPoint.from_payload(payload["stop_point"]),
            stop_date_time=StopDateTime.from_payload(payload["stop_date_time"]),
            display_informations=DisplayInformation.from_payload(
                payload["display_informations"]
            )
            if payload.get("display_informations") is not None
            else None,
        )
