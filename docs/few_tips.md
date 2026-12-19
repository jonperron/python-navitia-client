# Few tips on API usage

## How to write a resource path ?

A `resource_path` is the combination of a kind of resource and its id.

For example, the `resource_path` of a line will be `line/line:foo`.

A leading or trailing `/` is ignored (`/lines/line:foo/` is read as `lines/line:foo`),
but an empty, `.` or `..` segment inside the path raises a `ValueError`.

## Which coordinates are accepted ?

Methods that put `lon`/`lat` (or `region_lon`/`region_lat`) in the URL raise a `ValueError`,
before any request is sent, unless its text (`f"{value}"`) is a plain ASCII decimal number
(`2`, `2.37`, `"48.84"`, `1e-05`) within range (longitude -180..180, latitude -90..90, checked exactly).
Valid values are sent as written, except by the access-point methods, which send
`float(value)` as before (`2` -> `2.0`, `"2.370"` -> `2.37`).

## How to use the client with asyncio ?

`AsyncNavitiaClient` takes the same arguments as `NavitiaClient` (`auth_token`, `base_navitia_url`, `timeout`, `limits`)
and exposes the same properties. Each property returns the async twin of the sync client
(`client.coverage` is an `AsyncCoverageApiClient`, `client.raw` an `AsyncRawClient`, ...),
whose methods have the same names and arguments, but must be awaited. They return the same parsed entities.

All the clients share one `httpx.AsyncClient`: close it with `await client.aclose()`, or use `async with`.

```python
import asyncio

from navitia_client import AsyncNavitiaClient
from navitia_client.entities.request.coverage import CoverageRequest


async def main() -> None:
    async with AsyncNavitiaClient(auth_token="YOUR-TOKEN") as client:
        response = await client.coverage.get_coverage_by_region_id("sandbox", CoverageRequest())


asyncio.run(main())
```

Independent calls can run concurrently with `asyncio.gather`.

## How to use the client with several processes or event loops ?

`NavitiaClient` and `AsyncNavitiaClient` each hold one HTTP connection pool, whose connections stay open between requests.
A process started with `fork` (`multiprocessing` with the `fork` start method, gunicorn with `--preload`,
Celery prefork workers) inherits these sockets, so parent and child would read and write the same connections.
Do not share a client across a fork: create the client in each process after the fork, and close it there.

```python
from multiprocessing import Pool

from navitia_client import NavitiaClient
from navitia_client.entities.request.coverage import CoverageRequest


def fetch(region_id: str):
    with NavitiaClient(auth_token="YOUR-TOKEN") as client:  # built in the child process
        return client.coverage.get_coverage_by_region_id(region_id, CoverageRequest())


if __name__ == "__main__":
    with Pool(2) as pool:
        print(pool.map(fetch, ["sandbox"]))
```

For a long-lived worker, build one client per process in its start hook (`Pool(initializer=...)`,
gunicorn `post_fork`, Celery `worker_process_init`) rather than one per task;
its sockets are released when the worker process exits.

An `AsyncNavitiaClient` also keeps its connections bound to the event loop that opened them:
use one client per event loop, created inside it (for example in the coroutine passed to `asyncio.run`).
Reusing it from another loop is not supported (`RuntimeError: Event loop is closed` once the first loop has ended).
