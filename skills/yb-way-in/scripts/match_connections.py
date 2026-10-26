#!/usr/bin/env python3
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
