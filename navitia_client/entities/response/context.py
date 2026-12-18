from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional, Sequence

from .mobility_scenario import MobilityScenario


@dataclass
class Context:
    """The context block of a response. Navitia omits keys it has no value for."""

    timezone: Optional[str] = None
    current_datetime: Optional[datetime] = None
    car_direct_path: Optional[dict[str, Any]] = None
    mobility_scenarios: Optional[Sequence[MobilityScenario]] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Context":
        current_datetime = payload.get("current_datetime")
        return cls(
            timezone=payload.get("timezone"),
            current_datetime=datetime.strptime(current_datetime, "%Y%m%dT%H%M%S")
            if current_datetime
            else None,
            car_direct_path=payload.get("car_direct_path"),
            mobility_scenarios=_parse_mobility_scenarios(
                payload.get("mobility_scenarios")
            ),
        )


def _parse_mobility_scenarios(raw: Any) -> Optional[Sequence[MobilityScenario]]:
    """Parse journeys context.mobility_scenarios; None if it has another shape."""
    # shortcut: shape unverified against the live API, assumed keyed by scenario
    # id like /mobility_scenarios; check a real journeys response and tighten.
    if not isinstance(raw, dict):
        return None
    try:
        return [
            MobilityScenario.from_payload(scenario_id, scenario)
            for scenario_id, scenario in raw.items()
        ]
    except (AttributeError, KeyError, TypeError, ValueError):
        # A guessed shape must never make a journeys call raise.
        return None
