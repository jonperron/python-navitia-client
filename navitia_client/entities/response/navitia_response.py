from dataclasses import dataclass
from typing import Any, Generic, Optional, Sequence, TypeVar

from .context import Context
from .disruption import Disruption
from .pagination import Pagination

T = TypeVar("T")


@dataclass
class NavitiaResponse(Generic[T]):
    """What a list endpoint returns: its results plus the response envelope.

    links holds the top-level hypermedia links (href, rel, type, templated)
    as Navitia returns them.
    """

    results: Sequence[T]
    pagination: Optional[Pagination] = None
    context: Optional[Context] = None
    disruptions: Sequence[Disruption] = ()
    links: Sequence[dict[str, Any]] = ()
