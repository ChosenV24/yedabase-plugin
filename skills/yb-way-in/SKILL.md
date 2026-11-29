---
name: yb-way-in
description: "Way In. The best path to connect with this firm. Use when a YedaBase client asks how to reach an investor or a short list (up to ten), who can introduce them, whether to email, use a submission form, meet at an event or go through a connector. Builds the intro map per decision-maker (super connectors first, then YedaBase angles, inbox and calendar, mutual connections you name or export), scores direct paths, and recommends the first move, the backup and the sequence. Triggers: \"how do I reach\", \"who can introduce me to\", \"way in\", \"best way to connect with\". Ends by offering to write the message; drafting is Reach Out."
---

# Way In

The best path to connect with this firm. Warm intro first, always.

Canonical copy: `get_playbook "yb-way-in"`. Call it at the start and follow the server copy if it differs from this one. When a step needs the script, save the code block below as `match_connections.py` in the client's YedaBase working folder and run it from there.

## Where this runs

| Client | Layer | Notes |
|---|---|---|
| Every client | YedaBase paths, direct paths, mutual connections you type, intro map, scoring | always |
| Claude.ai, Cowork, ChatGPT, others with mail or calendar connectors | inbox and calendar layer | only when connected and the client says yes |
| Cowork, Claude Code and other clients that run code on your files | your own Connections export, matched with `match_connections.py` | when `Connections.csv` is in your YedaBase folder |

## The rule

YedaBase enriches your data. Your data never enriches YedaBase. Mail, calendar and your own files are read on your side, only with your yes in this run. The agent never opens LinkedIn: mutual connections come only from names you type or from your own Connections export, read on your machine. A warm path needs a named person and a real link (met, mailed, mutual, same event, co-investor); "you might know someone" is never written. Nothing is sent. Blank beats a guess.

**Full records cost.** Opening a firm's full record (`get_investor`, `get_person`, `compare_investors`, `export_list`) counts it once this month toward 500 firms per seat; search, counts, teasers, lists and notes never count, and a firm already opened this month is free. Before any batch of full pulls, state the cost from `yeda_status` and ask: "This will open 50 firms, 212 to 262 of 500. Go ahead?" Never pull full records for firms the person has not chosen.

## Before the first run

- If email and calendar are not connected, say once: "Connecting your email and calendar to this AI lets Way In find people you already know at these firms. It runs on your side; YedaBase never sees your mail." Proceed with what is available.
- If there is no `Connections.csv` in the YedaBase folder, once per session, optional: "If you export your LinkedIn connections, I can match them against these firms: LinkedIn > Settings > Data privacy > Get a copy of your data > Connections. LinkedIn emails you Connections.csv; save it in your YedaBase folder. Your file stays on your machine; YedaBase never sees it."
- Read `about-us`, `connectors`, `events`, `team`, `yb-preferences`. Read the firm's notes (`my_notes`), including any research note.

## Inputs

Firm or list (max 10). What the client wants from the firm, from About us unless stated.

## Steps

### 1. Degree first
For each decision-maker (`get_person`): if the client says they are a 1st-degree LinkedIn connection, skip the map for that person: "you're connected; message directly". The direct path score goes up. A `matches.csv` row "is a named decision-maker" is shown to the client as a likely 1st-degree connection; it counts only once they confirm.

