#!/usr/bin/env python3
"""Run the shortlist filters on the client's Match & Enrich copy (source "mine").

Matched rows use the YedaBase columns in the copy (prefixed "YB ") and
yb_module; unmatched rows use their own description, country, adv_* fields and
yb_fit_label. Filters are a JSON object with any of: modules (list), fit_labels
(list), countries (list), keywords (list, matched in description/YB columns),
min_adv_aum (number), require_dm (bool). Writes a ranked CSV; the rank is the
count of filters satisfied, with the overlap flag yb_match.

Usage:
  python filter_copy.py COPY.csv filters.json OUT.csv --desc-col Description --country-col Country
"""
import argparse, csv, json, re


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy"); ap.add_argument("filters"); ap.add_argument("out")
    ap.add_argument("--desc-col", default="Description"); ap.add_argument("--country-col", default="Country")
    a = ap.parse_args()
    f = json.load(open(a.filters))
    kws = [re.compile(re.escape(k), re.I) for k in f.get("keywords", [])]
    with open(a.copy, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        score, why = 0, []
        text = " ".join(str(v) for k, v in r.items() if k.startswith("YB ") or k == a.desc_col)
        if f.get("modules") and (r.get("yb_module") in f["modules"]):
            score += 1; why.append("module " + r["yb_module"])
        if f.get("fit_labels") and r.get("yb_fit_label") in f["fit_labels"]:
            score += 1; why.append("looks like " + r["yb_fit_label"])
        if f.get("countries") and (r.get(a.country_col) in f["countries"] or r.get("yb_country") in f["countries"]):
            score += 1; why.append("country")
        hits = [k.pattern for k in kws if k.search(text)]
        if hits:
            score += 1; why.append("keywords: " + ", ".join(hits[:3]))
        try:
            if f.get("min_adv_aum") and float(r.get("adv_aum_total_usd") or 0) >= float(f["min_adv_aum"]):
                score += 1; why.append("ADV AUM")
        except ValueError:
            pass
        if f.get("require_dm") and any(r.get(c) for c in r if "decision" in c.lower() or "contact name" in c.lower()):
            score += 1; why.append("has a decision-maker")
        if score:
            r["mine_score"] = score; r["mine_why"] = "; ".join(why); out.append(r)
    out.sort(key=lambda x: (-x["mine_score"], x.get("yb_match") != "yes"))
    fields = list(rows[0].keys()) + ["mine_score", "mine_why"]
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(out)
    print(json.dumps({"rows_considered": len(rows), "rows_returned": len(out), "also_in_yedabase": sum(1 for r in out if r.get("yb_match") == "yes")}))


if __name__ == "__main__":
    main()
