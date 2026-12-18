from typing import Any
from urllib.parse import quote, urlencode
from requests import Response, Session  # type: ignore

from navitia_client.client.exceptions import (
    NavitiaAccessTokenMissingError,
    NavitiaForbiddenAccessError,
    NavitiaNotFoundError,
    NavitiaUnknownObjectError,
    NavitiaUnableToParseError,
)


class ApiBaseClient:
    """Common base client for API calls."""

    def __init__(self, auth_token: str, base_navitia_url: str) -> None:
        # Endpoints are built as f"{base}/...": drop a trailing slash once here.
        self.base_navitia_url = base_navitia_url.rstrip("/")
        self.session = Session()
        self.session.headers.update({"Authorization": auth_token})

    @staticmethod
    def _check_response_for_exception(response: Response) -> Response:
        json_payload = response.json()
        if "error" in json_payload:
            error_message = json_payload["error"]["message"]
            match json_payload["error"]["id"]:
                case "unable_to_parse":
                    raise NavitiaUnableToParseError(error_message)
                case "unknown_object":
                    raise NavitiaUnknownObjectError(error_message)
                case "no_solution":
                    raise NavitiaNotFoundError(error_message)

        if "message" in json_payload:
            error_message = json_payload["message"]
            if "no token" in error_message:
                raise NavitiaAccessTokenMissingError(error_message)
            if " either read-protected or not readable" in error_message:
                raise NavitiaForbiddenAccessError(error_message)

        return response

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
        # quote() leaves "." and ".." as is and requests would collapse them.
        if any(segment in ("", ".", "..") for segment in segments):
            raise ValueError("Path segments must not be empty, '.' or '..'")
        # Keep ':' readable (Navitia ids such as stop_point:SA:1); encode the rest.
        return "/".join(quote(segment, safe=":") for segment in segments)

    def get_navitia_api(self, endpoint: str) -> Response:
        return self._check_response_for_exception(self.session.get(endpoint))
