from dataclasses import dataclass
from typing import Any


@dataclass
class Coord:
    lon: float
    lat: float

    @classmethod
    def from_payload(cls, payload: Any) -> "Coord":
        # Navitia sends coordinates as strings
        return cls(lon=float(payload["lon"]), lat=float(payload["lat"]))
