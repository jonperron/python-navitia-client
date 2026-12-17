from dataclasses import dataclass
from typing import Any, Optional, Sequence

from navitia_client.entities.response.line_and_route import Line
from navitia_client.entities.response.network import Network
from navitia_client.entities.response.stop_area import StopArea
from navitia_client.entities.response.vehicle_journey import VehicleJourney


@dataclass
class TrafficReport:
    network: Network
    vehicle_journeys: Optional[Sequence[VehicleJourney]]
    lines: Optional[Sequence[Line]] = None
    stop_areas: Optional[Sequence[StopArea]] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "TrafficReport":
        return cls(
            network=Network.from_payload(payload["network"]),
            vehicle_journeys=[
                VehicleJourney.from_payload(data)
                for data in payload["vehicle_journeys"]
            ]
            if "vehicle_journeys" in payload
            else None,
            lines=[Line.from_payload(data) for data in payload["lines"]]
            if "lines" in payload
            else None,
            stop_areas=[StopArea.from_payload(data) for data in payload["stop_areas"]]
            if "stop_areas" in payload
            else None,
        )
