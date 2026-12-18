from typing import Optional
from navitia_client.client.apis.api_base_client import ApiBaseClient
from navitia_client.entities.request.traffic_report import TrafficReportRequest
from navitia_client.entities.response import NavitiaResponse
from navitia_client.entities.response.traffic_report import TrafficReport


class TrafficReportsApiClient(ApiBaseClient):
    """Client class to interact with the Navitia API for fetching traffic reports.

    See https://doc.navitia.io/#traffic-reports
    """

    def _get_traffic_reports(
        self, url: str, filters: dict
    ) -> NavitiaResponse[TrafficReport]:
        """Retrieve traffic reports from the Navitia API based on provided URL and filters.

        Args:
            url: The URL for the API request.
            filters: Filters to apply to the API request.

        Returns:
            A NavitiaResponse of TrafficReport objects; the disruptions they
            reference are in its disruptions.
        """
        results = self.get_navitia_api(url + self._generate_filter_query(filters))
        payload = results.json()
        traffic_reports = [
            TrafficReport.from_payload(data) for data in payload["traffic_reports"]
        ]
        return self._build_response(payload, traffic_reports)

    def list_traffic_reports(
        self,
        request: TrafficReportRequest,
        region_id: Optional[str] = None,
        resource_path: Optional[str] = None,
    ) -> NavitiaResponse[TrafficReport]:
        """Retrieve traffic reports for a specified region and resource path.

        Args:
            request: The request object containing query parameters.
            region_id: The region ID.
            resource_path: The resource path.

        Returns:
            A NavitiaResponse of TrafficReport objects; the disruptions they
            reference are in its disruptions.
        """
        # shortcut: region_id None still sends /coverage/None as before; phase 5.
        if resource_path:
            request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(str(region_id), *self._split_resource_path(resource_path))}/traffic_reports"
        else:
            request_url = f"{self.base_navitia_url}/coverage/{self._encode_path(str(region_id))}/traffic_reports"

        return self._get_traffic_reports(request_url, request.to_filters())
