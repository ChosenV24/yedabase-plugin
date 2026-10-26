#!/usr/bin/env python3
"""Match the hashed copy against the YedaBase index (stages 1 and 2, and refresh).

Index columns (from get_resource "index" or the yedabase://index resource):
  domain_hash, name_hash, firm_id, module, country, contacts_restricted,
  site_live_as_of, dm_count, email_count, linkedin_count, has_route,
  has_upcoming_event, has_evidence, has_philanthropy, has_aum_source, data_version

Adds to the copy: yb_match (yes/no), yb_id, yb_module, yb_country,
yb_contacts_restricted, yb_site_live_as_of, yb_match_on (domain/name),
yb_data_version, yb_index_as_of. Writes ids.txt (for save_to_list, 500 per line
group) and stats.json. In --refresh mode compares with the previous
yb_data_version and reports the delta instead of re-tagging everything.

Usage:
  python match_index.py COPY.csv INDEX.csv OUT.csv --index-as-of 2026-10-05 [--refresh]
"""
import argparse, csv, json, sys
from collections import Counter

TAG_COLS = ["yb_match", "yb_id", "yb_module", "yb_country", "yb_contacts_restricted",
            "yb_site_live_as_of", "yb_match_on", "yb_data_version", "yb_index_as_of"]
COUNT_COLS = ["dm_count", "email_count", "linkedin_count", "has_route", "has_upcoming_event",
              "has_evidence", "has_philanthropy", "has_aum_source"]


def load_index(path):
    by_dom, by_name = {}, {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r.get("domain_hash"):
                by_dom.setdefault(r["domain_hash"], r)
            if r.get("name_hash"):
                by_name.setdefault(r["name_hash"], r)
    return by_dom, by_name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy"); ap.add_argument("index"); ap.add_argument("out")
    ap.add_argument("--index-as-of", required=True)
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    by_dom, by_name = load_index(a.index)
    with open(a.copy, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    for c in TAG_COLS:
        if c not in fields:
            fields.append(c)
    stats = Counter(); by_module = Counter(); by_country = Counter()
    delta = {"new_matches": [], "changed": [], "removed": []}
    ids = []
    for r in rows:
        hit, on = None, ""
        if r.get("yb_domain_hash") and r["yb_domain_hash"] in by_dom:
            hit, on = by_dom[r["yb_domain_hash"]], "domain"
        elif not r.get("yb_domain") and r.get("yb_name_hash") in by_name:
            hit, on = by_name[r["yb_name_hash"]], "name"
        prev_match, prev_version = r.get("yb_match"), r.get("yb_data_version")
        if hit:
            if a.refresh and prev_match == "yes" and prev_version and prev_version != hit.get("data_version"):
                delta["changed"].append(hit["firm_id"])
            if a.refresh and prev_match != "yes":
                delta["new_matches"].append(hit["firm_id"])
            r.update({"yb_match": "yes", "yb_id": hit["firm_id"], "yb_module": hit.get("module", ""),
                      "yb_country": hit.get("country", ""), "yb_contacts_restricted": hit.get("contacts_restricted", ""),
                      "yb_site_live_as_of": hit.get("site_live_as_of", ""), "yb_match_on": on,
                      "yb_data_version": hit.get("data_version", ""), "yb_index_as_of": a.index_as_of})
            ids.append(hit["firm_id"]); stats["matched"] += 1
            by_module[hit.get("module", "")] += 1; by_country[hit.get("country", "")] += 1
            if str(hit.get("contacts_restricted", "")).lower() in ("true", "1", "yes"):
                stats["contacts_restricted"] += 1
            if hit.get("site_live_as_of") == a.index_as_of[:7]:
                stats["vouched_live_this_month"] += 1
            for c in COUNT_COLS:
                v = hit.get(c, "0")
                stats["adds_" + c] += int(v) if v.isdigit() else int(str(v).lower() in ("true", "yes"))
        else:
            if a.refresh and prev_match == "yes":
                delta["removed"].append(r.get("yb_id", ""))
            r.update({"yb_match": "no", "yb_match_on": "", "yb_index_as_of": a.index_as_of})
            stats["unmatched"] += 1
        if not r.get("yb_domain"):
            stats["no_website"] += 1
    stats["rows"] = len(rows)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    with open("ids.txt", "w") as f:
        for i in range(0, len(ids), 500):
            f.write(",".join(ids[i:i + 500]) + "\n")
    out = {"stats": dict(stats), "by_module": dict(by_module), "by_country": dict(by_country.most_common(15)),
           "matched_pct": round(100 * stats["matched"] / max(1, len(rows)), 1)}
    if a.refresh:
        out["delta"] = {k: len(v) for k, v in delta.items()}
        out["delta_ids"] = delta
    with open("stats.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({k: v for k, v in out.items() if k != "delta_ids"}, indent=2))


if __name__ == "__main__":
    main()
