# Daily ◆ Diamonds

A mobile-first MLB daily stats tracker built as a single HTML file. No backend, no build step, no dependencies to install. Deployed on Vercel and shared as a URL.

Live: **[daily-diamonds.vercel.app](https://daily-diamonds.vercel.app)**

---

## What it does

Daily Diamonds pulls live and final game data from the MLB Stats API and presents it across 12 swipeable cards:

| Card | Description |
|------|-------------|
| 🏆 Standings | Current MLB division standings |
| ⚾ Scores | Live, scheduled, and final game scores |
| ⚡ Hitters | Top daily batters by CBR (Custom Batting Runs) |
| 💪 Starters | Top starting pitchers by pitching score |
| 🏹 Relievers | Top relief pitchers |
| ☠️ Shelled | Worst pitching performances of the day |
| 🐦 Team | Your favorite team's players, batters and pitchers |
| 🔥 Hottest | Rolling 7/14/30/season hitting leaders |
| 🧊 Coldest | Rolling 7/14/30/season laggards |
| 📊 HitRanks | Season-long percentile rankings powered by Baseball Savant |
| 🌱 Prospects | Daily minor league game stats for your team's affiliates |
| 🌿 Farm Trends | MiLB hitting leaderboards by org, level, and date range |

All data is fetched client-side directly from `statsapi.mlb.com`. No server, no API key required.

---

## Design

- Dark, warm aesthetic — tobacco, parchment, amber. Not cold blue dark mode.
- Mobile-first portrait layout with swipe navigation and pull-to-refresh.
- Installable as a PWA via "Add to Home Screen" on iOS and Android.
- Fonts: Nunito Black, Bebas Neue, DM Mono (Google Fonts CDN).

---

## Repository structure

```
index.html              — The entire app. All HTML, CSS, and JavaScript in one file.
chadwick-slim.json      — Cross-reference map: MLB Stats API ID → BR/FanGraphs IDs.
update_chadwick.py      — Script to regenerate chadwick-slim.json from the Chadwick Bureau register.
.github/workflows/
  update-chadwick.yml   — GitHub Action: rebuilds chadwick-slim.json every Monday at 6 AM UTC.
manifest.json           — PWA manifest (icons, display mode, theme color).
favicon.png             — Browser tab icon.
icon-180.png            — Apple touch icon.
icon-192.png            — Android home screen icon.
icon-512.png            — Large PWA icon.
icon-512-maskable.png   — Maskable icon (safe-zone centered for Android circular crop).
```

---

## Chadwick cross-reference

`chadwick-slim.json` maps MLB Stats API player IDs to Baseball Reference and FanGraphs IDs. It is generated from the [Chadwick Bureau register](https://github.com/chadwickbureau/register) and served statically from this repo rather than fetched as 16 raw CSV shards (~6 MB) on every session open.

**To regenerate manually:**

```bash
python update_chadwick.py --out chadwick-slim.json
```

Requires Python 3.8+, no third-party packages. The GitHub Action runs this automatically every Monday and commits the result if anything changed.

---

## Deployment

The app is deployed on [Vercel](https://vercel.com) with zero configuration. Vercel serves `index.html` at the root and `chadwick-slim.json` at `/chadwick-slim.json`. Any push to `main` triggers a redeploy.

---

## Stat formulas

**CBR (Custom Batting Runs)** — the app's primary batter ranking metric. A park- and era-adjusted run value derived from wOBA using 2026 FanGraphs linear weights, scaled by weighted plate appearances, with SB/CS/R/RBI contributions folded in.

**Pitching Score** — a composite game score for starters and relievers. Rewards IP, strikeouts, quality starts, wins, saves, and holds. Penalizes earned runs, hits, HBP, wild pitches, balks, and blown saves. SP and RP are weighted differently.

---

## Notes

- The app is portrait-only. A landscape overlay fires on mobile if the device is rotated.
- Standings always reflect the current date regardless of the selected game date.
- The Chadwick cache in `localStorage` expires after 7 days and re-fetches automatically.
- Pull-to-refresh reloads daily game data but preserves range-based caches (Hottest, Coldest, Farm Trends, HitRanks) to avoid unnecessary re-fetching.
