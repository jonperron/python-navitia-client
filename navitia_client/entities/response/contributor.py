from dataclasses import dataclass
from typing import Any, Optional

from navitia_client.entities.response.base_entity import BaseEntity


@dataclass
class Contributor(BaseEntity):
    license: Optional[str]
    website: Optional[str]

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Contributor":
        return cls(
            id=payload["id"],
            name=payload["name"],
            license=payload.get("license"),
            website=payload.get("website"),
        )
