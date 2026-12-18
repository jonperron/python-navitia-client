from typing import Optional
from navitia_client.client.apis.api_base_client import ApiBaseClient
from navitia_client.entities.request.line_report import LineReportRequest
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.line_report import LineReport


class LineReportsApiClient(ApiBaseClient):
    """Client class to interact with the Navitia API for fetching line reports.

    See https://doc.navitia.io/#line-reports
    """

    def _get_line_reports(self, url: str, filters: dict) -> NavitiaResponse[LineReport]:
        """Retrieve line reports from the specified URL with the provided filters.

        Args:
            url: The URL to fetch line reports from.
            filters: Filters to apply to the API request.

        Returns:
            A NavitiaResponse of LineReport objects; the disruptions they
            reference are in its disruptions.
        """
        results = self.get_navitia_api(url + self._generate_filter_query(filters))
        payload = results.json()
        line_reports = [
            LineReport.from_payload(data) for data in payload["line_reports"]
        ]
        return self._build_response(payload, line_reports)

    def list_line_reports(
        self,
        request: LineReportRequest,
        region_id: Optional[str] = None,
        resource_path: Optional[str] = None,
    ) -> NavitiaResponse[LineReport]:
        """List line reports based on specified criteria.

        Args:
            request: The request object containing query parameters.
            region_id: The ID of the region for which to fetch line reports, by default None.
            resource_path: The resource path for line reports, by default None.

        Returns:
            A NavitiaResponse of LineReport objects; the disruptions they
            reference are in its disruptions.
        """
        # shortcut: region_id None still sends /coverage/None as before; phase 5.
        if resource_path:
            request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(str(region_id), *self._split_resource_path(resource_path))}/line_reports"
        else:
            request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(str(region_id))}/line_reports"

        return self._get_line_reports(request_url, request.to_filters())
