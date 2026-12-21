---
name: conviva-api-query-builder
description: "Builds ready-to-run Conviva Insights API v3 GET requests (Metrics V3 and Sessions V3) for a Conviva c3 account, for Postman or any HTTP client, and checks the response matches the request. Use when someone wants to pull Conviva streaming QoE data through the API: build, fix or explain a /insights/3.0 query, choose metrics, dimensions, tag filters, kpi_id or granularity, look up sessions for a viewer or IP, or debug 413, 429 or empty responses. Don't use for questions about the Pulse UI, dashboards or alerts, for interpreting metrics without an API call, for Conviva DPI or event pattern analysis, or for other vendors' analytics APIs."
metadata:
  version: "1.1.0"
  changelog: "CHANGELOG.md"
---

# Conviva API Query Builder

Turn an investigation question into Conviva Insights API v3 requests the user can paste into Postman, then check the response against what was asked before anyone analyzes it.

## Before the first query

Account tag names, feed filters and KPI IDs differ per account, and a wrong tag name fails silently. If you don't have the account's three API docs or saved account notes yet, read `references/account-setup.md` and get them first. Never invent a tag key.

## Rules for every request

- **Base URL and path.** `{{url}}` is `https://api.conviva.com` only. Write `/insights/3.0` explicitly in every path: `{{url}}/insights/3.0/metrics/...`. Collapsing it into the variable breaks the user's Postman setup.
- **Use `custom-selection`.** Put several metrics in one call: `/metrics/custom-selection/group-by/{dimension}?metric=a&metric=b`. Build a single-metric request only when the user wants one time series. A call takes 12 metrics at most; split larger sets.
- **Hyphens in the path, underscores in the query string.** Metric and group-by names in the path use hyphens (`high-rebuffering`, `device-os-version`). Filters use underscores (`device_category=Roku`), and custom tags take the `tag_` prefix (`tag_{key}={value}`). Responses come back with underscores.
- **No auth in URLs.** The user sets Basic Auth in Postman with their API client ID and secret. Pulse login credentials don't work for the API.
- **Dates with offsets.** ISO 8601 with the timezone offset (`2026-03-01T00:00:00-05:00`). Give each end its own offset if the range crosses a daylight-saving change.
- **Granularity.** `ALL` for breakdowns, `PT1H` for events and concurrency, `P1D` for multi-day trends.
- **kpi_id.** Add `kpi_id` to Live SPI queries; `1` (SPI Good) is the usual default, but confirm it for the account.
- **Sort and limit high-cardinality dimensions** (OS version, app version, asset, error key): `&sort_by=unique-devices&order=desc&limit=25`.

## Limits that break queries

Check these before you hand over any Metrics query:

1. **Response over 5.7 MB returns HTTP 413.** Lower `limit`, narrow the dates or split the query.
2. **`limit` above 50 caps the range at 24 hours.** Keep `limit` at 50 or less, or split into 24-hour windows.
3. **OR works only within one dimension**, by repeating the parameter (`&device_category=Roku&device_category=Web`). Comma-separated values are read as one literal string. For OR across dimensions, the user needs a saved Pulse filter passed as `filter_id`.
4. **`filter_id` can't be combined** with any other dimension or tag filter.
5. **Historical and real-time are separate endpoints** with separate request pools; confirm which one the user needs. Historical Metrics and Sessions share a pool of 400 concurrent requests; a 429 usually means too many parallel calls.

`references/metrics-api.md` has the detail behind each limit, the official doc links, the standard metric sets, the dimension list and ready-made templates.

## Building a Metrics query

1. Name the question the query answers.
2. Pick the group-by dimension that reveals the answer.
3. Pick metrics: start with the core QoE set in `references/metrics-api.md`, then add specialist metrics.
4. Add filters: the account's feed filter when scoping to a content type, a device filter when scoping to one cohort.
5. Set the dates (with offsets) and the granularity.
6. Add `kpi_id` for Live SPI, and sort and limit for high-cardinality dimensions.
7. Check the five limits above.
8. Output the request in the format below.

If the ask is about individual sessions (a viewer ID, an IP address, sample failed sessions), read `references/sessions-api.md` first: the Sessions endpoints can't combine a viewer filter with tag filters, so the user may need two steps.

## Output format

For each request, give:

1. **A filename** for the saved response: `Q{N}_{Subject}_{Feed}_{DateRange}.json`, for example `Q1_Roku_OS_SPI-Good_Live_2026-03.json`.
2. **A readable version**, one parameter per line, for review:

```
GET {{url}}/insights/3.0/metrics/custom-selection/group-by/{dimension}
  ?metric=streaming-performance-index
  &metric=high-rebuffering
  &granularity=ALL
  &start_date={start}
  &end_date={end}
  &tag_{feed_key}={feed_value}
  &kpi_id=1
  &sort_by=unique-devices&order=desc&limit=25
```

3. **A single line** for pasting into Postman:

```
{{url}}/insights/3.0/metrics/custom-selection/group-by/{dimension}?metric=streaming-performance-index&metric=high-rebuffering&granularity=ALL&start_date={start}&end_date={end}&tag_{feed_key}={feed_value}&kpi_id=1&sort_by=unique-devices&order=desc&limit=25
```

URL-encode spaces in values (`Android%20Device`).

## When the user shares a response

Validate it before analyzing anything: the account, path, metrics, filters, dates, kpi_id and granularity in `_meta` must match the request, and any `_meta.annotations` mean the API adjusted the query. Tag filters don't appear in `_meta.queries`; check them in `_meta.request.querystring`. If something doesn't match, say exactly what and stop. `references/response-parsing.md` has the full checklist, the metric sub-keys (SPI uses `value`, CIRR uses `ratio`) and Python parsing code.

## Reference files

| File | Read it when |
|---|---|
| `references/account-setup.md` | Starting on an account, or the account docs or notes are missing |
| `references/metrics-api.md` | You need metric sets, dimensions, templates, doc links or limit details |
| `references/response-parsing.md` | The user shares a response, or results look wrong or empty |
| `references/sessions-api.md` | The ask is about individual sessions, viewers or IP addresses |
