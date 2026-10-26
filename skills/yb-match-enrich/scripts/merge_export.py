#!/usr/bin/env python3
"""Stage 4: merge YedaBase export rows (from export_list pages) into the copy.

export_list returns JSON pages {rows: [...], page, total_pages, ...}. Save each
page as export_pN.json (or one combined export.json with a rows array). This
script merges them by yb_id. Only empty cells are filled unless the column is
named in --overwrite. Every row touched gets yb_source = "YedaBase <id>, export
<date>". Writes enrich-stats.json (cells added per column).

Usage:
  python merge_export.py COPY.csv OUT.csv --export export_p1.json export_p2.json --date 2026-10-16
         [--overwrite "Decision maker 1,Email 1"] [--map yb_map.json]

--map is an optional JSON {yedabase_column: client_column}. Without it, YedaBase
columns are added to the copy under their own names prefixed "YB ".
"""
import argparse, csv, json
from collections import Counter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy"); ap.add_argument("out")
    ap.add_argument("--export", nargs="+", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("--overwrite", default="")
    ap.add_argument("--map", default="")
    a = ap.parse_args()
    overwrite = {c.strip() for c in a.overwrite.split(",") if c.strip()}
    cmap = json.load(open(a.map)) if a.map else {}
    export = {}
    for p in a.export:
        data = json.load(open(p))
        for row in data.get("rows", data if isinstance(data, list) else []):
            fid = str(row.get("firm_id") or row.get("id") or "")
            if fid:
                export[fid] = row
    with open(a.copy, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    added = Counter(); touched = 0
    for r in rows:
        src = export.get(str(r.get("yb_id", "")))
        if not src:
            continue
        changed = False
        for ycol, val in src.items():
            if ycol in ("firm_id", "id") or val in (None, ""):
                continue
            tcol = cmap.get(ycol, "YB " + ycol)
            if tcol not in fields:
                fields.append(tcol)
            cur = r.get(tcol, "")
            if cur in ("", None) or tcol in overwrite:
                if cur != str(val):
                    r[tcol] = str(val); added[tcol] += 1; changed = True
        if changed:
            touched += 1
            r["yb_source"] = f"YedaBase {r['yb_id']}, export {a.date}"
    if "yb_source" not in fields:
        fields.append("yb_source")
    for r in rows:
        for c in fields:
            r.setdefault(c, "")
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    stats = {"rows_enriched": touched, "cells_added": dict(added), "export_rows_received": len(export)}
    json.dump(stats, open("enrich-stats.json", "w"), indent=2)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
