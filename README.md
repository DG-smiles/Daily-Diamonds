# Chadwick Slim JSON

`public/chadwick-slim.json` is a compact cross-reference file mapping MLB Stats API
player IDs (MLBAM) to Baseball Reference and FanGraphs IDs. It is used by the
Daily Diamonds app instead of fetching the full 16-shard Chadwick register CSV
(~5-8 MB) on every session open.

## File format

```json
{
  "800231": {"b": "chowon01",  "m": "cho---001won", "f": "sa934023"},
  "824604": {"b": "",          "m": "doyle-001lia", "f": ""},
  "802139": {"b": "wetherj01", "m": "",             "f": "sa123456"}
}
```

Keys are MLBAM player ID strings. Values are objects with up to three keys:
- `b` — `key_bbref`: Baseball Reference MLB player page slug
- `m` — `key_bbref_minors`: Baseball Reference minor league register slug
- `f` — `key_fangraphs`: FanGraphs player ID

Keys are omitted when their value is empty, keeping the file compact (~200-300 KB).

## Updating manually

```bash
python update_chadwick.py --out public/chadwick-slim.json
```

Requires Python 3.8+. No third-party packages needed.

## Automated updates

`.github/workflows/update-chadwick.yml` runs this script every Monday at 6 AM UTC
and commits the result if anything changed. The Chadwick register is updated roughly
weekly during the season, so this keeps the app's cross-references current for new
draftees and international signees without any manual steps.

To trigger a manual run: GitHub → Actions → "Update Chadwick Slim JSON" → Run workflow.

## App integration

The app fetches `chadwick-slim.json` once at session start (replacing the old
16-CSV fetch), caches it in `localStorage` with a 7-day TTL, and uses it for:
- `playerBadges()` — BR/FG/Savant badge cluster for MLB players
- `milbPlayerBadges()` — BR register/FG badge cluster for MiLB players
  (uses `key_bbref_minors` URL format: `baseball-reference.com/register/player.fcgi?id=...`)
