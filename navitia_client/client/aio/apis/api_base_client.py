import re
from decimal import Decimal
from typing import Any, Sequence, TypeVar
from urllib.parse import quote, urlencode
from httpx import AsyncClient, Limits, Response

from navitia_client.client.exceptions import (
    NavitiaAccessTokenMissingError,
    NavitiaError,
    NavitiaForbiddenAccessError,
    NavitiaNotFoundError,
    NavitiaUnknownObjectError,
    NavitiaUnableToParseError,
)
from navitia_client.entities.response import (
    Context,
    Disruption,
    NavitiaResponse,
    Pagination,
)

T = TypeVar("T")

# ASCII only: no "/", "_", whitespace, "nan" or "inf" can reach the URL path.
_PLAIN_NUMBER = re.compile(r"[+-]?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][+-]?[0-9]{1,9})?")

DEFAULT_TIMEOUT = 30.0
"""Default HTTP timeout in seconds; pass timeout=None to wait forever."""


def build_http_client(auth_token: str, *, limits: Limits | None = None) -> AsyncClient:
    """Build the HTTP client that sends auth_token on every request.

    limits sets the connection pool limits; None keeps the httpx defaults.
    """
    headers = {"Authorization": auth_token}
    # follow_redirects keeps the redirect handling of the former requests.Session.
    if limits is None:
        # httpx has no public constant for its default limits: omit the argument.
        return AsyncClient(headers=headers, follow_redirects=True)
    return AsyncClient(headers=headers, follow_redirects=True, limits=limits)


class AsyncApiBaseClient:
    """Common base client for API calls."""

    def __init__(
        self,
        auth_token: str,
        base_navitia_url: str,
        timeout: float | None = DEFAULT_TIMEOUT,
        *,
        http_client: AsyncClient | None = None,
    ) -> None:
        """
        Args:
            auth_token: The authorization token for API access.
            base_navitia_url: The base URL for the Navitia API.
            timeout: Seconds to wait for the server on each request (default
                30); None waits forever.
            http_client: HTTP client to send the requests with, for example
                one shared by several API clients; it must carry the
                Authorization header itself. None (default) builds one from
                auth_token.
        """
        # Endpoints are built as f"{base}/...": drop a trailing slash once here.
        self.base_navitia_url = base_navitia_url.rstrip("/")
        self.timeout = timeout
        self.session = (
            build_http_client(auth_token) if http_client is None else http_client
        )

    @staticmethod
    def _check_response_for_exception(response: Response) -> Response:
        json_payload = response.json()
        if "error" in json_payload:
            error = json_payload["error"]
            if not isinstance(error, dict):
                raise NavitiaError(str(error))
            error_message = error.get("message", "")
            match error.get("id"):
                case "unable_to_parse":
                    raise NavitiaUnableToParseError(error_message)
                case "unknown_object":
                    raise NavitiaUnknownObjectError(error_message)
                case "no_solution":
                    raise NavitiaNotFoundError(error_message)
                case error_id:
                    raise NavitiaError(f"{error_id or 'unknown'}: {error_message}")

        if "message" in json_payload:
            error_message = json_payload["message"]
            if "no token" in error_message:
                raise NavitiaAccessTokenMissingError(error_message)
            if " either read-protected or not readable" in error_message:
                raise NavitiaForbiddenAccessError(error_message)

        return response

    @staticmethod
    def _build_response(
        payload: dict[str, Any], results: Sequence[T]
    ) -> NavitiaResponse[T]:
        """Wrap results with the optional top-level pagination, context,
        disruptions and links of the payload."""
        pagination = payload.get("pagination")
        context = payload.get("context")
        return NavitiaResponse(
            results=results,
            pagination=Pagination.from_payload(pagination) if pagination else None,
            context=Context.from_payload(context) if context is not None else None,
            disruptions=_parse_disruptions(payload.get("disruptions") or []),
            links=payload.get("links") or [],
        )

    @staticmethod
    def _generate_filter_query(filters: dict[str, Any]) -> str:
        """Generate an URL-encoded query string from the provided filters.

        List and tuple values are expanded into one parameter per item.
        """
        query = urlencode(filters, doseq=True)
        return f"?{query}" if query else ""

    @staticmethod
    def _encode_path(*segments: str) -> str:
        """Percent-encode each path segment, '/' included, and join them with '/'.

        Raises:
            ValueError: If a segment is empty, '.' or '..'.
        """
        # quote() leaves "." and ".." as is and the HTTP client would collapse them.
        if any(segment in ("", ".", "..") for segment in segments):
            raise ValueError("Path segments must not be empty, '.' or '..'")
        # Keep ':' (ids such as stop_point:SA:1) and ';' (lon;lat regions)
        # readable; both are valid path characters. Encode the rest.
        return "/".join(quote(segment, safe=":;") for segment in segments)

    @staticmethod
    def _check_coordinates(lon: Any, lat: Any) -> None:
        """Check a lon;lat pair before it goes into a URL path unencoded.

        The URL keeps the value as the caller wrote it, so the check runs on
        that text: a plain decimal number (2, 2.37, "48.84", 1e-05).

        Raises:
            ValueError: If a value is not written as a plain number, or is out
                of range (longitude -180..180, latitude -90..90).
        """
        for name, value, limit in (("longitude", lon, 180), ("latitude", lat, 90)):
            # f"{value}" is what the URL builders interpolate.
            text = f"{value}"
            if not _PLAIN_NUMBER.fullmatch(text):
                raise ValueError(f"Invalid {name}: {value!r} is not a number")
            # Decimal compares exactly: no float rounding onto the limit.
            if not -limit <= Decimal(text) <= limit:
                raise ValueError(
                    f"Invalid {name}: {value!r} is not within -{limit}..{limit}"
                )

    @staticmethod
    def _split_resource_path(resource_path: str) -> list[str]:
        """Split a resource path into segments for _encode_path.

        Leading and trailing '/' are dropped ('/lines/l1/' is 'lines/l1'). An
        empty, '.' or '..' segment left inside makes _encode_path raise.
        """
        return resource_path.strip("/").split("/")

    async def get_navitia_api(self, endpoint: str) -> Response:
        return self._check_response_for_exception(
            await self.session.get(endpoint, timeout=self.timeout)
        )


def _parse_disruptions(raw: Sequence[dict[str, Any]]) -> list[Disruption]:
    """Parse the envelope disruptions, skipping any one that does not parse."""
    # Every list endpoint now reads them (journeys, departures...): one
    # real-time disruption of an unexpected shape must not fail the call.
    disruptions = []
    for data in raw:
        try:
            disruptions.append(Disruption.from_payload(data))
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
    return disruptions
