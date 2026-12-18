from dataclasses import dataclass
from datetime import datetime
from typing import Any, Sequence


@dataclass
class MobilityEvent:
    """A time-bounded event that activates scenarios of a mobility scenario."""

    from_datetime: datetime
    to_datetime: datetime
    departure_scenario: str | None
    arrival_scenario: str | None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "MobilityEvent":
        return cls(
            from_datetime=datetime.strptime(payload["from_datetime"], "%Y%m%dT%H%M%S"),
            to_datetime=datetime.strptime(payload["to_datetime"], "%Y%m%dT%H%M%S"),
            departure_scenario=payload.get("departure_scenario"),
            arrival_scenario=payload.get("arrival_scenario"),
        )


@dataclass
class MobilityScenario:
    """A mobility scenario: a geographic zone and the events during which its
    scenarios override journey parameters.

    shape is the GeoJSON FeatureCollection as Navitia returns it. scenarios
    maps each scenario name to its journey parameter overrides (for example
    forbidden_uris, allowed_id, max_walking_duration_to_pt, min_nb_journeys,
    max_nb_journeys).
    """

    id: str
    name: str | None
    shape: dict[str, Any]
    scenarios: dict[str, dict[str, Any]]
    events: Sequence[MobilityEvent]

    @classmethod
    def from_payload(
        cls, scenario_id: str, payload: dict[str, Any]
    ) -> "MobilityScenario":
        return cls(
            id=scenario_id,
            name=payload.get("name"),
            shape=payload["shape"],
            scenarios={
                name: scenario.get("journey_parameters", {})
                for name, scenario in payload.get("scenarios", {}).items()
            },
            events=[
                MobilityEvent.from_payload(event) for event in payload.get("events", [])
            ],
        )
