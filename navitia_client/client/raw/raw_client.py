from typing import Any
from httpx import Client, Response

from navitia_client.client.apis.api_base_client import DEFAULT_TIMEOUT, ApiBaseClient


class RawClient:
    """
    Client to perform raw calls on the APIs.

    This class is intended for debug purposes.

    Attributes:
        base_navitia_url (str): The base URL for the Navitia API.
        session (httpx.Client): The client used to make HTTP requests with the provided authorization token.
    """

    def __init__(
        self,
        auth_token: str,
        base_navitia_url: str,
        timeout: float | None = DEFAULT_TIMEOUT,
    ) -> None:
        """
        Initialize the RawClient with an authorization token and base URL.

        Args:
            auth_token (str): The authorization token for API access.
            base_navitia_url (str): The base URL for the Navitia API.
            timeout (float | None): Seconds to wait for the server on each
                request (default 30); None waits forever.
        """
        # Endpoints are built as f"{base}/...": drop a trailing slash once here.
        self.base_navitia_url = base_navitia_url.rstrip("/")
        self.timeout = timeout
        # follow_redirects keeps the redirect handling of the former requests.Session.
        self.session = Client(
            headers={"Authorization": auth_token}, follow_redirects=True
        )

    _generate_filter_query = staticmethod(ApiBaseClient._generate_filter_query)

    def call_api(self, endpoint: str, filters: dict[str, Any]) -> Response:
        """
        Perform a GET request to the specified API endpoint with the given filters.

        Args:
            endpoint (str): The API endpoint to call.
            filters (dict[str, Any]): A dictionary of filters to include in the API call.

        Returns:
            httpx.Response: The response from the API call.
        """
        request_url = (
            f"{self.base_navitia_url}/{endpoint.lstrip('/')}/"
            + self._generate_filter_query(filters)
        )
        response = self.session.get(request_url, timeout=self.timeout)
        return response
