#!/usr/bin/env python3
"""Stage 5, fit label. Rules over the row's description, name and domain words.

Labels: family office, fund of funds, permanent capital, RIA / wealth manager,
VC / startup investor, service provider, unclear. Adds yb_fit_label and
yb_fit_confidence (strong / possible). Unmatched rows only unless --all.
Reads optional vocabulary.json (from get_resource "vocabulary") for extra terms.
Output is a count per label in fit-stats.json; the label is a word, never a score.

Usage:
  python fit_label.py COPY.csv OUT.csv --desc-col Description --name-col Name [--vocab vocabulary.json] [--all]
"""
import argparse, csv, json, re
from collections import Counter

RULES = {
    "family office": [r"\bfamily office\b", r"\bsingle[- ]family\b", r"\bmulti[- ]family office\b", r"\bprincipal(s)? of the family\b", r"\bfamily's capital\b", r"\bfamily wealth\b"],
    "fund of funds": [r"\bfund of funds\b", r"\bfund-of-funds\b", r"\bfof\b", r"\bemerging manager(s)?\b", r"\bmanager selection\b", r"\bprimaries\b", r"\bsecondaries\b"],
    "permanent capital": [r"\bpermanent capital\b", r"\bevergreen\b", r"\bholding company\b", r"\bholdco\b", r"\bprincipal investment(s)?\b", r"\bown balance sheet\b", r"\blong[- ]term hold\b"],
    "RIA / wealth manager": [r"\bregistered investment advis(e|o)r\b", r"\bria\b", r"\bwealth management\b", r"\bwealth manager\b", r"\bocio\b", r"\boutsourced cio\b", r"\bfinancial planning\b", r"\bprivate wealth\b"],
    "VC / startup investor": [r"\bventure capital\b", r"\bvc\b", r"\bseed\b", r"\bseries a\b", r"\bpre-seed\b", r"\bearly[- ]stage\b", r"\baccelerator\b", r"\bangel\b", r"\bstartups?\b"],
    "service provider": [r"\blaw firm\b", r"\battorneys?\b", r"\baccounting\b", r"\bconsult(ing|ancy)\b", r"\bplacement agent\b", r"\brecruit(ing|ment)\b", r"\bmarketing agency\b", r"\bsoftware\b", r"\bsaas\b", r"\bbank\b"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy"); ap.add_argument("out")
    ap.add_argument("--desc-col", default="Description"); ap.add_argument("--name-col", default="Name")
    ap.add_argument("--vocab", default=""); ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    rules = {k: [re.compile(p, re.I) for p in v] for k, v in RULES.items()}
    if a.vocab:
        try:
            extra = json.load(open(a.vocab)).get("fit_terms", {})
            for k, terms in extra.items():
                rules.setdefault(k, []).extend(re.compile(r"\b" + re.escape(t) + r"\b", re.I) for t in terms)
        except Exception:
            pass
    with open(a.copy, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    for c in ("yb_fit_label", "yb_fit_confidence"):
        if c not in fields:
            fields.append(c)
    counts = Counter()
    for r in rows:
        if not a.all and r.get("yb_match") == "yes":
            r.setdefault("yb_fit_label", ""); r.setdefault("yb_fit_confidence", ""); continue
        text = " ".join(str(r.get(c, "")) for c in (a.desc_col, a.name_col, "yb_domain"))
        hits = {k: sum(1 for p in v if p.search(text)) for k, v in rules.items()}
        hits = {k: n for k, n in hits.items() if n}
        if not hits:
            label, conf = "unclear", ""
        else:
            label = max(hits, key=hits.get)
            conf = "strong" if hits[label] >= 2 and len(hits) == 1 else "possible"
        r["yb_fit_label"], r["yb_fit_confidence"] = label, conf
        counts[label] += 1
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    json.dump(dict(counts), open("fit-stats.json", "w"), indent=2)
    print(json.dumps(dict(counts), indent=2))


if __name__ == "__main__":
    main()
