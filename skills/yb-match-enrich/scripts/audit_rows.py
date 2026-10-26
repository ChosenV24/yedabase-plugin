#!/usr/bin/env python3
"""Stage 5, structural audit. Local, no network. Standard library only.

Checks every row (unmatched by default, --all for everything):
  exact duplicates (domain, email), fuzzy duplicates (name slug similarity),
  malformed emails, role addresses, missing decision-maker / website / country,
  country normalisation (common spellings to one name), URL format.

Writes: audit-report.json (counts only), proposed-fixes.csv (one row per proposed
change or merge: row_index, type, column, before, after, reason), and
unverified-emails.csv (email, firm, row_index) for an external verifier.
Nothing is applied here; apply_fixes.py does that after approval.

Usage:
  python audit_rows.py COPY.csv --name-col Name --domain-col Website --email-cols "Email,Email 2"
         --dm-cols "Contact name" --country-col Country [--all]
"""
import argparse, csv, json, re
from collections import Counter, defaultdict
from difflib import SequenceMatcher

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
ROLE = {"info", "contact", "office", "admin", "hello", "enquiries", "inquiries", "support", "sales",
        "team", "mail", "press", "media", "investor", "ir", "careers", "jobs", "general", "reception"}
COUNTRY = {"usa": "United States", "us": "United States", "u.s.": "United States", "u.s.a.": "United States",
           "united states of america": "United States", "america": "United States", "uk": "United Kingdom",
           "u.k.": "United Kingdom", "great britain": "United Kingdom", "england": "United Kingdom",
           "uae": "United Arab Emirates", "hk": "Hong Kong", "ch": "Switzerland", "de": "Germany",
           "deutschland": "Germany", "fr": "France", "il": "Israel", "ca": "Canada", "au": "Australia",
           "sg": "Singapore", "nl": "Netherlands", "holland": "Netherlands", "es": "Spain", "it": "Italy"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy")
    ap.add_argument("--name-col", default="Name"); ap.add_argument("--domain-col", default="Website")
    ap.add_argument("--email-cols", default="Email"); ap.add_argument("--dm-cols", default="")
    ap.add_argument("--country-col", default="Country"); ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    email_cols = [c.strip() for c in a.email_cols.split(",") if c.strip()]
    dm_cols = [c.strip() for c in a.dm_cols.split(",") if c.strip()]
    with open(a.copy, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    scope = [(i, r) for i, r in enumerate(rows) if a.all or r.get("yb_match") != "yes"]
    rep = Counter(); fixes = []; unverified = []
    seen_dom = defaultdict(list); seen_mail = defaultdict(list); slugs = []
    for i, r in scope:
        d = r.get("yb_domain", ""); name = r.get(a.name_col, "")
        if d:
            seen_dom[d].append(i)
        else:
            rep["missing_website"] += 1
            raw = r.get(a.domain_col, "")
            if raw.strip():
                rep["bad_url_format"] += 1
                fixes.append((i, "flag", a.domain_col, raw, "", "website value is not a valid URL"))
        if not any(r.get(c, "").strip() for c in dm_cols) if dm_cols else False:
            rep["missing_decision_maker"] += 1
        c = r.get(a.country_col, "").strip()
        if not c:
            rep["missing_country"] += 1
        elif c.lower() in COUNTRY and COUNTRY[c.lower()] != c:
            rep["country_normalised"] += 1
            fixes.append((i, "correct", a.country_col, c, COUNTRY[c.lower()], "country spelling normalised"))
        for ec in email_cols:
            e = r.get(ec, "").strip()
            if not e:
                continue
            if not EMAIL_RE.match(e):
                rep["malformed_email"] += 1
                fixes.append((i, "flag", ec, e, "", "email format invalid")); continue
            local = e.split("@")[0].lower()
            if local in ROLE:
                rep["role_address"] += 1
                fixes.append((i, "flag", ec, e, "", "role address, not a person"))
            seen_mail[e.lower()].append(i)
            unverified.append((e, name, i))
        if r.get("yb_name_slug"):
            slugs.append((i, r["yb_name_slug"]))
    for d, idx in seen_dom.items():
        if len(idx) > 1:
            rep["duplicate_domain_groups"] += 1; rep["duplicate_domain_rows"] += len(idx) - 1
            for j in idx[1:]:
                fixes.append((j, "merge", a.domain_col, d, f"row {idx[0]}", "same website as an earlier row"))
    for e, idx in seen_mail.items():
        if len(idx) > 1:
            rep["duplicate_email_groups"] += 1
            for j in idx[1:]:
                fixes.append((j, "review", "email", e, f"row {idx[0]}", "same email as an earlier row; review before merging"))
    # fuzzy name duplicates, only among rows without a shared domain decision already
    slugs.sort(key=lambda x: x[1]); fuzzy = 0
    for k in range(1, len(slugs)):
        (i1, s1), (i2, s2) = slugs[k - 1], slugs[k]
        if s1 and s2 and s1 != s2 and SequenceMatcher(None, s1, s2).ratio() >= 0.92:
            fuzzy += 1
            fixes.append((i2, "review", a.name_col, rows[i2].get(a.name_col, ""), f"row {i1}: {rows[i1].get(a.name_col, '')}", "names nearly identical, review"))
    rep["fuzzy_name_pairs"] = fuzzy
    rep["rows_in_scope"] = len(scope); rep["emails_unverified"] = len(unverified)
    with open("proposed-fixes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["row_index", "type", "column", "before", "after", "reason"]); w.writerows(fixes)
    with open("unverified-emails.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["email", "firm", "row_index"]); w.writerows(unverified)
    json.dump(dict(rep), open("audit-report.json", "w"), indent=2)
    print(json.dumps(dict(rep), indent=2))


if __name__ == "__main__":
    main()
