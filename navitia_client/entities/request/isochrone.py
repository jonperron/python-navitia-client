from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional, Sequence

from .base_entity_request import BaseEntityRequest


@dataclass
class IsochroneRequest(BaseEntityRequest):
    """
    Request class for Isochrone queries.

    Attributes
    ----------
    from_ : Optional[str], optional
        The departure point, for a "departure after" isochrone. Exactly one
        of `from_` or `to` is required.
    start_datetime : datetime, optional
        The starting date and time for the isochrone calculation (default is datetime.now()).
    boundary_duration : Sequence[int], optional
        List of durations in seconds defining the isochrones boundaries (default is empty list).
    to : Optional[str], optional
        The arrival point, for an "arrival before" isochrone. Exactly one
        of `from_` or `to` is required.
    forbidden_uris : Optional[Sequence[str]], optional
        Public transport objects to avoid: lines, modes, networks, etc.
    first_section_mode : Optional[Sequence[str]], optional
        Modes of transportation for the first section of the journey (default is None).
    last_section_mode : Optional[Sequence[str]], optional
        Modes of transportation for the last section of the journey (default is None).
    min_duration : Optional[int], optional
        The minimum duration for the isochrone calculation (default is None).
    max_duration : Optional[int], optional
        The maximum duration for the isochrone calculation (default is None).
    """

    from_: Optional[str] = None
    start_datetime: datetime = field(default_factory=datetime.now)
    boundary_duration: Sequence[int] = field(default_factory=list)
    to: Optional[str] = None
    first_section_mode: Optional[Sequence[str]] = None
    last_section_mode: Optional[Sequence[str]] = None
    min_duration: Optional[int] = None
    max_duration: Optional[int] = None
    forbidden_uris: Optional[Sequence[str]] = None

    def __post_init__(self) -> None:
        if self.from_ is None and self.to is None:
            raise ValueError("IsochroneRequest needs 'from_' or 'to'")
        if self.from_ is not None and self.to is not None:
            raise ValueError("IsochroneRequest takes 'from_' or 'to', not both")

    def to_filters(self) -> Dict[str, Any]:
        """
        Converts the IsochroneRequest instance into a dictionary of filters.

        Returns
        -------
        Dict[str, Any]
            A dictionary representation of the request filters.
        """
        self.__post_init__()  # fields are mutable: recheck before sending
        filters: Dict[str, Any] = {
            "datetime": self.start_datetime.isoformat(),
            "boundary_duration[]": self.boundary_duration,
        }

        if self.from_ is not None:
            filters["from"] = self.from_

        if self.to is not None:
            filters["to"] = self.to

        if self.min_duration is not None:
            filters["min_duration"] = self.min_duration

        if self.first_section_mode:
            filters["first_section_mode[]"] = self.first_section_mode

        if self.last_section_mode:
            filters["last_section_mode[]"] = self.last_section_mode

        if self.max_duration is not None:
            filters["max_duration"] = self.max_duration

        if self.forbidden_uris:
            filters["forbidden_uris[]"] = self.forbidden_uris

        return filters