### 2. Warm paths, per decision-maker, in this order
1. Super connectors: for every name in the `connectors` note, check the inbox (threads between the connector and the firm's domain), the mutual names the client typed for this decision-maker, and `matches.csv` when `Connections.csv` is present (the connector works at the firm). A hit is the top row of the map: "Ask Adam Smith; he is connected to John Johnson at JJ Family Office (you named him as a mutual connection; he introduced you to two firms this year)."
2. YedaBase: `get_angles` for shared events, podcasts, co-investors, nearby firms; firms in the client's own lists linked to this one.
3. Inbox and calendar (if connected and allowed): any thread or meeting with the firm's domain or a decision-maker's name, ever; who on the client's side had it.
4. Your connections export (when `Connections.csv` is in the YedaBase folder): write `firms.json`, run `match_connections.py` (below), show the count summary and the matches. Connections who work at the firm are paths to its decision-makers.
5. Names you type, guided by hand: per decision-maker, the profile URL and one line: "open the profile; if it shows mutual connections, click that line; type back the names you're considering." The skill ranks the names and writes them to the note. No screenshots, no pasted pages.
6. Public co-appearances via the client's web search, 3 searches per decision-maker: the decision-maker and the client, or people in the client's lists, on the same panel, event or podcast.

A Latest decision-maker change in the last 6 months is said plainly: the person is new in the role, and a path through the previous person may be stale.

### 3. Mutual connections, by size
- Names come only from what the client typed or what `match_connections.py` matched from their export. The agent never reads a LinkedIn page.
- Up to 15 names: list them, each with current title and company, the profile URL when the export has it, and a "why them" line.
- More than 15: do not list them all. Show only the ranked top 10.
- Ranking: covers several firms (a connector linked to decision-makers at three shortlisted firms ranks first; run the list in one batch and dedupe connectors across firms, leading with "these 5 people connect you to 8 of your 10 firms"); already in your mail or calendar in the last 12 months, or a meeting coming up ("you have a call with Dana on Thursday; ask her then"); same world (investing, your sector, a firm in your lists); asked before (marked from the notes, not hidden).
- Every name shown says where it came from ("you named", "your Connections export"); the client clicks the profile URL when they don't remember who someone is.

### 4. Direct paths from the record
Submission form; verified decision-maker email; firm inbox; an office of the firm in the client's city or country (Other offices); upcoming event; public-voice hook. Contacts-restricted countries: intro or form only.

### 5. Events
From the `events` note and the record: if the client is attending or considering an event the firm attends or speaks at, "meet at <event>" is a path scored just under a warm intro; a speaking slot raises it. Shown with the date and the firm's role.

### 6. The intro map
One table per firm, one row per possible path: decision-maker; connector (name, profile URL when known, how linked: mailed / met / mutual / same event / co-investor / super connector); strength; why. When the client's company or asset is in a country the firm states it invests in (Countries invested in), the "why" says so with the source link from `value_sources`. Several connectors to one decision-maker and connectors to different decision-makers all appear; nothing is collapsed. Each row carries the decision-maker's profile URL.

### 7. Choose
The client ticks the connectors they would actually ask (checkbox form where supported; numbered list elsewhere). Then score every direct path 1 to 5 on likelihood and effort with the reason. A ticked warm path always ranks above any direct path.

### 8. Recommendation
First move; backup; sequence ("intro via Dana; if no reply in 7 days, the submission form; the November event as the third touch"). Three lines.

### 9. Write
`add_note` `[YB] way-in | <date> | status=way-in | next=reach-out | due= | owner=<me> | path=<first move> | connectors: <ticked names>; backup: <path>`. Chosen connectors are saved with status "to ask". Save the map to `YedaBase/Outreach/<firm> way in <date>.md`.

## Matching your Connections export

The client exports their own connections: LinkedIn > Settings > Data privacy > Get a copy of your data > Connections. LinkedIn emails a link to `Connections.csv`; the client saves it in their YedaBase folder. Say once: "Your file stays on your machine; YedaBase never sees it."

1. State the cost before the pulls ("This will open N firms, U to U+N of 500. Go ahead?"; firms already opened this month cost nothing). Then write `YedaBase/Outreach/firms.json` from `get_investor` and `get_person`, one object per firm in this run: `[{"firm": "JJ Family Office", "domain": "jjfo.com", "decision_makers": ["John Johnson", "Dana Lee"]}]`.
2. Save the script below as `YedaBase/Outreach/match_connections.py` (standard library only, Python 3.8 or later).
3. Run `python match_connections.py Connections.csv firms.json matches.csv` with the paths in the client's folder. Show the summary it prints, then the matches.

`matches.csv` has one row per connection and firm: connection, company, position, url, matched_firm, matched_on ("is a named decision-maker" or "works at the firm"). A name that matches a decision-maker but lists another company is left out: blank beats a guess.

```python
"""Match your LinkedIn Connections export against the firms of a YedaBase Way In run.

Usage: python match_connections.py Connections.csv firms.json [matches.csv]
Standard library only. Runs on your machine; it reads two files and writes one.
"""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter

HEADER = "First Name"
SUFFIXES = {"the", "llc", "inc", "lp", "llp", "ltd", "limited", "corp", "corporation", "co", "company", "plc", "gmbh", "ag", "sa"}
DECISION_MAKER = "is a named decision-maker"
AT_FIRM = "works at the firm"


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def firm_key(s):
    return " ".join(w for w in norm(s).split() if w not in SUFFIXES)


def person_key(name):
    words = [w for w in norm((name or "").split(",")[0]).split() if len(w) > 1]  # "Smith, CFA" -> "Smith"
    return (words[0], words[-1]) if len(words) >= 2 else None


def domain_of(s):
    s = (s or "").strip().lower()
    s = s.split("@")[-1] if "@" in s else re.sub(r"^[a-z]+://", "", s).split("/")[0]
    return s[4:] if s.startswith("www.") else s


def same_company(company, firm, domain):
    ck, fk = firm_key(company), firm_key(firm)
    if not ck:
        return False
    if ck == fk or (domain and ck.replace(" ", "") == domain.split(".")[0]):
        return True
    short, long_ = sorted((ck, fk), key=len)
    return len(short.split()) >= 2 and long_.startswith(short + " ")


def read_connections(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        lines = f.read().splitlines(keepends=True)
    start = next((i for i, line in enumerate(lines) if line.lstrip("﻿").startswith(HEADER)), None)
    if start is None:
        sys.exit("No 'First Name' header found. Is this LinkedIn's Connections.csv?")
    return list(csv.DictReader(lines[start:]))  # LinkedIn puts "Notes:" lines above the header


def load_firms(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    firms = data.get("firms", []) if isinstance(data, dict) else data
    return [{
        "firm": (x.get("firm") or "").strip(),
        "domain": domain_of(x.get("domain")),
        "people": {k for k in (person_key(n) for n in x.get("decision_makers") or []) if k},
    } for x in firms if (x.get("firm") or "").strip()]


def match(connections, firms):
    rows = []
    for c in connections:
        name = " ".join(p for p in ((c.get("First Name") or "").strip(), (c.get("Last Name") or "").strip()) if p)
        company = (c.get("Company") or "").strip()
        email_domain = domain_of(c.get("Email Address")) if "@" in (c.get("Email Address") or "") else ""
        who = person_key(name)
        for f in firms:
            at_firm = same_company(company, f["firm"], f["domain"]) or (email_domain and email_domain == f["domain"])
            if who and who in f["people"] and (at_firm or not company):
                on = DECISION_MAKER
            elif at_firm:
                on = AT_FIRM
            else:
                continue
            rows.append({"connection": name, "company": company, "position": (c.get("Position") or "").strip(),
                         "url": (c.get("URL") or "").strip(), "matched_firm": f["firm"], "matched_on": on})
    return rows


def main(argv):
    if len(argv) < 3:
        sys.exit("Usage: python match_connections.py Connections.csv firms.json [matches.csv]")
    out = argv[3] if len(argv) > 3 else "matches.csv"
    connections, firms = read_connections(argv[1]), load_firms(argv[2])
    rows = match(connections, firms)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["connection", "company", "position", "url", "matched_firm", "matched_on"])
        w.writeheader()
        w.writerows(rows)
    kinds = Counter(r["matched_on"] for r in rows)
    print(f"Read {len(connections)} connections and {len(firms)} firms.")
    print(f"Matches: {len(rows)} across {len({r['matched_firm'] for r in rows})} firms. "
          f"Named decision-makers: {kinds[DECISION_MAKER]}. Work at the firm: {kinds[AT_FIRM]}.")
    for firm, n in Counter(r["matched_firm"] for r in rows).most_common():
        print(f"  {firm}: {n}")
    print(f"Wrote {out}.")


if __name__ == "__main__":
    main(sys.argv)
```

## Team
Nothing automatic. The firm note is shared, so a teammate running Way In on the same firm sees the paths already found and adds theirs. When the client's map is thin, one optional line: "No warm path from your side. A teammate running Way In on this firm adds theirs to the same note."

## Ending
"Want me to write the message for this path?" Hand the chosen path, connector and research note to Reach Out. Nothing is drafted here.

If a connector was ticked: "Want a reminder in three weeks to update <name>?" Only on yes does it become a Pipeline item.

## Rules
Max 10 firms per run. The agent never opens LinkedIn, reads a profile or a message there, or sends anything there; mutual connections come only from names the client types or their own Connections export, read on their side. Restricted countries get intro or form only. Never "you might know someone". The same connector is not proposed for an ask twice in one week (check the notes). A blank on a record field means "not stated", never "no". A cause in a record says what the firm gives to. Never state or infer anyone's religion from it.
