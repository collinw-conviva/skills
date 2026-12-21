# Reading and validating a Metrics V3 response

Read this when the user shares a response, a query came back empty or odd, or you need to parse results in code. All numbers in the examples are made up.

## Response Structure

Every API response returns three top-level keys:

```json
{
  "time_series": [...],
  "total": {...},
  "_meta": {...}
}
```

### time_series
Array of time buckets. When `granularity=ALL` this is always a single-item array.

```json
"time_series": [{
  "timestamp": {
    "epoch_ms": 1767225600000,
    "iso_date": "2026-01-01T00:00:00.000Z"
  },
  "dimensional_data": [
    {
      "dimension": {
        "key": "device_category",
        "value": "Roku",
        "description": "Roku"
      },
      "metrics": {
        "streaming_performance_index": { "value": 70.0 },
        "high_rebuffering":            { "count": 1000, "percentage": 10.0 },
        "ended_plays":                 { "count": 10000 },
        "unique_devices":              { "count": 2000 },
        "connection_induced_rebuffering_ratio": { "ratio": 0.1 }
      }
    }
  ]
}]
```

**Note:** API returns dimension keys and metric names with underscores in the response, even though the request uses hyphens. `high-rebuffering` in the request → `high_rebuffering` in the response.

### total
Aggregate across all dimensional rows — same metric shape as dimensional_data.

### _meta — always check this first
Rich metadata about what was actually executed. Critical fields:

```json
"_meta": {
  "caller": {
    "c3_account": "c3.your-account",
    "client_id": "..."
  },
  "conviva_trace_id": "...",
  "request": {
    "path": "...",
    "querystring": "..."
  },
  "queries": {
    "start_epoch_ms": 1767225600000,
    "end_epoch_ms": 1769904000000,
    "granularity": "ALL",
    "metric": ["unique-devices", "..."]
  },
  "annotations": []
}
```

### ⚠ Annotations — critical validation step
The API may silently adjust the query interval. Always check `_meta.annotations` before trusting the data window.

**Note on tag filters:** `tag_*` filter params are applied server-side but do NOT appear in `_meta.queries` echo. This is expected behavior — validate these via `_meta.request.querystring` instead.

**Response Validation — do this before analyzing anything**

Check every one of these:

| What to check | Where to look | Reject if |
|---|---|---|
| Correct account | `_meta.caller.c3_account` | Does not match expected account |
| Feed filter present | `_meta.request.querystring` | Feed filter tag is missing when one was intended |
| Correct feed filter value | `_meta.request.querystring` | Wrong value for the feed tag |
| Correct metric(s) | `_meta.request.params.query.metric` | Any intended metric is missing |
| Correct group-by dimension | `_meta.request.path` | Wrong dimension in the path |
| Correct device filter | `_meta.request.querystring` | `device_category` missing or wrong when a device scope was intended |
| Correct date range | `_meta.request.querystring` | `start_date` or `end_date` wrong |
| Correct kpi_id | `_meta.request.querystring` | `kpi_id` missing or wrong value |
| Correct granularity | `_meta.request.querystring` | Wrong granularity for the analysis type |
| Any annotations | `_meta.annotations` | Flag any query interval adjustments |

**Reject message format:**
> "This response does not match what was requested. [Specific mismatch]. Please check your query and resubmit."

Do not proceed with analysis until the response matches the request exactly.

---

## Metric Sub-Key Reference

Metric names in requests use hyphens. In responses they use underscores. Sub-keys vary by metric type:

