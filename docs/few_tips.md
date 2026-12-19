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
