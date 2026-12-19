# Raw client

A client to call any Navitia endpoint and get the raw HTTP response, unparsed. Intended for debugging,
or for an endpoint or parameter the typed clients do not cover.

Property: `NavitiaClient.raw`

It shares the token, base URL and `timeout` of the `NavitiaClient` (30 seconds by default, `None` waits forever).

Methods

```python

    call_api(endpoint: str, filters: dict[str, Any]) -> httpx.Response
        Sends a GET to `{base_navitia_url}/{endpoint}/` with `filters` as the query string.
        A leading `/` of `endpoint` is dropped; `endpoint` itself is not percent-encoded.
        Values are URL-encoded with `str()`; a sequence value is sent once per item.
        The response is returned as is: no status check, no `NavitiaResponse`.
```

Example

```python
response = client.raw.call_api("coverage/fr-idf/lines", {"count": 5})
response.raise_for_status()
payload = response.json()
```

Async

`AsyncNavitiaClient.raw` is an `AsyncRawClient`: `call_api` has the same arguments and is a coroutine
returning the `httpx.Response`.

```python
response = await client.raw.call_api("coverage/fr-idf/lines", {"count": 5})
```
