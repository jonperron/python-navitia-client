from dataclasses import dataclass
from typing import Any, Optional, Sequence


@dataclass
class Code:
    """External identifier of a Navitia object (``type``: source, uic...)."""

    type: str
    value: str

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Code":
        return cls(
            type=payload["type"],
            value=payload["value"],
        )

    @classmethod
    def list_from_payload(cls, payload: dict[str, Any]) -> Optional[Sequence["Code"]]:
        """Parse the ``codes`` key of an object payload, or None when absent."""
        codes = payload.get("codes")
        return None if codes is None else [cls.from_payload(code) for code in codes]
