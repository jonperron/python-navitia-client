from dataclasses import dataclass
from typing import Any, Optional, Sequence

from .base_entity import BaseEntity
from .code import Code


@dataclass
class Network(BaseEntity):
    codes: Optional[Sequence[Code]] = None
    geojson: Optional[dict[str, Any]] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Network":
        return cls(
            id=payload["id"],
            name=payload["name"],
            codes=Code.list_from_payload(payload),
            geojson=payload.get("geojson"),
        )
