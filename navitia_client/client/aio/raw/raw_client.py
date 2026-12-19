from typing import Any
from httpx import AsyncClient, Response

from navitia_client.client.aio.apis.api_base_client import (
    DEFAULT_TIMEOUT,
    AsyncApiBaseClient,
    build_http_client,
)


class AsyncRawClient:
    """
    Client to perform raw calls on the APIs.

    This class is intended for debug purposes.

    Attributes:
        base_navitia_url (str): The base URL for the Navitia API.
        session (httpx.AsyncClient): The client used to make HTTP requests with the provided authorization token.
    """

    def __init__(
        self,
        auth_token: str,
        base_navitia_url: str,
        timeout: float | None = DEFAULT_TIMEOUT,
        *,
        http_client: AsyncClient | None = None,
    ) -> None:
        """
        Initialize the RawClient with an authorization token and base URL.

        Args:
            auth_token (str): The authorization token for API access.
            base_navitia_url (str): The base URL for the Navitia API.
            timeout (float | None): Seconds to wait for the server on each
                request (default 30); None waits forever.
            http_client (httpx.AsyncClient | None): HTTP client to send the
                requests with; it must carry the Authorization header itself.
                None (default) builds one from auth_token.
        """
        # Endpoints are built as f"{base}/...": drop a trailing slash once here.
        self.base_navitia_url = base_navitia_url.rstrip("/")
        self.timeout = timeout
        self.session = (
            build_http_client(auth_token) if http_client is None else http_client
        )

    _generate_filter_query = staticmethod(AsyncApiBaseClient._generate_filter_query)

    async def call_api(self, endpoint: str, filters: dict[str, Any]) -> Response:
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
        response = await self.session.get(request_url, timeout=self.timeout)
        return response
