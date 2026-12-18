# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
