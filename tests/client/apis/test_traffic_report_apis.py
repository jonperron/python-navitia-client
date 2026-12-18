import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.traffic_report_apis import TrafficReportsApiClient
from navitia_client.entities.request.traffic_report import TrafficReportRequest
from navitia_client.entities.response.disruption import Disruption
from navitia_client.entities.response.line_and_route import Line
from navitia_client.entities.response.stop_area import StopArea
from navitia_client.entities.response.traffic_report import TrafficReport


@pytest.fixture
def traffic_reports_apis():
    return TrafficReportsApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(TrafficReportsApiClient, "get_navitia_api")
def test_list_covered_areas(
    mock_get_navitia_api: MagicMock, traffic_reports_apis: TrafficReportsApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/traffic_reports.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    response = traffic_reports_apis.list_traffic_reports(
        request=TrafficReportRequest(), region_id="bar", resource_path="foo"
    )
    disruptions = response.disruptions
    traffic_report = response.results

    # Then
    assert len(disruptions) == 1
    assert isinstance(disruptions[0], Disruption)
    assert len(traffic_report) == 1
    assert isinstance(traffic_report[0], TrafficReport)


def test_traffic_report_parses_lines_and_stop_areas() -> None:
    with open("tests/test_data/traffic_reports.json", encoding="utf-8") as file:
        report = json.load(file)["traffic_reports"][0]
    with open("tests/test_data/line_report.json", encoding="utf-8") as file:
        line = json.load(file)["line_reports"][0]["line"]
    with open("tests/test_data/stop_areas.json", encoding="utf-8") as file:
        stop_area = json.load(file)["stop_areas"][0]

    parsed = TrafficReport.from_payload(report)
    assert parsed.lines is None
    assert parsed.stop_areas is None
    assert parsed.vehicle_journeys is not None
    assert [vj.id for vj in parsed.vehicle_journeys] == [
        vj["id"] for vj in report["vehicle_journeys"]
    ]

    del report["vehicle_journeys"]
    report["lines"] = [line]
    report["stop_areas"] = [stop_area]
    parsed = TrafficReport.from_payload(report)

    assert parsed.vehicle_journeys is None
    assert parsed.lines is not None and parsed.lines[0].id == line["id"]
    assert isinstance(parsed.lines[0], Line)
    assert parsed.stop_areas is not None
    assert parsed.stop_areas[0].id == stop_area["id"]
    assert isinstance(parsed.stop_areas[0], StopArea)


@patch.object(TrafficReportsApiClient, "get_navitia_api")
def test_list_traffic_reports_sends_start_page(
    mock_get_navitia_api: MagicMock, traffic_reports_apis: TrafficReportsApiClient
) -> None:
    with open("tests/test_data/traffic_reports.json", encoding="utf-8") as file:
        mock_get_navitia_api.return_value.json.return_value = json.load(file)

    traffic_reports_apis.list_traffic_reports(
        request=TrafficReportRequest(), region_id="bar"
    )
    assert "start_page" not in mock_get_navitia_api.call_args.args[0]

    traffic_reports_apis.list_traffic_reports(
        request=TrafficReportRequest(start_page=2), region_id="bar"
    )
    assert "start_page=2" in mock_get_navitia_api.call_args.args[0]
