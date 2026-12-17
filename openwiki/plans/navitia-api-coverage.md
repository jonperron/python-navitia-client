---
type: plan
title: Navitia API coverage audit and upgrade plan
description: Per-API comparison of python-navitia-client 3.0.1 against doc.navitia.io (2026-12-17), with an ordered fix plan.
tags: [navitia, api, audit, plan]
sources: [https://doc.navitia.io, navitia_client/]
---

# Navitia API coverage audit and upgrade plan

Audit date: 2026-12-17, library version 3.0.1. One read-only agent per API compared
doc.navitia.io with the code. No live API calls were made: response findings come from
the doc examples and `tests/test_data/` fixtures.

## Summary

| # | API | Status | Paths | Main gaps |
|---|-----|--------|-------|-----------|
| 1 | Coverage | Partial | 3/3 | `Region` parsing: wrong key guard for `start_production_date`, `name`/`shape` required (doc example breaks it) |
| 2 | Datasets | Partial | 2/2 | paging not settable (X1); `description`/`system` required; datasets without contributor silently dropped |
| 3 | Contributors | Up to date | 2/2 | `website`/`license` required; misnamed test |
| 4 | Inverted geocoding | Partial | 6/6 (+`/coords` missing) | `Place` drops `address`/`poi`/`administrative_region` (X6); dead `InvertedGeocodingRequest` |
| 5 | PT referential | Partial | 10 collections x 4 paths | `odt` should be `odt_level`; no `filter`; no nested paths (`lines/{id}/routes`); no `codes` on entities |
| 6 | pt_objects | Partial (**bug**) | 1/2 | default `type` sent as tuple repr; key `type` not `type[]`; no `resource_path` |
| 7 | Places | Partial (**bug**) | 1/2 (`/places` missing) | `from_lon_lat` sent as `filter`, should be `from`; tuple `type`; no `poi_types[]`; `Address` key typo |
| 8 | Places nearby | Partial (**bug**) | 2/4 | 2 URLs wrong (`coords/` missing; `/coord/` path wrong); `admin_uris[]` -> `admin_uri[]`; tuple defaults; `distance` not parsed |
| 9 | Journeys | Partial (**bug**) | 3/4 | `SectionType` values wrong (`on_demand_transport`, `ridesharing`) -> ValueError; defaults differ from doc (`data_freshness`, `language`, `max_nb_journeys=1`); `count` not settable; isochrone journeys crash (`sections` required) |
| 10 | Isochrones | Partial | 2/2 | `from_` required (no "arrival before"); no `forbidden_uris[]`; silently drops `min_duration`; response keys required |
| 11 | Route schedules | Partial (**bug**) | 2/2 | row times always `None` (X4); `from_datetime` format (X3); `items_per_schedule=1` default |
| 12 | Stop schedules | Partial (**bug**) | 2/2 | same as route schedules |
| 13 | Terminus schedules | Partial (**bug**) | 2/2 | same as route schedules |
| 14 | Departures | Partial | 2/2 | `from_datetime` format (X3); `display_informations` not parsed |
| 15 | Arrivals | Partial | 2/2 | same as departures; `StopDateTime` requires `links`/`additional_informations` |
| 16 | Line reports | Partial | 2/2 | doc `count` default 25 vs 10; `pt_objets` typo (public field) |
| 17 | Traffic reports | Partial | 2/2 | `lines`/`stop_areas` not parsed; `vehicle_journeys` required; `start_page` never sent |
| 18 | Equipment reports | Partial | 2/2 | only the shared issues (X1, X2) |
| 19 | Access points | **Missing** | 0/5 | no client; `AccessPoint` stub only; no `Pathway` / `StopPoint.access_points` |
| 20 | Freefloatings nearby | Up to date | 4/4 | `pagination` read with `[]` (KeyError if absent) |
| 21 | Direct stop points | **Missing** | 0/1 | `/coverage/{r}/direct_stop_points?stop_point_id&line_id` |
| 22 | Mobility scenarios | **Missing** | 0/1 | `/coverage/{r}/mobility_scenarios`; journeys `context.mobility_scenarios` not exposed |

Totals: 2 up to date, 17 partial (8 with user-visible bugs), 3 missing. heat_maps is no
longer in the doc and was never in the library, so it needs no work.

## Cross-cutting issues (fix once, many APIs benefit)

- **X1 - request fields not settable.** `BaseEntityRequest` / `BasePTEntityRequest`
  (`entities/request/base_entity_request.py`) are not dataclasses, so `count`,
  `start_page`, `depth`, `odt`, ... are class attributes: `LineRequest(depth=2)`,
  `JourneyRequest(count=3)` raise `TypeError`. Affects every request class.
- **X2 - query building.** `ApiBaseClient._generate_filter_query` expands only `list`
  (tuple defaults are sent as `('a', 'b')`) and does no URL encoding (`q`, `filter`,
  `headsign` with `&`/`#`/spaces break). Root fix: pass `params=` to `session.get`
  (requests handles encoding and sequences), or `urllib.parse.urlencode(..., doseq=True)`.
- **X3 - datetime serialization.** Verified: `from_datetime` is sent as `str(datetime)`,
  e.g. `2026-12-17 21:43:10.738988`, in arrival, departure, stop/route/terminus
  schedules. Send `strftime("%Y%m%dT%H%M%S")`, as journeys/isochrones already do.
- **X4 - `PTDatetime`.** Schedule `date_times` carry `date_time`, `base_date_time` and
  `data_freshness`. The parser reads only `departure_date_time`/`arrival_date_time` with
  format `%Y%m%d`, so every schedule time is `None`.
- **X5 - double slash.** `BASE_NAVITIA_URL` ends with `/` and every client appends
  `/coverage...`, so requests go to `v1//coverage`.
- **X6 - `Place` entity.** It parses only `stop_area`/`stop_point` and drops `address`,
  `poi`, `administrative_region` and `distance`. `quality` (deprecated) is required, and
  `Address.from_payload` has the key typo `"administrative_regions)"`.
- **X7 - fragile parsing.** Many `payload["x"]` reads of optional keys raise KeyError
  (Region, Dataset, Contributor, PtObject, Journey, StopDateTime, TrafficReport,
  freefloatings `pagination`). Use `.get` and `Optional`.
- **X8 - tests never assert the URL/query sent**, which is why X2, X3, wrong paths and
  wrong parameter names went unnoticed. Each fix phase adds URL assertions.

## Plan

One worktree, branch and PR per step. Each step adds its own tests, and each PR also
updates `CHANGELOG.md`.

### Phase 1 - shared fixes (non-breaking)
1. X2: route all query building through `requests` `params=` (or `urlencode(doseq=True)`);
   tuples and encoding fixed. Add a query-string test per client.
2. X3: format `from_datetime` in the five request classes.
3. X5: strip the trailing slash (`base_navitia_url.rstrip("/")`) once in `ApiBaseClient`.
4. X1: make `BaseEntityRequest` and `BasePTEntityRequest` dataclasses (all fields have
   defaults, so subclass field order stays valid); run the full suite.

### Phase 2 - per-API bugs (non-breaking)
5. Places nearby: fix the 2 URLs, `admin_uri[]`.
6. Places: `from` instead of `filter`, `type[]`, `poi_types[]`, global `/places`.
7. pt_objects: `type[]`, `resource_path`.
8. Journeys: `SectionType` values; `sections`/`fare`/`tags` optional; docstring `direct_path`.
9. Schedules (route/stop/terminus): X4 (`date_time` parsing), `items_per_schedule` optional.
10. Coverage: `start_production_date` guard; X7 for Region/Dataset/Contributor.
11. PT ref: `odt` -> `odt_level` (only on `/lines`), add `filter`, `data_freshness` on
    vehicle_journeys.
12. Isochrones: `from_` optional (from or to), `forbidden_uris[]`, keep `min_duration`.

### Phase 3 - response completeness (additive)
13. X6: `Place` gets `address`, `poi`, `administrative_region`, `distance`.
14. Departures/arrivals: `display_informations`; traffic reports: `lines`, `stop_areas`.
15. Journeys: `Section.stop_date_times`, base date times, full `additional_informations`.
16. PT ref: `codes` and `geojson` on Network/Company/Line/Route/StopArea/StopPoint;
    nested paths (`/coverage/{r}/{parent}/{id}/{collection}`).

### Phase 4 - new APIs
17. Access points client (5 paths) + `AccessPoint.from_payload`; then `Pathway` and
    `StopPoint.access_points`.
18. Direct stop points client.
19. Mobility scenarios client.

### Phase 5 - breaking changes (need a decision, next major version)
- Journeys defaults aligned to the doc (`data_freshness=base_schedule`, `language`,
  `min/max_nb_journeys`, `traveler_type` sent only when set).
- `LineReport.pt_objets` -> `pt_objects` (keep a deprecated alias for one release).
- Return `context`/`disruptions`/`links` (journeys paging, mobility scenarios) alongside
  results: changes return types.
- Required `region_id` in line/traffic reports; `count` default per endpoint (25 for
  line reports / access points).

## Open questions / not verified
- No live API call: whether Navitia accepts today's `str(datetime)`, bare `type`, and
  `True`/`False` booleans is unverified. These are fixed anyway because they don't match the doc.
- The doc page is ~240 KB. Several agents read it through summaries, so parameter
  spellings marked uncertain (`admin_uri[]`, `count` defaults) need a check against
  hove-io/navitia `documentation/slate/source/includes/apis.md` when implementing.
