---
name: yb-pipeline
description: "Pipeline. Where every conversation stands. Use when a YedaBase client asks what is due, what is new, where they are with a shortlist or a firm, what changed in YedaBase for their lists, wants a hand-off to a teammate, a snooze, to mark a firm passed, to capture a reply, or a summary to prepare for a partner meeting, a boss or the team. Reads the firm notes and lists written by the other YedaBase skills; reports only what the client chose to track; weekly scheduled run only on opt-in. Triggers: \"what's due\", \"where am I with\", \"what's new\", \"pipeline\", \"prep me for Monday's partner meeting\", \"anything I need to do today\"."
---

# Pipeline

Where every conversation stands. Quiet by default.

Canonical copy: `get_playbook "yb-pipeline"`. Call it at the start and follow the server copy if it differs from this one. When a step needs the script, save the code block below as `parse_notes.py` in the client's YedaBase working folder and run it from there.

## Where this runs

| Client | Runs | Scheduled mode |
|---|---|---|
| Claude.ai, Cowork, ChatGPT | yes | their scheduled tasks, weekly at most, only on opt-in |
| Gemini, Le Chat, Perplexity, Cursor, Codex, Copilot | yes | on demand; scheduled where the client offers it |

## The rule

YedaBase enriches your data. Your data never enriches YedaBase. Pipeline reads your own notes and lists. It never reads mail unless connected and asked in that run, never adds a reminder on its own, never creates a schedule unless you said yes, and never sends anything.

## Source of truth

Firm notes in the `[YB]` grammar (written by Shortlist, Research, Way In, Reach Out) and the lists. Save `my_notes` to notes.json and run `parse_notes.py`; the latest `[YB]` line per firm wins. Read `events`, `team`, `yb-preferences`.

## Modes, on demand

- Quiet default (any trigger without a mode): five lines or fewer: due this week, replies to handle, stale firms. Silence is valid: "nothing due, nothing changed."
- One-line mode: "anything I need to do today?" answered in one sentence.
- Status ("show the board"): one table per list: firm, path, last action and date, next action and date, owner. Stale rows (no action in 14 days, no date set) first. Filter: mine, everyone, by owner.
- Due: only items with a date the client set: follow-up touches, revisit dates, connector reminders they accepted, events ("3 firms on your list at <event> in 14 days, 2 not yet messaged").
- Changed: new data on list firms since the last release (index `data_version` compared with what notes recorded), firms archived from YedaBase, new upcoming events on list firms. For firms on the client's lists, also a Latest decision-maker change, a new Latest fund or a new Last investment dated after the last note on the firm, one line each with the date and its link. One line about Match & Enrich refresh if a copy is older than the index as-of date; said once per session.
- Reply capture: the client pastes a reply; status updated; next step offered through Reach Out.
- Snooze: "push <firm> a week" or "to <date>": the due date moves, one note line.
- Mark passed: archives the firm from the list with a reason line; it never comes back as stale.
- Hand-off: "give <firm> to Maya": owner set, one note line; Maya sees it in her next run.
- Conflict line, only when it happens: two seats touching the same firm in the same week get one line each ("Dan messaged this firm on Tuesday").
- Event week: when an attended event is 14 days out, Due groups the firms attending it.
- Connectors shared: a super connector one seat found is in the shared `connectors` note; when a firm's path runs through a connector a teammate knows, say "ask Dan, he knows Adam" rather than proposing a second ask.

## Meeting prep summary (on request)

- "prep me for Monday's partner meeting": half a page for reading aloud: pipeline in numbers (firms in play, by stage, by path); what moved this week (replies, meetings booked, intros landed); what's stuck and why; asks of the room ("who knows anyone at these three firms"); next week's plan; events coming up and who's going.
- "for my boss": two paragraphs, no table.
- "for the team": the board with owners.
Export as a doc or markdown to `YedaBase/Pipeline/<date> summary.md`, or pasted into an email draft. Never sent by the skill.

## Scheduled mode (opt-in only)

Offered once at the end of an on-demand run: "Want this weekly?" If yes, create the scheduled task in the client (Claude.ai scheduled tasks, Cowork, ChatGPT tasks): weekly, Sunday evening or Monday morning in their time zone, their choice. Runs Due and Changed only. Sends nothing when there is nothing. Weekly is the maximum; no daily. The agent never creates the schedule on its own.

## Actions, each with approval

Move a status; set or clear a date; assign to a seat; archive from a list; hand off to Reach Out for the next touch. Every change is one `add_note` line in the grammar.

## Portal mirror

The same status lines show on the list page in the portal (list-item status field) so a teammate without AI sees the board.

## Rules

Reports only what the client chose to track. Never adds reminders. Never reads mail unless connected and asked. Every row carries the note line it came from. Five lines or fewer unless asked for the board.

## Script

### parse_notes.py
```python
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
```
