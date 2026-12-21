# Setting up for a Conviva account

Read this the first time you build queries for an account in a conversation, or when the user hasn't supplied the account docs yet.

Every Conviva account has its own custom dimensions, feed tags and KPI definitions, so the skill never assumes them. Tag names that look right but don't exist return empty or misleading results without an error.

## 1. Get the three account API docs

Ask the user for these files, which they can export from the account's Developer Center in Pulse:

| File | Contents |
|---|---|
| `API_Documentation.json` | Metrics, parameters, endpoint patterns |
| `API_Documentation_custom-dimensions.json` | Account-specific custom dimension tag keys |
| `API_Documentation_dimensions.json` | Conviva standard dimensions for this account |

Read all three before building a query. If the user can't share them, build the query with clearly marked placeholders (`tag_{feed_key}={feed_value}`) and say which values they need to fill in.

## 2. Pin down the account values

| Value | Where to find it | Example |
|---|---|---|
| Account name | `API_Documentation.json` header, or ask | `c3.example-account` |
| Feed filter tag key | Custom dimensions doc: the dimension for content source, feed or platform | varies |
| Feed filter values | Same file: the values for that tag | varies |
| KPI IDs in use | Ask the user or their account team | `1` (SPI Good is the usual Live default) |

## 3. Keep account notes outside the skill

Don't edit this skill to store account values: installed skills are often read-only, and the same skill serves many accounts. Instead, offer the user a short notes block they can keep in their project (for example in `CLAUDE.md` or a project file) and paste back next time:

```
## Conviva API notes: {account_name}

Feed filters:
- &tag_{feed_key}={value_1} -> [what this feed is]
- &tag_{feed_key}={value_2} -> [what this feed is]

KPI IDs:
- kpi_id=1 = SPI Good (default for Live)
- kpi_id=2 = [account definition, if used]

Custom dimension highlights:
- {tag_key}: [description], used for [filtering / group-by]
```

If the user already has such notes, read them before asking for anything.
