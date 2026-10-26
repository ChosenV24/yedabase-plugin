#!/usr/bin/env python3
"""Parse YedaBase firm notes into a board. Input: notes.json saved from my_notes
(list of {firm_id, firm_name, text, created_at, author}). Lines in the shape
  [YB] <skill> | <YYYY-MM-DD> | status=<v> | next=<v> | due=<v> | owner=<v> | path=<v> | <free>
are read; other lines are ignored. The latest [YB] line per firm wins.
Outputs board.json: rows (firm, status, last_action, last_date, next, due, owner,
path), due_today (due <= today), stale (no action in --stale-days), by_status.

Usage:
  python parse_notes.py notes.json board.json --today 2026-10-16 --stale-days 14 [--owner me@firm.com]
"""
import argparse, json, re
from collections import Counter
from datetime import date, timedelta

LINE = re.compile(r"^\[YB\]\s*(?P<skill>[\w-]+)\s*\|\s*(?P<date>\d{4}-\d{2}-\d{2})\s*\|(?P<rest>.*)$")


def parse_line(s):
    m = LINE.match(s.strip())
    if not m:
        return None
    d = {"skill": m.group("skill"), "date": m.group("date"), "free": ""}
    for part in m.group("rest").split("|"):
        part = part.strip()
        if "=" in part and part.split("=")[0].strip() in ("status", "next", "due", "owner", "path"):
            k, v = part.split("=", 1); d[k.strip()] = v.strip()
        elif part:
            d["free"] = (d["free"] + " " + part).strip()
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("notes"); ap.add_argument("out")
    ap.add_argument("--today", required=True); ap.add_argument("--stale-days", type=int, default=14)
    ap.add_argument("--owner", default="")
    a = ap.parse_args()
    today = date.fromisoformat(a.today)
    notes = json.load(open(a.notes))
    latest = {}
    for n in notes:
        for line in str(n.get("text", "")).splitlines():
            p = parse_line(line)
            if not p:
                continue
            fid = str(n.get("firm_id"))
            if fid not in latest or p["date"] >= latest[fid]["date"]:
                latest[fid] = {**p, "firm": n.get("firm_name", fid), "firm_id": fid}
    rows = []
    for fid, p in latest.items():
        if a.owner and p.get("owner") and p["owner"] != a.owner:
            continue
        rows.append({"firm": p["firm"], "firm_id": fid, "status": p.get("status", ""), "last_action": p["skill"],
                     "last_date": p["date"], "next": p.get("next", ""), "due": p.get("due", ""), "owner": p.get("owner", ""), "path": p.get("path", "")})
    due = [r for r in rows if r["due"] and r["due"] <= a.today and r["status"] not in ("passed", "meeting-booked")]
    stale = [r for r in rows if date.fromisoformat(r["last_date"]) <= today - timedelta(days=a.stale_days)
             and r["status"] not in ("passed", "not-now", "meeting-booked") and not r["due"]]
    out = {"rows": sorted(rows, key=lambda r: (r["due"] or "9999", r["last_date"])), "due_today": due, "stale": stale,
           "by_status": dict(Counter(r["status"] for r in rows)), "count": len(rows)}
    json.dump(out, open(a.out, "w"), indent=2)
    print(json.dumps({"firms": len(rows), "due": len(due), "stale": len(stale), "by_status": out["by_status"]}))


if __name__ == "__main__":
    main()