| Metric | Sub-keys | Notes |
|---|---|---|
| `streaming_performance_index` | `value` | NOT `percentage` — sub-key is `value` |
| `high_rebuffering` | `count` + `percentage` | Use `percentage` for rate |
| `cir_related_exits` | `count` + `percentage` | Use `percentage` for rate |
| `connection_induced_rebuffering_ratio` | `ratio` | NOT `value` — sub-key is `ratio`. Scale 0–100 (max per `ratio_info`). e.g. `0.0956` = 9.56% |
| `video_playback_failures_tech` | `count` + `percentage` | Use `percentage` for rate |
| `video_start_failures_tech` | `count` + `percentage` | Use `percentage` for rate |
| `unique_devices` | `count` | Count only |
| `ended_plays` | `count` + `per_unique_device` | `per_unique_device` pre-calculated |
| `minutes_played` | `count` + `per_ended_play` + `per_unique_device` | Both Mins/Play and Mins/Device pre-calculated — no division needed |
| `low_bitrate` | `count` + `percentage` | Use `percentage` for rate |
| `exits_before_video_start` | `count` + `percentage` | Use `percentage` for rate |

**Never assume sub-key.** Always read from the actual response. Key corrections vs common assumptions:
- `streaming_performance_index` → `value` (not `percentage`)
- `connection_induced_rebuffering_ratio` → `ratio` (not `value`)
- `minutes_played` → has `per_ended_play` and `per_unique_device` built in — no manual calculation needed
- `ended_plays` → has `per_unique_device` built in

---

## Parsing Pattern (Python)

```python
import json

def parse_conviva_response(json_data):
    r = json.loads(json_data) if isinstance(json_data, str) else json_data
    
    # ── 1. Validate metadata ──────────────────────────────────
    meta = r['_meta']
    account = meta['caller']['c3_account']
    trace_id = meta['conviva_trace_id']
    
    # Check for query adjustments
    annotations = meta.get('annotations', [])
    if annotations:
        for a in annotations:
            print(f"  ⚠ ANNOTATION: {a['cause']} → {a['value']}")
    
    # Confirm actual execution window
    actual_start = meta['queries'].get('start_epoch_ms')
    actual_end   = meta['queries'].get('end_epoch_ms')
    
    # ── 2. Extract totals ─────────────────────────────────────
    total = r['total']
    
    # ── 3. Extract dimensional data ───────────────────────────
    # granularity=ALL → single time bucket
    rows = r['time_series'][0]['dimensional_data']
    
    results = []
    for row in rows:
        dim_value = row['dimension']['value']
        dim_desc  = row['dimension'].get('description') or dim_value
        metrics   = row['metrics']
        
        def get_metric(name, subkey=None):
            key = name.replace('-', '_')
            m = metrics.get(key, {})
            if not m: return None
            if subkey: return m.get(subkey)
            if key == 'streaming_performance_index': return m.get('value')
            if key == 'connection_induced_rebuffering_ratio': return m.get('ratio')
            if key == 'minutes_played': return m.get('per_ended_play')
            if key == 'ended_plays': return m.get('count')
            return m.get('percentage', m.get('count', m.get('value', m.get('ratio'))))
        
        results.append({
            'dimension': dim_value,
            'label':     dim_desc,
            'spi':       get_metric('streaming-performance-index'),
            'hi_reb':    get_metric('high-rebuffering'),
            'cir':       get_metric('cir-related-exits'),
            'cirr':      get_metric('connection-induced-rebuffering-ratio'),
            'vpf_t':     get_metric('video-playback-failures-tech'),
            'vsf_t':     get_metric('video-start-failures-tech'),
            'low_bit':   get_metric('low-bitrate'),
            'ended':     get_metric('ended-plays'),
            'devices':   get_metric('unique-devices'),
        })
    
    return results, total, annotations
```

---

## Time Series Parsing (granularity=PT1H)

When using hourly granularity, `time_series` has multiple items — one per hour:

```python
def parse_time_series(r):
    series = []
    for bucket in r['time_series']:
        ts = bucket['timestamp']['iso_date']
        for row in bucket['dimensional_data']:
            series.append({
                'timestamp': ts,
                'dimension': row['dimension']['value'],
                # ... metrics
            })
    return series
```

---

