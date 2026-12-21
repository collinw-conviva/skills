# Metrics V3 API reference

Read this when you need the full metric sets, the dimension list, a ready-made investigation template, or the detail behind a limit. SKILL.md has the rules you need for every query.

## Contents
- Official docs, auth and rate limits
- API structure
- Constraints in detail
- Standard metric sets
- Dimension reference
- Investigation templates

## 📚 Official Reference Documentation

Always consult these when uncertain. When in doubt — read the doc, then answer.

| Document | When to Use | URL |
|---|---|---|
| **Conviva API Overview** | Rate limits, authentication, concurrent request pools, data retention rules | [conviva_api_overview.htm](https://pulse.conviva.com/learning-center/content/api_developer_center/conviva_api_overview.htm) |
| **Metrics V3 API Guide** | All aggregated metrics queries — metric names, dimensions, filtering rules, time ranges, granularity, payload limits, OR logic constraints | [metrics_v3_api_guide.htm](https://pulse.conviva.com/learning-center/content/api_developer_center/apis/conviva_vsi_api/metrics_v3_api_guide.htm) |
| **Sessions V3 API Guide** | All individual session record queries — endpoint types, viewer sessions, content sessions, ad sessions, filter syntax, response structure | [sessions_v3_api.htm](https://pulse.conviva.com/learning-center/content/api_developer_center/apis/conviva_vsi_api/sessions_v3_api.htm) |

> 📖 **Reference — API Overview:** If the user asks about rate limits, auth credentials, or why a request is being rejected, consult the [Conviva API Overview](https://pulse.conviva.com/learning-center/content/api_developer_center/conviva_api_overview.htm) before answering.

---

## Authentication

> 📖 **Reference — API Overview § Authentication:** [conviva_api_overview.htm](https://pulse.conviva.com/learning-center/content/api_developer_center/conviva_api_overview.htm)

**Never include auth headers in generated URLs.** The user handles auth in Postman.

- Auth uses `client-Id` + `client-secret` — these are **API credentials, NOT Pulse UI login credentials**
- Auth is handled via HTTP Basic Auth header or Postman's built-in Authorization tab
- If a user says "I'm using my Pulse username/password and getting auth errors" — tell them they need to use their API `client-Id` and `client-secret` instead (found in the Pulse Developer Center)
- API credentials are account-scoped: each `c3` account has its own `client-Id` / `client-secret`

---

## Rate Limits

> 📖 **Reference — API Overview § Rate Limits:** [conviva_api_overview.htm](https://pulse.conviva.com/learning-center/content/api_developer_center/conviva_api_overview.htm)

| Request Type | Concurrent Limit | Notes |
|---|---|---|
| Historical Metrics V3 + Sessions V3 | **400 shared** | These two pools share the same 400 concurrent request limit |
| Real-Time Metrics V3 | **500** | Separate pool from historical |
| Global rate limit | **3,000 req / 5 min / IP** | Applies across all request types |

**If a user reports 429 Too Many Requests errors:**
- Check if they are running many Historical Metrics or Sessions V3 calls simultaneously — they share the 400-request pool
- Check if they are hitting 3,000/5min from automated tooling or scripts

> ⚠ **Deleted data:** Historical resource data deleted in Pulse is also deleted from the API. If the user is querying a date range and getting unexpectedly empty results, the data may have been deleted from Pulse.

---

## API Structure

> **CRITICAL PATH RULE:** `{{url}}` = `https://api.conviva.com` only. The path `/insights/3.0` is ALWAYS written explicitly. Every request starts with `{{url}}/insights/3.0/metrics/...`. Never collapse `/insights/3.0` into the variable.

```
Base URL: {{url}}   ← Postman environment variable
                       set to https://api.conviva.com
                       (does NOT include /insights/3.0 — that is part of the path)

# Single metric time series
GET /insights/3.0/metrics/{metric_name}?{params}

# Single metric grouped by dimension
GET /insights/3.0/metrics/{metric_name}/group-by/{dimension_name}?{params}

# Multiple metrics grouped by dimension — ALWAYS USE THIS
GET /insights/3.0/metrics/custom-selection/group-by/{dimension_name}
  ?metric={metric1}&metric={metric2}...
  &{filter_params}
  &granularity=ALL
  &start_date=...&end_date=...
```

> 📖 **Reference — Metrics V3 Guide § Endpoint Patterns:** [metrics_v3_api_guide.htm](https://pulse.conviva.com/learning-center/content/api_developer_center/apis/conviva_vsi_api/metrics_v3_api_guide.htm)

---

## ⚠ Critical Metrics API Constraints

> 📖 **Reference — Metrics V3 Guide § Constraints:** [metrics_v3_api_guide.htm](https://pulse.conviva.com/learning-center/content/api_developer_center/apis/conviva_vsi_api/metrics_v3_api_guide.htm)

These are hard API constraints that will cause failures or incorrect results if ignored. Check all of them before finalizing a metrics query.

### 1. Response Payload Size — 5.7 MB Hard Limit
- If the response payload exceeds **5.7 MB**, the API returns **HTTP 413** (payload too large)
- This typically happens with high-cardinality dimensions (`device-os-version`, `app-version`, `error-key`) combined with long time ranges
- **Fix:** Add `&limit=25` (or lower), narrow the time range, or split into multiple scoped queries

### 2. `limit > 50` Restricts Time Range to 24 Hours Maximum
- If you set `&limit` to any value **greater than 50**, the API enforces a **maximum time window of 24 hours**
- If the requested range exceeds 24 hours when `limit > 50`, the API either rejects the request or silently truncates
- **Fix:** For queries spanning more than 24 hours, keep `limit ≤ 50` or split the query into multiple 24-hour windows

### 3. OR Filtering Only Works Within the Same Dimension
- Multiple values for the **same dimension** are treated as OR: `&device_category=Roku&device_category=Android%20Device` ✅
- **Comma-separated values are NOT supported:** `&device_category=Roku,Android%20Device` ❌ — will be treated as a literal string match
- OR across **different dimensions** is **not possible** with inline params
- **Fix for cross-dimension OR:** Create a saved filter in Pulse UI first, then pass `&filter_id={saved_filter_id}` in the query. `filter_id` is mutually exclusive with all other dimension filter params — you cannot combine `filter_id` with inline dimension filters.

### 4. Historical vs Real-Time Endpoints
- **Historical Metrics V3** — max lookback **90 days / 13 months** depending on granularity. Shares the 400-request concurrent pool with Sessions V3.
- **Real-Time Metrics V3** — separate endpoint for near-real-time data. Separate 500-request concurrent pool.
- If the user is building a query for live/current data vs. historical analysis, confirm which endpoint they need.

### 5. `filter_id` is Mutually Exclusive with Dimension Filters
- You **cannot** combine `&filter_id=...` with any `&tag_...` or `&device_category=...` or other dimension filter params in the same request
- If using a saved filter, it must be the **only** filter in the request

---

## Standard Metric Sets

> **Syntax rule:** Metric names and group-by dimension names in the URL PATH use hyphens (`high-rebuffering`, `device-os-version`). Filter params in the QUERY STRING use underscores (`device_category`, `tag_{key}`). These are different namespaces.

### Call 1 — Core QoE (11 metrics — use for every device/OS/CDN breakdown)
```
&metric=streaming-performance-index
&metric=high-rebuffering
&metric=cir-related-exits
&metric=connection-induced-rebuffering-ratio
&metric=video-playback-failures-tech
&metric=video-start-failures-tech
&metric=low-bitrate
&metric=ended-plays
&metric=unique-devices
&metric=minutes-played
&metric=exits-before-video-start
```
11 metrics — 1 slot spare. Add one context metric if needed (e.g. `attempts` or `concurrent-plays`).

### Call 2 — CIIP / Ad Diagnostic (4 metrics — separate call when investigating ad-boundary rebuffering)
```
&metric=non-zero-cirr-ended-plays
&metric=zero-cirr-ended-plays
&metric=high-rebuffering-with-ads
&metric=high-rebuffering-without-ads
```
Use when CIIP/CIR divergence is suspected. Run same filters as Call 1 and cross-reference.

### Call 3 — Engagement & Bitrate (5 metrics — separate call for session quality deep-dive)
```
&metric=good-session-average-life-playing-time-mins
&metric=bad-session-average-life-playing-time-mins
&metric=avg-average-bitrate
&metric=starting-bitrate
&metric=concurrent-plays
```
Only use on clean QoE populations (HiReb% <10%, Impacted% <20%).

---

## Dimension Reference

### Conviva Standard Dimensions (no prefix)
| Use Case | Dimension |
|---|---|
| Device type | `device-category` |
| OS version | `device-os-version` |
| OS family | `device-os-family` |
| Device model | `device-model` |
| Device name | `device-name` |
| Device manufacturer | `device-manufacturer` |
| CDN | `cdn` |
| App version | `app-version` |
| Browser | `browser-name` |
| Browser version | `browser-version` |
| Network type | `network-connection-type` |
| Player framework | `player-framework-version` |
| Geography country | `geo-country-code` |
| Geography DMA | `geo-dma` |
| Stream host URL | `stream-host` |
| ASN | `asn` |
| Content category | `content-category` |
| Content type | `content-meta-content-type` |

### Account Custom Dimensions (`dimension-tag/` prefix)
> **These are account-specific.** Load `API_Documentation_custom-dimensions.json` for this account and extract the tag keys before building any query. Common tag categories to look for:
> - Feed / platform / content source filter (used in most queries)
> - Stream type (live vs vod)
> - Device / app version tags (if separate from Conviva standard)
> - CDN routing tags
> - Content asset / title tags
> - Error classification tags
> - A/B experiment tags

Do not guess tag names. Use only keys confirmed from the account's custom dimensions doc.

---

## Common Investigation Templates

### Device Category Breakdown — Full QoE
```
GET /insights/3.0/metrics/custom-selection/group-by/device-category
  ?metric=streaming-performance-index
  &metric=high-rebuffering
  &metric=cir-related-exits
  &metric=connection-induced-rebuffering-ratio
  &metric=video-playback-failures-tech
  &metric=video-start-failures-tech
  &metric=low-bitrate
  &metric=ended-plays
  &metric=unique-devices
  &metric=minutes-played
  &metric=exits-before-video-start
  &granularity=ALL
  &kpi_id=1
  &[date range]
  &[feed filter — see account notes]
  &sort_by=unique-devices&order=desc
```

### OS Version Drill-Down (scoped to one device)
```
GET /insights/3.0/metrics/custom-selection/group-by/device-os-version
  ?[core QoE metrics]
  &granularity=ALL
  &kpi_id=1
  &[date range]
  &[feed filter]
  &device_category=[Device%20Name]
  &sort_by=unique-devices&order=desc&limit=25
```

### CDN Breakdown
```
GET /insights/3.0/metrics/custom-selection/group-by/cdn
  ?metric=cir-related-exits
  &metric=connection-induced-rebuffering-ratio
  &metric=video-playback-failures-tech
  &metric=ended-plays
  &metric=unique-devices
  &metric=exits-before-video-start
  &granularity=ALL
  &[date range]
  &[feed filter]
  &sort_by=ended-plays&order=desc
```
Note: SPI, High Rebuff%, Low Bitrate% are NOT available at CDN level — suppressed by design (ended-state metrics cannot be attributed to a single CDN in multi-CDN sessions).

### Concurrency / Event Spike
```
GET /insights/3.0/metrics/custom-selection/group-by/device-category
  ?metric=concurrent-plays
  &metric=streaming-performance-index
  &metric=high-rebuffering
  &granularity=PT1H
  &kpi_id=1
  &[date range — narrow to event window]
  &[feed filter]
```

### Error Investigation
```
GET /insights/3.0/metrics/custom-selection/group-by/dimension-tag/{error_tag_key}
  ?metric=video-playback-failures-tech
  &metric=video-start-failures-tech
  &metric=ended-plays
  &metric=unique-devices
  &granularity=ALL
  &[date range]
  &[feed filter]
  &[device filter if scoped]
  &sort_by=video-playback-failures-tech&order=desc&limit=25
```
> Replace `{error_tag_key}` with the account's error classification tag from the custom dimensions doc (e.g. `errorKey`, `error_code`, etc.).

### CIIP vs CIR Diagnostic (ad-boundary detection)
```
GET /insights/3.0/metrics/custom-selection/group-by/device-category
  ?metric=cir-related-exits
  &metric=connection-induced-rebuffering-ratio
  &metric=non-zero-cirr-ended-plays
  &metric=zero-cirr-ended-plays
  &metric=high-rebuffering-with-ads
  &metric=high-rebuffering-without-ads
  &metric=ended-plays
  &metric=unique-devices
  &granularity=ALL
  &[date range]
  &[feed filter]
```

---

