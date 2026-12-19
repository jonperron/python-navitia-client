# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [5.0.0](https://github.com/jonperron/python-navitia-client/compare/4.1.0...5.0.0) (2026-12-19)


### ⚠ BREAKING CHANGES

* **client:** read from SSL_CERT_FILE / SSL_CERT_DIR; REQUESTS_CA_BUNDLE is ignored.

### Features

* **client:** add async API clients ([#164](https://github.com/jonperron/python-navitia-client/issues/164)) ([53ab279](https://github.com/jonperron/python-navitia-client/commit/53ab2797fdf9029ecf30cf3339faa02daac5f07f))
* **client:** add async public transport clients ([#163](https://github.com/jonperron/python-navitia-client/issues/163)) ([30397c3](https://github.com/jonperron/python-navitia-client/commit/30397c3030a08bd3b62e35308f3989bc771ef1b5))
* **client:** add AsyncNavitiaClient ([#165](https://github.com/jonperron/python-navitia-client/issues/165)) ([34bd32f](https://github.com/jonperron/python-navitia-client/commit/34bd32f65ad855efd95e0974ed8825ce6b9ba0a7))
* **client:** add unasync generation and AsyncApiBaseClient ([#162](https://github.com/jonperron/python-navitia-client/issues/162)) ([5dbeb32](https://github.com/jonperron/python-navitia-client/commit/5dbeb329297c6086ce70b5c31e74efaeb8da8a2a))
* **client:** configurable connection pool limits ([#168](https://github.com/jonperron/python-navitia-client/issues/168)) ([12ce94c](https://github.com/jonperron/python-navitia-client/commit/12ce94cd404d7538f275b409161d6ed5dd7c52bc))
* **client:** replace requests with httpx ([#159](https://github.com/jonperron/python-navitia-client/issues/159)) ([4bfe90a](https://github.com/jonperron/python-navitia-client/commit/4bfe90a1c46056329281991da2e3d0da033cf1c4))
* **client:** share one HTTP connection per NavitiaClient ([#161](https://github.com/jonperron/python-navitia-client/issues/161)) ([e780101](https://github.com/jonperron/python-navitia-client/commit/e7801013f671e07cb068024259466b89506d7b6e))


### Bug Fixes

* **client:** validate coordinates before building URLs ([#167](https://github.com/jonperron/python-navitia-client/issues/167)) ([14f144c](https://github.com/jonperron/python-navitia-client/commit/14f144caba3d7107b3e3f72f8a5d15cce44bd40a))


### Documentation

* create the client after forking ([#169](https://github.com/jonperron/python-navitia-client/issues/169)) ([45c3da3](https://github.com/jonperron/python-navitia-client/commit/45c3da36e2b1b447758ef61dd60b0d34ed3c9b9f))
* **readme:** document async usage and httpx ([#166](https://github.com/jonperron/python-navitia-client/issues/166)) ([609cddc](https://github.com/jonperron/python-navitia-client/commit/609cddc3819588bed908056af3dfc14e4f94e87e))

## [4.1.0](https://github.com/jonperron/python-navitia-client/compare/4.0.0...4.1.0) (2026-12-18)


### Features

* **journeys:** leave coverage-defaulted parameters unset by default ([#158](https://github.com/jonperron/python-navitia-client/issues/158)) ([1e25d8e](https://github.com/jonperron/python-navitia-client/commit/1e25d8e5e3ae241134da0bf75882f81a8d8c31cb))


### Documentation

* **journeys:** note that Navitia does not send context.mobility_scenarios ([#157](https://github.com/jonperron/python-navitia-client/issues/157)) ([d6553f8](https://github.com/jonperron/python-navitia-client/commit/d6553f8d44801688b2425bf8a5f948c2efac5721))
* **readme:** say that a timed-out request raises requests.exceptions.Timeout ([#155](https://github.com/jonperron/python-navitia-client/issues/155)) ([e5758b4](https://github.com/jonperron/python-navitia-client/commit/e5758b4a3e78fd21946277689f0fb05acb4c86d4))

## [4.0.0](https://github.com/jonperron/python-navitia-client/compare/3.1.0...4.0.0) (2026-12-18)


### ⚠ BREAKING CHANGES

* **journeys:** Section.additional_informations is now a list. Replace `section.additional_informations_list` with `section.additional_informations`, and replace uses of the former single value with `section.additional_informations[0]` (guarding for None/empty).
* **reports:** pass region_id to LineReportsApiClient.list_line_reports and TrafficReportsApiClient.list_traffic_reports (a call without it now raises TypeError). LineReportRequest() and AccessPointRequest() now send count=25; pass count=10 to keep the old page size.
* **client:** a resource_path such as "/lines/l1/" no longer raises ValueError; it is sent as "lines/l1". Code that relied on the ValueError to reject such paths must check them itself.
* **isochrones:** IsochroneRequest(from_=..., to=...) now raises ValueError. Pass only `from_` for a "departure after" isochrone or only `to` for an "arrival before" one.
* **client:** these list methods no longer return a bare sequence or a tuple. Replace `journeys = client.journeys.list_journeys(...)` with `client.journeys.list_journeys(...).results`; line/traffic reports: read `response.results` and `response.disruptions` instead of the tuple items.
* **client:** these list methods no longer return a bare sequence or a (results, pagination) tuple. Replace `items, pagination = client.coverage.list_covered_areas(...)` with `response = ...` and read `response.results` and `response.pagination`.
* **client:** the PT referential list methods no longer return a (results, pagination) tuple. Replace `items, pagination = client.lines.list_entity_collection_from_region(...)` with `response = ...` and read `response.results` and `response.pagination`.
* **client:** Context fields are now Optional and default to None, since Navitia omits the keys it has no value for. Code that relied on them always being set must handle None.
* **inverted-geocoding:** navitia_client.entities.request.InvertedGeocodingRequest no longer exists. Pass the parameters to InvertedGeocodingApiClient methods directly.
* **direct-stop-points:** DirectStopPointRequest no longer accepts count or start_page, and is no longer a BaseEntityRequest subclass. Drop those arguments from calls; they had no effect.
* **journeys:** a default JourneyRequest no longer sends traveler_type, data_freshness=realtime, language=en-GB, min_nb_journeys=1, max_nb_journeys=1 or count=10. Navitia now applies its own defaults (base_schedule data, fr-FR guidance, its own journey count). Pass data_freshness="realtime", language="en-GB", traveler_type="standard", min/max_nb_journeys or count explicitly to keep the previous behaviour. JourneyRequest.count is now Optional[int].
* **schedules:** schedule requests no longer send items_per_schedule=1 by default. Pass items_per_schedule=1 explicitly to keep the previous behaviour.
* **client:** requests now time out after 30 seconds by default and raise requests.exceptions.Timeout. Pass timeout=None to NavitiaClient (or ApiBaseClient/RawClient) to restore the previous wait-forever behaviour, or pass a larger value for slow endpoints.
* **line-reports:** LineReport.pt_objets is renamed to LineReport.pt_objects, with no alias. Replace every access to .pt_objets with .pt_objects.
* **coverage:** Region.name is None, not "", when Navitia sends no name. Callers that test `region.name == ""` must test `region.name is None`.

### Features

* **client:** add the NavitiaResponse envelope for list endpoints ([#144](https://github.com/jonperron/python-navitia-client/issues/144)) ([18f9e81](https://github.com/jonperron/python-navitia-client/commit/18f9e81fbd4b1b80f3f4277a4e65c2e47dc9d48d))
* **client:** default the HTTP timeout to 30 seconds ([#143](https://github.com/jonperron/python-navitia-client/issues/143)) ([ecff292](https://github.com/jonperron/python-navitia-client/commit/ecff292a440bc8ade89cab4931084235de5c21b1))
* **client:** return a NavitiaResponse from journeys and schedules ([#148](https://github.com/jonperron/python-navitia-client/issues/148)) ([718dd31](https://github.com/jonperron/python-navitia-client/commit/718dd31032cb5c89600a82added4dfad89ba788c))
* **client:** return a NavitiaResponse from places and coverage clients ([#147](https://github.com/jonperron/python-navitia-client/issues/147)) ([48d5cec](https://github.com/jonperron/python-navitia-client/commit/48d5cec8237b0372c08ccf6feaced4ac495369e7))
* **client:** return a NavitiaResponse from PT referential clients ([#146](https://github.com/jonperron/python-navitia-client/issues/146)) ([404bd34](https://github.com/jonperron/python-navitia-client/commit/404bd3439d176fa59003c41869ad450fcf583b2f))
* **client:** strip leading and trailing slashes from resource_path ([#150](https://github.com/jonperron/python-navitia-client/issues/150)) ([3039df2](https://github.com/jonperron/python-navitia-client/commit/3039df25dc1f349fcc6d2650d899eced6f217fa5))
* **direct-stop-points:** drop the ignored count and start_page parameters ([#140](https://github.com/jonperron/python-navitia-client/issues/140)) ([63d3a54](https://github.com/jonperron/python-navitia-client/commit/63d3a5451aa1eafc71353f7ad98eeaf755c60505))
* **isochrones:** reject a request with both from_ and to ([#137](https://github.com/jonperron/python-navitia-client/issues/137)) ([80f6ed7](https://github.com/jonperron/python-navitia-client/commit/80f6ed782c9c8e1d1c76dbab2baeed0a98c14b9a))
* **journeys:** align journey request defaults with the Navitia doc ([#142](https://github.com/jonperron/python-navitia-client/issues/142)) ([efd6697](https://github.com/jonperron/python-navitia-client/commit/efd66976a2813f8dcadbe052f4610ba345230047))
* **journeys:** make Section.additional_informations the full list ([#139](https://github.com/jonperron/python-navitia-client/issues/139)) ([8206db4](https://github.com/jonperron/python-navitia-client/commit/8206db4e986fa20b074abfc213237219a2ddff04))
* **reports:** require region_id and use per-endpoint count defaults ([#151](https://github.com/jonperron/python-navitia-client/issues/151)) ([a661f75](https://github.com/jonperron/python-navitia-client/commit/a661f753a560abef7e6ccc3301848260a4e6c0ef))
* **schedules:** stop sending items_per_schedule by default ([#141](https://github.com/jonperron/python-navitia-client/issues/141)) ([e0085f1](https://github.com/jonperron/python-navitia-client/commit/e0085f1708ca78ace1eab9fa609db06a43ebe8c0))


### Bug Fixes

* **coverage:** use None for a region without a name ([#138](https://github.com/jonperron/python-navitia-client/issues/138)) ([25fad44](https://github.com/jonperron/python-navitia-client/commit/25fad441d33aa25f58361895d79de4e1a0e14824))
* **line-reports:** rename LineReport.pt_objets to pt_objects ([#135](https://github.com/jonperron/python-navitia-client/issues/135)) ([6dc79d3](https://github.com/jonperron/python-navitia-client/commit/6dc79d361e1aa1878afc95c1c6ae62a8dbaa1e4e))
* **poi:** treat an empty coord as missing ([#152](https://github.com/jonperron/python-navitia-client/issues/152)) ([eff8c1d](https://github.com/jonperron/python-navitia-client/commit/eff8c1db8d6f6b0fc9c803221a0bd48382c844d8))


### Documentation

* add equipment reports, free-floatings nearby and raw client pages ([#149](https://github.com/jonperron/python-navitia-client/issues/149)) ([331053c](https://github.com/jonperron/python-navitia-client/commit/331053c653b7601208ecc762a023388fa3bf9b4f))


### Code Refactoring

* **inverted-geocoding:** remove the unused InvertedGeocodingRequest ([#136](https://github.com/jonperron/python-navitia-client/issues/136)) ([85a3e2a](https://github.com/jonperron/python-navitia-client/commit/85a3e2a77d9c6cd14ed9caf892cedee8f1aa174c))

## [3.1.0](https://github.com/jonperron/python-navitia-client/compare/3.0.1...3.1.0) (2026-12-18)


### Features

* **access-points:** add access points api client ([#125](https://github.com/jonperron/python-navitia-client/issues/125)) ([45fc7fe](https://github.com/jonperron/python-navitia-client/commit/45fc7fe60962a486e087bdc8a8bd5399229800f2))
* **access-points:** parse pathways on stop points and journey vias ([#126](https://github.com/jonperron/python-navitia-client/issues/126)) ([6570164](https://github.com/jonperron/python-navitia-client/commit/6570164b228a2a1f75eef93e4daf1118fa8db2ef))
* **departures:** parse display_informations and traffic report lines ([#117](https://github.com/jonperron/python-navitia-client/issues/117)) ([875a3b8](https://github.com/jonperron/python-navitia-client/commit/875a3b8b7f11293f1b3dbc92afd782aca2faad53))
* **direct-stop-points:** add direct stop points api client ([#127](https://github.com/jonperron/python-navitia-client/issues/127)) ([efcd84d](https://github.com/jonperron/python-navitia-client/commit/efcd84de581ff3716519410fa7a08b128d7c792a))
* **journeys:** parse section stop date times and base date times ([#120](https://github.com/jonperron/python-navitia-client/issues/120)) ([4eb9381](https://github.com/jonperron/python-navitia-client/commit/4eb93812b4f684dd4e0d3930361e1565a004b2d9))
* **mobility-scenarios:** add mobility scenarios api client ([#128](https://github.com/jonperron/python-navitia-client/issues/128)) ([6f0e6ed](https://github.com/jonperron/python-navitia-client/commit/6f0e6edd852c7eb6c2e1a61e2f13fffa87d80a56))
* **place:** parse address, poi, administrative region and distance ([#118](https://github.com/jonperron/python-navitia-client/issues/118)) ([572fbde](https://github.com/jonperron/python-navitia-client/commit/572fbdedb38d9e722792e5f1dbb6bb5f629700e3))
* **pt-ref:** add nested access from a parent object ([#124](https://github.com/jonperron/python-navitia-client/issues/124)) ([75e889b](https://github.com/jonperron/python-navitia-client/commit/75e889b0ef89a6f4c6c5ecdf3d073f3d8a0e0916))
* **pt-ref:** parse codes and geojson on pt referential entities ([#122](https://github.com/jonperron/python-navitia-client/issues/122)) ([990029f](https://github.com/jonperron/python-navitia-client/commit/990029fd812fe662146c39112e5d70993897043a))


### Bug Fixes

* address outstanding review findings ([#133](https://github.com/jonperron/python-navitia-client/issues/133)) ([e3c6cb3](https://github.com/jonperron/python-navitia-client/commit/e3c6cb387b8d7750c4bc8e7cbca34faa55bdb125))
* **client:** add request timeout, encode path segments, handle unknown error ids ([#131](https://github.com/jonperron/python-navitia-client/issues/131)) ([28c3622](https://github.com/jonperron/python-navitia-client/commit/28c36220c3809387c529fa8356a3dafc353e6259))
* **coverage:** parse optional region, dataset and contributor keys ([#114](https://github.com/jonperron/python-navitia-client/issues/114)) ([e338418](https://github.com/jonperron/python-navitia-client/commit/e3384187b2d347d9c687cb26bda2dc3f133161ab))
* **datetime:** send from_datetime in navitia yyyymmddThhmmss format ([#110](https://github.com/jonperron/python-navitia-client/issues/110)) ([87d2365](https://github.com/jonperron/python-navitia-client/commit/87d23655dcf23556434e1e96f6935b71b0bcb178))
* **entities:** tolerate null coords and missing realtime fields ([#130](https://github.com/jonperron/python-navitia-client/issues/130)) ([a801d5c](https://github.com/jonperron/python-navitia-client/commit/a801d5caef34913d0e03054fcc4724f278f4aa7a))
* **isochrones:** allow arrival-before requests, send min_duration ([#123](https://github.com/jonperron/python-navitia-client/issues/123)) ([dcba94f](https://github.com/jonperron/python-navitia-client/commit/dcba94f931147123c33ad9c4c2fb1b8edca6ccc4))
* **journeys:** parse doc section types and isochrone journeys ([#113](https://github.com/jonperron/python-navitia-client/issues/113)) ([cbd87eb](https://github.com/jonperron/python-navitia-client/commit/cbd87eb6ec117694746725ea7da4b518b7aea36e))
* **places-nearby:** send the documented urls and admin_uri[] key ([#112](https://github.com/jonperron/python-navitia-client/issues/112)) ([81c6a91](https://github.com/jonperron/python-navitia-client/commit/81c6a91e0139659e7a2aaae5ab686d2878521abd))
* **places:** send the documented autocomplete parameters ([#116](https://github.com/jonperron/python-navitia-client/issues/116)) ([70f0518](https://github.com/jonperron/python-navitia-client/commit/70f0518beffe8f06b0f6e72975f68b5ea353327f))
* **pt-objects:** send type[] and add the resource_path route ([#119](https://github.com/jonperron/python-navitia-client/issues/119)) ([fc44304](https://github.com/jonperron/python-navitia-client/commit/fc44304392da2e945a9063d217dd61d368f9c6bf))
* **pt-ref:** send odt as odt_level on lines only, add filter ([#121](https://github.com/jonperron/python-navitia-client/issues/121)) ([965bd45](https://github.com/jonperron/python-navitia-client/commit/965bd4569f66669de0b8a84d98f7d7f424dce936))
* **query:** url-encode query strings and expand tuple values ([#107](https://github.com/jonperron/python-navitia-client/issues/107)) ([0731947](https://github.com/jonperron/python-navitia-client/commit/07319472b3e675008de31b7bfeee1f42639c7c80))
* **request:** make base request classes dataclasses ([#111](https://github.com/jonperron/python-navitia-client/issues/111)) ([68c1cd5](https://github.com/jonperron/python-navitia-client/commit/68c1cd5dca7251d3368d0f62eeba6b2d9cd56ac8))
* **schedules:** parse date_time and make items_per_schedule optional ([#115](https://github.com/jonperron/python-navitia-client/issues/115)) ([c26de99](https://github.com/jonperron/python-navitia-client/commit/c26de99bb2aff1465fcd3579762c17a7906cb215))
* **url:** drop the double slash after the base url ([#108](https://github.com/jonperron/python-navitia-client/issues/108)) ([7ee9c45](https://github.com/jonperron/python-navitia-client/commit/7ee9c451041b15a46f8fdba857a01c4f1db0910c))


### Documentation

* fix outdated api_support signatures and README examples ([#129](https://github.com/jonperron/python-navitia-client/issues/129)) ([650ab1c](https://github.com/jonperron/python-navitia-client/commit/650ab1cc91ab1976fc0efda830162a5ad851ec2f))

## [3.0.0] - 2026-02-22

### ⚠️ BREAKING CHANGES

This release drops support for Python 3.10 and 3.11. The minimum supported Python version is now 3.12.

**Migration Guide:**

To upgrade to v3.0:

1. Ensure you are using Python 3.12 or higher:
   ```bash
   python --version  # Should be 3.12 or higher
   ```

2. Update your project's Python version requirements if needed

3. Test your application with Python 3.12+ to ensure compatibility

### Changed

- **Python Version Support**: Dropped support for Python 3.10 and 3.11
  - Minimum supported version is now Python 3.12
  - This allows the project to leverage newer Python features and improvements

---

## [2.0.0] - 2025-11-11

### ⚠️ BREAKING CHANGES

This is a major version release with significant API changes. All API client methods now require Request objects instead of individual parameters, which provides better type safety and more maintainable code.

**Migration Guide:**

Before (v1.x):
```python
# Old way with individual parameters
journeys = client.journeys.list_journeys(
    from_="stop_area:RAT:SA:GDLYO",
    to_="stop_area:RAT:SA:CHDEG",
    datetime_=datetime(2024, 6, 1, 8, 0),
    count=5
)
```

After (v2.0):
```python
from navitia_client.entities.request.journey import JourneyRequest

# New way with Request objects
request = JourneyRequest(
    from_="stop_area:RAT:SA:GDLYO",
    to_="stop_area:RAT:SA:CHDEG",
    datetime_=datetime(2024, 6, 1, 8, 0),
    count=5
)
journeys = client.journeys.list_journeys(request=request)
```

### Added

- **Request Objects for All APIs**: Introduced dedicated request classes for all API endpoints:
  - `JourneyRequest` for journey queries
  - `PlacesNearbyRequest` for places nearby queries
  - `ArrivalRequest` for arrival queries
  - `DepartureRequest` for departure queries
  - `EquipmentReportRequest` for equipment report queries
  - `FreefloatingsNearbyRequest` for freefloatings nearby queries
  - `IsochoneRequest` for isochrone queries
  - `LineReportRequest` for line report queries
  - `TrafficReportRequest` for traffic report queries
  - `RouteScheduleRequest` for route schedule queries
  - `StopScheduleRequest` for stop schedule queries
  - `TerminusScheduleRequest` for terminus schedule queries
  - Request classes for all PT (Public Transportation) APIs

### Changed

- **API Method Signatures**: All API client methods now accept Request objects instead of multiple individual parameters
  - Public Transportation APIs (lines, routes, stops, networks, etc.)
  - Journey APIs
  - Places and geocoding APIs
  - Schedule APIs (route schedules, stop schedules, terminus schedules)
  - Report APIs (line reports, traffic reports, equipment reports)
  - Arrival and departure APIs
  - Isochrone APIs
  - Freefloatings nearby APIs

- **Entity Organization**: Moved all entity classes to `response` namespace for better organization
  - Entities are now under `navitia_client.entities.response.*`
  - Request entities are under `navitia_client.entities.request.*`
  - This provides clearer separation between request and response models

- **Documentation**: Updated documentation for all PT API clients to reflect the new Request object pattern

### Fixed

- Fixed workflow configuration for automatic releases ([#91](https://github.com/jonperron/python-navitia-client/pull/91))
- Ensured consistent use of request objects across all API clients ([#97](https://github.com/jonperron/python-navitia-client/pull/97))

### Pull Requests

- fix(workflow): fix workflow to autorelease by @jonperron in [#91](https://github.com/jonperron/python-navitia-client/pull/91)
- chore(refacto): move all entities to response entities by @jonperron in [#93](https://github.com/jonperron/python-navitia-client/pull/93)
- feat(api): replace dict by request objects for non-pt APIs by @jonperron in [#94](https://github.com/jonperron/python-navitia-client/pull/94)
- feat(api): replace dict by request objects for pt APIs by @jonperron in [#95](https://github.com/jonperron/python-navitia-client/pull/95)
- chore(doc): update doc for all pt api clients by @jonperron in [#96](https://github.com/jonperron/python-navitia-client/pull/96)
- fix(api): use request objects in all api clients by @jonperron in [#97](https://github.com/jonperron/python-navitia-client/pull/97)

### Benefits of This Release

1. **Type Safety**: Request objects provide better IDE autocomplete and type checking
2. **Maintainability**: Easier to add new parameters without changing method signatures
3. **Documentation**: Request objects are self-documenting with clear parameter descriptions
4. **Validation**: Centralized parameter validation in request classes
5. **Testing**: Simplified testing with reusable request objects

### Upgrading

To upgrade from v1.x to v2.0:

1. Update your imports to include the required Request classes:
   ```python
   from navitia_client.entities.request.journey import JourneyRequest
   from navitia_client.entities.request.places_nearby import PlacesNearbyRequest
   # etc.
   ```

2. Replace method calls with individual parameters with Request objects:
   ```python
   # Create a request object
   request = JourneyRequest(from_="...", to_="...", count=5)

   # Pass it to the API method
   result = client.journeys.list_journeys(request=request)
   ```

3. Update imports for response entities if you were importing them directly:
   ```python
   # Old
   from navitia_client.entities.journey import Journey

   # New
   from navitia_client.entities.response.journey import Journey
   # Or simply
   from navitia_client.entities.response import Journey
   ```

For detailed API documentation, see the [docs/api_support](docs/api_support/) directory.

---

## [1.3.0] and earlier

See [GitHub Releases](https://github.com/jonperron/python-navitia-client/releases) for previous versions.
