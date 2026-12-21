# Sessions V3 API reference

Read this when the user wants individual session records (a viewer, an IP, sample failed sessions) rather than aggregated metrics.

## Overview

> 📖 **Reference — Sessions V3 Guide:** [sessions_v3_api.htm](https://pulse.conviva.com/learning-center/content/api_developer_center/apis/conviva_vsi_api/sessions_v3_api.htm)

Sessions V3 is a completely separate API from the Metrics API. It returns individual session records, not aggregated metrics. Use it for viewer-level investigation, error diagnosis on specific sessions, or customer care lookups.

Base path: `{{url}}/insights/3.0/sessions/...`

> ⚠ **Rate limit note:** Sessions V3 shares the **400-request concurrent pool** with Historical Metrics V3.

---

### ⚠ Expert Guidance — Ask Before You Build

Users frequently ask for sessions queries that combine filters that **cannot co-exist in a single API call**. Always clarify intent before building a sessions URL. The two most common mistakes:

1. **Asking for viewer sessions filtered by a tag** — impossible in one call (Viewer Sessions does not support tag/dimension filtering server-side)
2. **Assuming `viewer_id` works on the Content Sessions endpoint** — it does not

**Before building any sessions query, confirm these four things:**

1. **"Are you looking for sessions for a specific viewer (by viewer ID or IP address)?"**
   → If yes → Viewer Sessions endpoint. If no → Content or Ad Sessions endpoint.

2. **"Do you also need to filter by a tag or custom dimension?"**
   → If yes AND they also want `viewer_id` → the API cannot do both in one call. Use the two-step workflow (see below).

3. **"What time range?"** — confirm format (ISO, epoch_ms, epoch seconds, or days rolling)

4. **"How many sessions?" (max 500 per call)**

**If the user mentions a dimension filter name you don't recognize**, ask: "Is that a Conviva standard dimension or a custom tag on this account?" Standard dimensions use the name directly. Custom tags require the `tag_` prefix. Do not guess — ask if uncertain.

---

### Three Endpoint Types — Constraints

| | Content Sessions | Ad Sessions | Viewer Sessions |
|---|---|---|---|
| **Endpoint** | `/sessions/content` | `/sessions/ad` | `/sessions/content/viewer` |
| **What it returns** | Sample of ended sessions | Sample of ended ad sessions | All sessions for one viewer (ended + on-going) |
| **Filter by `viewer_id`** | ❌ No | ❌ No | ✅ Yes (`viewer_id` or `viewer_ip`, not both) |
| **Filter by tags/dimensions server-side** | ✅ Yes | ✅ Yes | ❌ No — must filter client-side after retrieval |
| **Filter by session status** | ✅ Yes | ✅ Yes | ❌ No |
| **Max sessions returned** | 500 | 500 | 500 |
| **Default time window if omitted** | Last 3 hours | Last 3 hours | Last 1 day |
| **Default limit if omitted** | 50 | 50 | 50 |
| **Account requirement** | Standard | Ad Insights must be enabled | Viewer-Module API must be enabled |

**Viewer Sessions summary endpoint** (aggregate metrics only, no session list):
```
GET /insights/3.0/sessions/content/viewer/summary?viewer_id={value}&days=1
```
Accepts `viewer_id` OR `viewer_ip` — not both.

---

### The Viewer + Tag Problem — Two-Step Workflow

If a user asks for **"sessions for viewer X where [tag] is [value]"** — stop and explain before building:

> "The Viewer Sessions endpoint retrieves all sessions for a specific viewer but does not support tag or dimension filtering server-side. Pull all sessions for the viewer (up to 500), then filter client-side on the response."

**Step 1 — API call (Viewer Sessions, no tag filter in the URL):**
```
{{url}}/insights/3.0/sessions/content/viewer?viewer_id={viewer_id_value}&start_epoch_ms={start_ms}&end_epoch_ms={end_ms}&limit=500
```

**Step 2 — Client-side filter on the response (Python):**
```python
sessions = response['sessions']
# Custom tags live in tags.custom_tags
filtered = [s for s in sessions
            if s['tags']['custom_tags'].get('{tag_name}') == '{tag_value}']
# Standard Conviva dimensions live in tags.selected_dimensions
filtered = [s for s in sessions
            if s['tags']['selected_dimensions'].get('device_os') == 'Android']
```

---

### Time Range Formats

Use **only one** format per request.

| Format | Params | Example |
|---|---|---|
| ISO 8601 | `start_date` + `end_date` | `start_date=2023-01-01T01:00:00Z&end_date=2023-01-02T04:00:00Z` |
| Epoch seconds | `start_epoch` + `end_epoch` | `start_epoch=1641009600&end_epoch=1641096000` |
| Epoch milliseconds | `start_epoch_ms` + `end_epoch_ms` | `start_epoch_ms=1775341239973&end_epoch_ms=1777933239973` |
| Days (rolling window) | `days` | `days=30` |

---

### Filter Syntax — Content and Ad Sessions

```
?{standard_dimension}={value}      # Conviva standard dimensions — use name directly
?tag_{tag_name}={value}            # Custom account tags — tag_ prefix required, no quotes
```

**Multiple values, same dimension = OR:**
```
?device_os_version=Android 9&device_os_version=Android 10
```

**Session status boolean filters:**
```
?is_video_start_failure_tech=true
?is_video_playback_failure_tech=true
?is_exit_before_video_start=true
```

> ⚠ Dimension values are **case-sensitive**.

Always set `limit=500` unless the user explicitly wants fewer results.

---

### Sessions Response Structure

```json
{
  "sessions": [
    {
      "conviva_session_id": "...",
      "viewer_id": "...",
      "timestamps": {
        "start": { "epoch_ms": 1678829756486, "iso_date": "2023-03-14T21:35:56.486Z" },
        "end":   { "epoch_ms": 1678829756487, "iso_date": "2023-03-14T21:35:56.487Z" }
      },
      "status_info": {
        "is_ended": true,
        "is_exit_before_video_start": true,
        "is_video_start_failure_tech": false,
        "is_video_playback_failure_tech": false,
        "errors": []
      },
      "lifetime_metrics": {
        "playing_time_ms": 0,
        "rebuffering_ratio_percent": 0,
        "connection_induced_rebuffering_ratio_percent": 0,
        "video_start_time_ms": -3000
      },
      "content_info": {
        "asset": "...",
        "category": "VoD",
        "length_ms": 900000,
        "stream_url": "..."
      },
      "device_info": {
        "name": "...",
        "os": "...",
        "os_version": "..."
      },
      "geo_info": {
        "city": "...",
        "country": { "name": "...", "code": "US" },
        "dma": "..."
      },
      "network_info": {
        "cdn": ["..."],
        "ip": "...",
        "isp": "..."
      },
      "tags": {
        "selected_dimensions": {
          "device_os_version": "...",
          "app_version": "...",
          "browser_name": "..."
        },
        "custom_tags": {
          // Account-specific tags — keys vary by account
        }
      }
    }
  ]
}
```

**Key field paths for client-side filtering:**
- Standard Conviva dimensions → `tags.selected_dimensions.{dimensionName}`
- Custom account tags → `tags.custom_tags.{tagName}`

---

### Common Sessions Query Templates

#### Viewer Sessions — by viewer ID
```
{{url}}/insights/3.0/sessions/content/viewer?viewer_id={viewer_id_value}&start_epoch_ms={start_ms}&end_epoch_ms={end_ms}&limit=500
```

#### Viewer Sessions — by IP address
```
{{url}}/insights/3.0/sessions/content/viewer?viewer_ip={ipv4_or_ipv6}&days=20&limit=500
```

#### Content Sessions — filter by custom tag
```
{{url}}/insights/3.0/sessions/content?tag_{tag_name}={tag_value}&start_epoch_ms={start_ms}&end_epoch_ms={end_ms}&limit=500
```

#### Content Sessions — diagnose VSF errors on specific OS versions
```
{{url}}/insights/3.0/sessions/content?is_video_start_failure_tech=true&device_os_version=Android 9&device_os_version=Android 10&start_epoch_ms={start_ms}&end_epoch_ms={end_ms}&limit=500
```

#### Viewer Summary — aggregate metrics for one viewer
```
{{url}}/insights/3.0/sessions/content/viewer/summary?viewer_id={viewer_id_value}&days=1
```

---

