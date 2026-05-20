#!/usr/bin/env python3
"""
update_chadwick.py
------------------
Fetches all 16 Chadwick Bureau register CSV shards, extracts the four columns
the Daily Diamonds app needs, and writes a compact JSON file.

Output: chadwick-slim.json
Format: { "mlbamId": {"b": "bbref_id", "m": "bbref_minors_id", "f": "fangraphs_id"}, ... }

Keys are MLB Stats API (MLBAM) player ID strings.
Values omit keys whose value is empty to keep the file compact.

Usage:
  python update_chadwick.py              # writes chadwick-slim.json in cwd
  python update_chadwick.py --out ../public/chadwick-slim.json
  python update_chadwick.py --dry-run    # prints stats only, no file written
"""

import argparse
import csv
import io
import json
import sys
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

CHADWICK_BASE = "https://raw.githubusercontent.com/chadwickbureau/register/master/data/"
SHARDS = list("0123456789abcdef")
DEFAULT_OUT = "chadwick-slim.json"
TIMEOUT = 30  # seconds per shard


def fetch_shard(shard: str) -> tuple[str, str | None]:
    """Fetch one CSV shard. Returns (shard, text) or (shard, None) on failure."""
    url = f"{CHADWICK_BASE}people-{shard}.csv"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as resp:
            return shard, resp.read().decode("utf-8")
    except urllib.error.URLError as e:
        print(f"  ✗ people-{shard}.csv failed: {e}", file=sys.stderr)
        return shard, None


def parse_shard(text: str) -> list[dict]:
    """Parse a CSV shard and return rows that have at least one useful ID."""
    rows = []
    reader = csv.DictReader(io.StringIO(text))
    for row in reader:
        mlbam = row.get("key_mlbam", "").strip()
        if not mlbam:
            continue  # no MLBAM ID — can't use in the app

        b = row.get("key_bbref", "").strip()
        m = row.get("key_bbref_minors", "").strip()
        f = row.get("key_fangraphs", "").strip()

        if not b and not m and not f:
            continue  # nothing useful for the app

        entry = {}
        if b: entry["b"] = b
        if m: entry["m"] = m
        if f: entry["f"] = f
        rows.append((mlbam, entry))
    return rows


def main():
    parser = argparse.ArgumentParser(description="Build chadwick-slim.json for Daily Diamonds")
    parser.add_argument("--out", default=DEFAULT_OUT, help=f"Output path (default: {DEFAULT_OUT})")
    parser.add_argument("--dry-run", action="store_true", help="Print stats only, don't write file")
    parser.add_argument("--workers", type=int, default=8, help="Parallel download workers (default: 8)")
    args = parser.parse_args()

    print(f"Fetching {len(SHARDS)} Chadwick register shards...")
    t0 = time.time()

    # Fetch all shards in parallel
    shard_texts = {}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(fetch_shard, s): s for s in SHARDS}
        for future in as_completed(futures):
            shard, text = future.result()
            if text is not None:
                shard_texts[shard] = text
                print(f"  ✓ people-{shard}.csv ({len(text):,} bytes)")

    fetch_time = time.time() - t0
    print(f"\nFetched {len(shard_texts)}/{len(SHARDS)} shards in {fetch_time:.1f}s")

    if not shard_texts:
        print("ERROR: No shards fetched. Check network connection.", file=sys.stderr)
        sys.exit(1)

    # Parse all shards
    print("\nParsing...")
    result = {}
    total_rows = 0
    kept_rows = 0
    has_b = has_m = has_f = 0

    for shard in SHARDS:
        if shard not in shard_texts:
            continue
        rows = parse_shard(shard_texts[shard])
        for mlbam, entry in rows:
            total_rows += 1
            # Last shard wins if same MLBAM appears twice (shouldn't happen, but safe)
            result[mlbam] = entry
            if "b" in entry: has_b += 1
            if "m" in entry: has_m += 1
            if "f" in entry: has_f += 1

    kept_rows = len(result)

    # Stats
    print(f"\n{'='*50}")
    print(f"Total MLBAM IDs with at least one cross-ref: {kept_rows:,}")
    print(f"  key_bbref (MLB BR page):          {has_b:,}")
    print(f"  key_bbref_minors (MiLB BR page):  {has_m:,}")
    print(f"  key_fangraphs (FanGraphs page):   {has_f:,}")

    # Estimate output size
    json_str = json.dumps(result, separators=(",", ":"), sort_keys=True)
    size_kb = len(json_str.encode("utf-8")) / 1024
    print(f"\nOutput size: {size_kb:.1f} KB ({len(result):,} entries)")
    print(f"{'='*50}")

    if args.dry_run:
        print("\n--dry-run: no file written.")
        return

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(json_str)

    total_time = time.time() - t0
    print(f"\n✅ Written to {args.out} in {total_time:.1f}s total")


if __name__ == "__main__":
    main()
