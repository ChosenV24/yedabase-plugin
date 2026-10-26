#!/usr/bin/env python3
"""Stage 6: apply approved fix groups from proposed-fixes.csv to the copy.

Groups are the `type` values: correct (value replaced), merge (duplicate row
removed, its non-empty cells copied into the kept row), flag (a yb_flag note is
added; nothing removed), review (yb_flag note only). Only the groups named in
--approve are applied. Writes change-log.csv (row_index, column, before, after,
reason, source) and prints before/after counts. The original file is never read
or written by this script; it works on the copy only.

Usage:
  python apply_fixes.py COPY.csv proposed-fixes.csv OUT.csv --approve "correct,merge" [--date 2026-10-16]
"""
import argparse, csv, json
from collections import Counter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy"); ap.add_argument("fixes"); ap.add_argument("out")
    ap.add_argument("--approve", default=""); ap.add_argument("--date", default="")
    a = ap.parse_args()
    approved = {t.strip() for t in a.approve.split(",") if t.strip()}
    with open(a.copy, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    if "yb_flag" not in fields:
        fields.append("yb_flag")
    with open(a.fixes, newline="", encoding="utf-8-sig") as f:
        fixes = list(csv.DictReader(f))
    log = []; drop = set(); stats = Counter()
    for fx in fixes:
        t = fx["type"]
        if t not in approved:
            continue
        i = int(fx["row_index"]); r = rows[i]
        if t == "correct":
            before = r.get(fx["column"], "")
            r[fx["column"]] = fx["after"]
            log.append((i, fx["column"], before, fx["after"], fx["reason"], "Match & Enrich")); stats["corrected"] += 1
        elif t == "merge":
            keep = int(fx["after"].split()[1]) if fx["after"].startswith("row ") else None
            if keep is not None and keep != i:
                for c in fields:
                    if not rows[keep].get(c) and r.get(c):
                        rows[keep][c] = r[c]
                        log.append((keep, c, "", r[c], f"copied from merged row {i}", "Match & Enrich"))
                drop.add(i); stats["merged"] += 1
                log.append((i, "*", "row", "removed", fx["reason"], "Match & Enrich"))
        elif t in ("flag", "review"):
            note = f"{fx['column']}: {fx['reason']}"
            r["yb_flag"] = (r.get("yb_flag", "") + "; " + note).strip("; ")
            log.append((i, "yb_flag", "", note, fx["reason"], "Match & Enrich")); stats["flagged"] += 1
    kept = [r for i, r in enumerate(rows) if i not in drop]
    for r in kept:
        for c in fields:
            r.setdefault(c, "")
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(kept)
    with open("change-log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["row_index", "column", "before", "after", "reason", "source"]); w.writerows(log)
    out = {"rows_before": len(rows), "rows_after": len(kept), **stats, "changes_logged": len(log)}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
