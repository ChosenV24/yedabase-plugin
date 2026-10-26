#!/usr/bin/env python3
"""Stage 5, SEC Form ADV bulk match. Local, whole file, seconds.

adv-cache-public.csv (get_resource "adv-cache"): crd, sec_number, legal_name,
brand_name, website_domain, city, state, country, registration_status,
aum_total_usd, aum_as_of, employees_total, client_types_summary,
private_funds_count, exempt_reporting, adv_filing_date

Match order: website_domain == yb_domain; else legal_name slug or brand_name slug
== yb_name_slug (only when the row has no domain, to avoid false joins).
Adds: adv_crd, adv_aum_total_usd, adv_aum_as_of, adv_employees_total,
adv_client_types_summary, adv_registration_status, adv_match_on, adv_source.
Fills only empty cells.

Usage:
  python adv_match.py COPY.csv ADV.csv OUT.csv --as-of 2026-Q3
"""
import argparse, csv, json, re, sys, unicodedata

STOP = {"the", "llc", "inc", "ltd", "limited", "lp", "llp", "plc", "co", "corp", "corporation",
        "company", "group", "holdings", "capital", "partners", "management", "advisors", "advisers",
        "family", "office", "offices", "investments", "investment", "ventures", "gmbh", "ag", "sa", "bv"}


def slug(v):
    v = unicodedata.normalize("NFKD", v or "").encode("ascii", "ignore").decode()
    v = re.sub(r"[^a-z0-9 ]+", " ", v.lower())
    return "-".join(w for w in v.split() if w not in STOP)


ADD = {"crd": "adv_crd", "aum_total_usd": "adv_aum_total_usd", "aum_as_of": "adv_aum_as_of",
       "employees_total": "adv_employees_total", "client_types_summary": "adv_client_types_summary",
       "registration_status": "adv_registration_status"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy"); ap.add_argument("adv"); ap.add_argument("out"); ap.add_argument("--as-of", required=True)
    a = ap.parse_args()
    by_dom, by_name = {}, {}
    with open(a.adv, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r.get("website_domain"):
                by_dom.setdefault(r["website_domain"].lower(), r)
            for col in ("legal_name", "brand_name"):
                s = slug(r.get(col, ""))
                if s:
                    by_name.setdefault(s, r)
    with open(a.copy, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    for c in list(ADD.values()) + ["adv_match_on", "adv_source"]:
        if c not in fields:
            fields.append(c)
    n_dom = n_name = 0
    for r in rows:
        hit, on = None, ""
        if r.get("yb_domain") and r["yb_domain"] in by_dom:
            hit, on = by_dom[r["yb_domain"]], "domain"; n_dom += 1
        elif not r.get("yb_domain") and r.get("yb_name_slug") in by_name:
            hit, on = by_name[r["yb_name_slug"]], "name"; n_name += 1
        if hit:
            for src, dst in ADD.items():
                if not r.get(dst) and hit.get(src):
                    r[dst] = hit[src]
            r["adv_match_on"] = on; r["adv_source"] = f"SEC ADV via YedaBase, as of {a.as_of}"
        for c in fields:
            r.setdefault(c, "")
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    stats = {"rows": len(rows), "adv_matched": n_dom + n_name, "by_domain": n_dom, "by_name": n_name}
    print(json.dumps(stats, indent=2)); json.dump(stats, open("adv-stats.json", "w"), indent=2)


if __name__ == "__main__":
    main()
