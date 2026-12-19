# navitia-client

[![Pre-release Build Status](https://img.shields.io/github/actions/workflow/status/jonperron/python-navitia-client/pre-release.yaml?branch=main)](https://github.com/jonperron/python-navitia-client/actions)
[![Release Build Status](https://img.shields.io/github/actions/workflow/status/jonperron/python-navitia-client/release.yaml?branch=main)](https://github.com/jonperron/python-navitia-client/actions)
[![Python Version](https://img.shields.io/pypi/pyversions/python-navitia-client.svg)](https://pypi.org/project/python-navitia-client/)

This repository provides a unofficial Python wrapper to use [navitia.io APIs](https://doc.navitia.io).

> **⚠️ Version 2.0.0 Breaking Changes**
>
> Version 2.0.0 introduces breaking changes with the adoption of Request objects for all API methods.
> If you're upgrading from v1.x, please see the [CHANGELOG](CHANGELOG.md) for the migration guide.

##  Pre-requisites

To use this library, you will need an access token from [navitia.io](https://navitia.io/tarifs/).

##  Installation

The package is available on PiPy

```bash
pip install python-navitia-client
```

##  API support

The library supports the following [APIs](https://doc.navitia.io/#api-catalog):

| API                                       | Supported ? | Comment                                      |
| ----------------------------------------- | ----------- | -------------------------------------------- |
| Coverage                                  | ✅           |                                              |
| Datasets                                  | ✅           |                                              |
| Contributors                              | ✅           |                                              |
| Inverted geocoding                        | ✅           |                                              |
| Public transportation Objects exploration | ✅           |                                              |
| Autocomplete on Public Transport objects  | ✅           |                                              |
| Autocomplete on geographical objects      | ✅           |                                              |
| Places nearby                             | ✅           |                                              |
| Journeys                                  | ✅           |                                              |
| Isochrones                                | ✅           |                                              |
| Route Schedules                           | ✅           |                                              |
| Stop Schedules                            | ✅           |                                              |
| Terminus Schedules                        | ✅           |                                              |
| Departures                                | ✅           |                                              |
| Arrivals                                  | ✅           |                                              |
| Line reports                              | ✅           |                                              |
| Traffic reports                           | ✅           |                                              |
| Equipment reports                         | ✅           | Not available to all providers               |
| Freefloating nearby                       | ✅           | Not available to all providers               |
| Access points                             | ✅           |                                              |
| Direct stop points                        | ✅           | Not available on all coverages               |
| Mobility scenarios                        | ✅           | Not available on all coverages               |

## Usage

To use this library, you need an authentication token provided by Navitia.io.

### Create client instance

Create an instance of the NavitiaClient class with your authentication token:

```python
from navitia_client import NavitiaClient

client = NavitiaClient(auth_token="YOUR_TOKEN_HERE")
```

A base URL for Navitia IO is hardcoded and provided to NavitiaClient by default. It can be updated using the `base_navitia_url` parameter.

An optional `timeout` keyword (seconds, `float | None`) sets the HTTP request timeout. It defaults to 30 seconds; pass `timeout=None` to wait forever. A request that times out raises `httpx.TimeoutException`, the exception of the underlying `httpx` library, not a Navitia error.

An optional `limits` keyword (`httpx.Limits | None`) sets the connection pool limits, e.g. `NavitiaClient(auth_token="YOUR_TOKEN_HERE", limits=httpx.Limits(max_connections=5, max_keepalive_connections=2))`. `None` (the default) keeps the httpx defaults: 100 connections, 20 keep-alive.

The client reads the token once and shares one HTTP connection pool across all APIs. Close it when you are done, either with `client.close()` or by using it as a context manager:

```python
with NavitiaClient(auth_token="YOUR_TOKEN_HERE") as client:
    ...  # connections are closed on exit
```

Do not share a client across a fork (multiprocessing, gunicorn `--preload`, Celery prefork): create it in each process after the fork, see [few tips](docs/few_tips.md#how-to-use-the-client-with-several-processes-or-event-loops-).

###  Access APIs data

URLs are mapped as properties in the `NavitiaClient` class. You can find the mapping [here](docs/api_support/).

#### Simple APIs (Coverage, Datasets, Contributors)

Simple APIs like coverage, datasets and contributors take a request object that only carries pagination:

```python
from navitia_client.entities.request.coverage import CoverageRequest
from navitia_client.entities.request.dataset import DatasetRequest

# Get coverage information
response = client.coverage.list_covered_areas(request=CoverageRequest())
regions, pagination = response.results, response.pagination

# Get datasets for a region
datasets = client.datasets.list_datasets(
    region_id="fr-idf", request=DatasetRequest()
).results
```

#### APIs with Request Objects (Journeys, Places, Schedules, etc.)

Most APIs now use Request objects for better type safety and maintainability:

```python
from navitia_client.entities.request.journey import JourneyRequest
from datetime import datetime

# Create a journey request
request = JourneyRequest(
    from_="stop_area:RAT:SA:GDLYO",
    to_="stop_area:RAT:SA:CHDEG",
    datetime_=datetime(2024, 6, 1, 8, 0),
    count=5
)

# Get journeys
journeys = client.journeys.list_journeys(request=request).results
```

Other examples:

```python
from navitia_client.entities.request.places_nearby import PlacesNearbyRequest

# Places nearby with custom parameters
request = PlacesNearbyRequest(
    distance=1000,
    type=["stop_area", "stop_point"],
    count=20
)
places = client.places_nearby.list_objects_by_region_id_and_path(
    region_id="fr-idf",
    resource_path="lines/line:RAT:M1",
    request=request
).results
```

#### Responses

Every list method returns a `NavitiaResponse` (`navitia_client.entities.response.NavitiaResponse`):

- `results`: the objects of the endpoint (journeys, lines, line reports...)
- `pagination`: a `Pagination`, or `None` when the endpoint is not paginated
- `context`: a `Context` (`timezone`, `current_datetime`, `car_direct_path`, and `mobility_scenarios`, which Navitia does not send today, so it is `None`), or `None`
- `disruptions`: the `Disruption` objects the results refer to (line reports, traffic reports, journeys...)
- `links`: the top-level hypermedia links, as returned (`href`, `rel`, `type`, `templated`)

```python
from navitia_client.entities.request.line_report import LineReportRequest

response = client.line_reports.list_line_reports(
    request=LineReportRequest(), region_id="fr-idf"
)
for line_report in response.results:
    ...
disruptions = response.disruptions
```

### Pagination

Several APIs are paginated, particularly the public transportation APIs. You can navigate through results using the `start_page` and `count` parameters in Request objects:

```python
from navitia_client.entities.request.public_transportations import LineRequest

# First page, 10 results per page
response = client.lines.list_entity_collection_from_region(
    region_id="fr-idf", request=LineRequest(start_page=0, count=10)
)
lines, pagination = response.results, response.pagination
```

Paginated methods fill `response.pagination` with a `Pagination` object to help you navigate through results.

### Asynchronous usage

`AsyncNavitiaClient` (`from navitia_client import AsyncNavitiaClient`) takes the same arguments as `NavitiaClient` (`auth_token`, `base_navitia_url`, `timeout`, `limits`) and exposes the same properties. Each property returns the async twin of the sync client (`client.coverage` is an `AsyncCoverageApiClient`, `client.raw` an `AsyncRawClient`, ...): the methods have the same names and arguments, must be awaited, and return the same parsed entities.

```python
import asyncio

from navitia_client import AsyncNavitiaClient
from navitia_client.entities.request.coverage import CoverageRequest


async def main() -> None:
    async with AsyncNavitiaClient(auth_token="YOUR_TOKEN_HERE") as client:
        response = await client.coverage.get_coverage_by_region_id(
            region_id="fr-idf", request=CoverageRequest()
        )
        regions = response.results


asyncio.run(main())
```

All the API clients of one `AsyncNavitiaClient` share one `httpx.AsyncClient` connection pool. Close it with `await client.aclose()`, or let `async with` close it. The `timeout` works as for the sync client: 30 seconds by default, `None` to wait forever, and a request that times out raises `httpx.TimeoutException`. `limits` works the same too, e.g. `AsyncNavitiaClient(auth_token="YOUR_TOKEN_HERE", limits=httpx.Limits(max_connections=5, max_keepalive_connections=2))`. Independent calls can run concurrently with `asyncio.gather`.

### Tips

Few tips on how to use the Navitia APIs are available [here](docs/few_tips.md).

##  Dependencies

* Python >= 3.12
* httpx>=0.28

Additional dependencies are described in the [pyproject.toml file](pyproject.toml).

##  Migrating from 4.x

The library now uses `httpx` instead of `requests`:

* `RawClient.call_api` returns an `httpx.Response` instead of a `requests.Response`. `.json()`, `.status_code`, `.text` and `.headers` work the same; there is no `.ok`: `.is_success` is true for 2xx only, so use `response.status_code < 400` to keep the old `.ok` behaviour.
* Transport errors are httpx exceptions: catch `httpx.TimeoutException` instead of `requests.exceptions.Timeout`, and `httpx.HTTPError` / `httpx.RequestError` instead of `requests.exceptions.RequestException`. Some malformed URLs raise `httpx.InvalidURL`, which is not an `httpx.HTTPError`.
* A custom CA bundle is read from `SSL_CERT_FILE` / `SSL_CERT_DIR`; `REQUESTS_CA_BUNDLE` and `CURL_CA_BUNDLE` are no longer read. Proxy environment variables still apply.
* `RawClient` responses: `.text` on a body without a charset decodes as UTF-8 (requests used ISO-8859-1 for `text/*` bodies and guessed the encoding otherwise); `.json()` parses the same, but a malformed body raises `json.JSONDecodeError` instead of `requests.exceptions.JSONDecodeError`.
* The `session` attribute of the API clients and of `RawClient` (`client.coverage.session`, `client.raw.session`) is an `httpx.Client`, no longer a `requests.Session`.

`NavitiaClient` changes:

* It builds one HTTP connection pool, shared by every API client it returns. Close it with `close()` or a `with` block.
* The token is read once when the client is built: setting `client.auth_token` afterwards no longer changes the header. Build a new client instead.
* `repr()` no longer shows `auth_token`.

##  Contributing

You are free to contribute to the repo. Please read [Contributing.md](docs/CONTRIBUTING.md).

##  Additional questions

* Are you affiliated with Navitia ?
No. This is an unofficial wrapper for the Navitia.io APIs.

* Is this client asynchronous ?
Yes. Use `AsyncNavitiaClient`, see [Asynchronous usage](#asynchronous-usage).

* Is this client production ready ?
Yes and no. For my own purpose, it is, but I cannot guarantee that everything will behave well. If you spot a bug, please open an issue in the repo.
