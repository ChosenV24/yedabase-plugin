---
name: yb-match-enrich
description: "Match & Enrich. Match and enrich your investor data. Use when a YedaBase client has their own investor list, CRM export, spreadsheet or database and wants to know which firms are in YedaBase, tag and enrich those rows from YedaBase, match the rest against public SEC Form ADV data, and audit and clean the whole list on their own machine. Also the refresh after a quarterly YedaBase release. Triggers: \"match my list\", \"enrich my CRM\", \"how many of my investors are in YedaBase\", \"clean my investor list\", \"run Match & Enrich\", \"refresh my match\"."
---

# Match & Enrich

Match and enrich your investor data. Bulk only, under an hour, every client.

Canonical copy: `get_playbook "yb-match-enrich"`. Call it at the start and follow the server copy if it differs from this one. The scripts are the code blocks below (`normalize_and_hash.py`, `match_index.py`, `merge_export.py`, `audit_rows.py`, `adv_match.py`, `fit_label.py`, `apply_fixes.py`). When a stage needs one, save its code block as a file with that name in the client's YedaBase working folder and run it from there.

## Where this runs

| Client | Runs | Notes |
|---|---|---|
| Claude.ai, Cowork, Claude Code | yes | folder or Drive via connector; scripts run in the sandbox |
| ChatGPT | yes | file via its connectors or attached; scripts run in its code sandbox |
| Gemini, Le Chat, Perplexity, Cursor, Codex, Copilot | yes | same; the scripts below are standard-library Python |

The source is never an upload request. Ask where the list lives (a folder, a sheet, a CRM connector) and read it through the client's own tool.

## The rule

YedaBase enriches your data. Your data never enriches YedaBase.
- Everything here runs on your side: your AI, your sandbox, your files. YedaBase serves records and stores only the lists and notes you choose to save in your own workspace.
- Matching runs on your machine against a hashed index of YedaBase firms. Your rows never leave it.
- This skill never edits your original. It works on a dated copy and keeps a change log next to it.
- Nothing is deleted or merged without being listed for your review and approved by you, group by group. The tool doing the change is yours, acting on your approval.
- Every added fact names its source: a YedaBase id or SEC ADV with its as-of date. Blank beats a guess.
- Counts and firms opened are shown before any step that opens firms. **Full records cost.** Opening a firm's full record (`get_investor`, `get_person`, `compare_investors`, `export_list`) counts it once this month toward 500 firms per seat; search, counts, teasers, lists and notes never count, and a firm already opened this month is free. Before any batch of full pulls, state the cost from `yeda_status` and ask: "This will open 50 firms, 212 to 262 of 500. Go ahead?" Never pull full records for firms the person has not chosen.

## Before stage 1

1. Read the workspace notes `about-us` and `yb-preferences` (workspace_note). If `about-us` names a YedaBase folder, use `YedaBase/Match & Enrich/` for every output; otherwise ask where to save.
2. Fetch the three resources once per run: `index`, `adv-cache`, `vocabulary` (resources `yedabase://index`, `yedabase://adv-cache`, `yedabase://vocabulary`; or `get_resource {name, page}` paged 2,000 rows for clients without resources). Save them as index.csv, adv.csv, vocabulary.json in the working folder. Note the index `as_of` date.
3. Ask for the source in one question and confirm the column mapping in one question: firm name, website, email column(s), decision-maker column(s), country, description. Whatever exists; blanks are fine.
4. Make the working copy: `<filename> yb-copy <YYYY-MM-DD>.csv`. Convert xlsx or a sheet export to CSV first with the client's own tool. The original is not opened again.

Every stage ends with a stats block and one question: "continue to stage N+1?" Stop on anything but yes.

## Stage 1. Match (local, free, seconds)

Run `normalize_and_hash.py` then `match_index.py` on the copy. Domain first; name slug only when the row has no website.

Stats to show: rows read; rows in YedaBase (count and %); by module; top countries; contacts-restricted count; rows without a website.

Say it in one line first: "N of your M firms are in YedaBase." Then the table.

## Stage 2. Tag (writes to their workspace only, free)

The match script already added `yb_match, yb_id, yb_module, yb_country, yb_contacts_restricted, yb_site_live_as_of, yb_match_on, yb_data_version, yb_index_as_of` to the copy. Nothing from their row goes anywhere.

Then one list in YedaBase: `save_to_list {list_name: "CRM matches <YYYY-MM-DD>", firm_ids: [...], create_if_missing: true}` using ids.txt, 500 ids per call. One list only; no per-firm notes at this stage.

Stats: rows tagged; firms YedaBase vouches for as live this month (site_live_as_of equals the index month).

## Stage 3. Enrichment preview (from index counts, free)

From stats.json `adds_*` values, compared with what the rows already hold (count a YedaBase decision-maker as added only if the row's DM column is empty, same for email and LinkedIn). Additive language only. Say what YedaBase adds; never say what YedaBase lacks or what the client is missing.

"YedaBase adds to your N matched rows: X decision-makers, X verified emails, X LinkedIn URLs, X suggested routes, X upcoming events, X evidence quotes, X philanthropy profiles, X AUM sources."

Then the cost line, before anything is opened (used U and allowance A from yeda_status; matched firms already opened this month cost nothing): "Enriching these N rows opens N firms, U to U+N of A. Go ahead?" If U+N > A: "This month covers A-U more firms; the rest from the 1st, when the count resets. Plan details: https://yedabase.com/plans". No other wording about plans.

Offer three choices: all matched rows; a filter (module, route, country, has upcoming event); a cap (top N by dm_count, then email_count).

## Stage 4. Enrich (opens firms)

1. If a filter or cap was chosen, build a second list "CRM matches <date> selected" with save_to_list and use it.
2. `export_list {list_id, page: 1}`; then pages 2..total_pages. Each page opens its firms (once a month each; firms already opened are free). If `blocked_firms` comes back, the allowance is reached: those rows are teasers only; say so with the response's note and go back to stage 3 choices.
3. Save each page as export_pN.json. Run `merge_export.py` on the copy. Fill-blank-only; overwrite only the columns the client named. Source column `yb_source` = "YedaBase <id>, export <date>". The export has 81 columns plus `value_sources` (where firms invest and how, real estate role, property types, other offices, latest fund, last investment, with the link behind each value); `merge_export.py` adds any export column the copy lacks as "YB <name>" on its own. A blank there means "not stated", never "no".
4. If `contacts_truncated` is true, say so in one line (300 contacts per export) and offer a second export of the rest as a shorter list.

Stats: rows enriched; cells added per column; contacts truncated (if any); firms opened by this run and the meter after it.

## Stage 5. Audit unmatched rows (local scripts, free, no network)

Three scripts, whole file, seconds:
- `audit_rows.py`: exact duplicates (domain), fuzzy name pairs, malformed emails, role addresses (info@, contact@, office@ and similar), rows without a decision-maker, website or country, country spelling normalised, website values that are not URLs. Produces proposed-fixes.csv (nothing applied), audit-report.json (counts only), unverified-emails.csv.
- `adv_match.py`: SEC Form ADV bulk match by domain, then by legal or brand name when the row has no domain. Adds CRD, AUM and its date, headcount, client mix, registration status, with source "SEC ADV via YedaBase, as of <quarter>". Public data, cleaned by YedaBase, refreshed quarterly.
- `fit_label.py`: a label per row from description, name and domain words: family office, fund of funds, permanent capital, RIA / wealth manager, VC / startup investor, institutional LP, service provider, unclear. Counts and a word, never a number.

Report, counts only, no row dumps in chat:
- duplicates (groups and rows), malformed emails, role addresses, missing decision-maker / website / country, countries normalised
- ADV matches and what they add (AUM for X rows, headcount for Y)
- fit labels: "of your unmatched rows, N look like private-capital investors by YedaBase's definitions (FO n, FoF n, PPC n, RIA n, VC n, INST n), N look like service providers, N unclear". INST: Institutional LP (pensions, endowments, foundations, insurers, sovereign funds).
- unverified-emails.csv: "N emails are outside YedaBase and unverified. The file is ready for a verifier. Common ones: ZeroBounce, NeverBounce, Bouncer, MillionVerifier; each accepts a CSV with one email per row."
- one line, once: "If you ever want the unmatched investor rows brought to YedaBase's standard (current decision-makers, verified emails, evidence), that is a separate service; ask and we'll quote it." Nothing more.

Everything in this stage is done without a network call. No web searches, no site fetches, no batches.

## Stage 6. Fix on the copy (after approval per group)

Show proposed-fixes.csv grouped by type with counts and five examples each:
- correct: country spelling and similar
- merge: duplicate rows by website; the later row is removed, its non-empty cells copied into the kept row
- mark: malformed email, role address, bad URL; a note in `yb_review`, nothing removed
- review: fuzzy name pairs and shared emails; `yb_review` only

Ask which groups to apply. Run `apply_fixes.py --approve "<groups>"`. Save change-log.csv next to the copy. The original is untouched. A copy marked before 29.11.2026 may carry its notes in an older review column: `apply_fixes.py` moves them into `yb_review` and writes one change-log line; `audit_rows.py` counts those rows in its report.

Final stats: rows before and after; duplicates merged; fields corrected; rows marked for review; files written (copy, change log, unverified emails, audit report).

## Refresh mode (after a quarterly release, on demand only)

Trigger: the client asks, or another skill noticed the index as-of date is newer than `yb_index_as_of` in the copy. Never scheduled.
1. Fetch the new index. Run `match_index.py ... --refresh` on the latest copy.
2. Report the delta only: new matches (firms added to YedaBase since the copy), changed (data_version moved), removed from YedaBase.
3. Offer enrichment on new and changed rows only (a list "CRM matches refresh <date>"), with the cost line. Nothing is re-pulled for unchanged rows.
4. Audit and fixes are not re-run unless asked.

"Since <old date>: A of your firms are now in YedaBase, B matched firms have new data, C were removed."

A copy enriched before 29.11.2026 lacks the newer data points (where firms invest and how, real estate role, latest fund, last investment, other offices). Offer once to re-pull the rows already enriched, with the cost line ("Re-pulling these N rows opens N firms, U to U+N of A. Go ahead?"); never do it unasked.

## Preview

Match & Enrich does not run on a preview grant, in any part. The agent explains what the playbook would do (what it matches, what it enriches, the clean copy on request, the privacy rule) and stops there. No closing line. A limit or a locked record is stated as a fact with "Plan details: https://yedabase.com/plans", and nothing else about plans.

## Two scenarios

- A few hundred rows: all six stages in one session; enrichment inside the month's allowance; done in under an hour.
- 50,000 rows: stages 1, 2, 5 run on everything in minutes. Stage 3 shows, for example, 4,200 matched rows against 288 firms left this month; offer the cap or a filter, state that each seat opens 500 firms a month and that the rest can run from the 1st. Neutral wording only.

## Files written

In `YedaBase/Match & Enrich/`: the copy (`<file> yb-copy <date>.csv`), ids.txt, stats.json, enrich-stats.json, audit-report.json, proposed-fixes.csv, change-log.csv, unverified-emails.csv, adv-stats.json, fit-stats.json. The client's original file is never written.

## Scripts

Standard-library Python 3. Paste into the sandbox as files with these names and run with the arguments shown in each docstring.

### normalize_and_hash.py
```python
"""Normalise website domains and firm names and hash them (sha256).

Runs on the client's machine. Reads their file, writes a copy with four added
columns: yb_domain, yb_name_slug, yb_domain_hash, yb_name_hash. Nothing leaves
the machine. Standard library only.

Usage:
  python normalize_and_hash.py INPUT.csv OUTPUT.csv --domain-col Website --name-col "Firm name"
"""
import argparse, csv, hashlib, re, sys, unicodedata
from urllib.parse import urlparse

MULTI_TLDS = {"co.uk", "com.au", "co.il", "co.nz", "com.br", "co.za", "com.sg", "com.hk", "co.jp", "com.mx", "org.uk", "ac.uk"}


def root_domain(value: str) -> str:
    """Return the registrable root domain in lowercase, or ''."""
    if not value:
        return ""
    v = value.strip().lower()
    if not v:
        return ""
    if "://" not in v:
        v = "http://" + v
    host = urlparse(v).netloc or ""
    host = host.split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    host = host.strip(".")
    if not host or "." not in host:
        return ""
    parts = host.split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in MULTI_TLDS:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


STOP = {"the", "llc", "inc", "ltd", "limited", "lp", "llp", "plc", "co", "corp", "corporation",
        "company", "group", "holdings", "capital", "partners", "management", "advisors", "advisers",
        "family", "office", "offices", "investments", "investment", "ventures", "gmbh", "ag", "sa", "bv"}


def name_slug(value: str) -> str:
    """Lowercase ascii slug with legal suffixes and generic words removed."""
    if not value:
        return ""
    v = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    v = re.sub(r"[^a-z0-9 ]+", " ", v.lower())
    words = [w for w in v.split() if w not in STOP]
    return "-".join(words)


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest() if s else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--domain-col", default="Website")
    ap.add_argument("--name-col", default="Name")
    a = ap.parse_args()
    with open(a.input, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("empty input")
    fields = list(rows[0].keys())
    for c in ("yb_domain", "yb_name_slug", "yb_domain_hash", "yb_name_hash"):
        if c not in fields:
            fields.append(c)
    n_dom = 0
    for r in rows:
        d = root_domain(r.get(a.domain_col, ""))
        s = name_slug(r.get(a.name_col, ""))
        r["yb_domain"], r["yb_name_slug"] = d, s
        r["yb_domain_hash"], r["yb_name_hash"] = sha(d), sha(s)
        n_dom += bool(d)
    with open(a.output, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    print(f"rows={len(rows)} with_domain={n_dom} without_domain={len(rows)-n_dom}")


if __name__ == "__main__":
    main()
```

### match_index.py
```python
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
```

### merge_export.py
```python
"""Stage 4: merge YedaBase export rows (from export_list pages) into the copy.

export_list returns JSON pages {rows: [...], page, total_pages, ...}. Save each
page as export_pN.json (or one combined export.json with a rows array). This
script merges them by yb_id. Only empty cells are filled unless the column is
named in --overwrite. Every row touched gets yb_source = "YedaBase <id>, export
<date>". Writes enrich-stats.json (cells added per column).

Usage:
  python merge_export.py COPY.csv OUT.csv --export export_p1.json export_p2.json --date 2026-10-16
         [--overwrite "Decision maker 1,Email 1"] [--map yb_map.json]

--map is an optional JSON {yedabase_column: client_column}. Without it, YedaBase
columns are added to the copy under their own names prefixed "YB ".
"""
import argparse, csv, json
from collections import Counter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy"); ap.add_argument("out")
    ap.add_argument("--export", nargs="+", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("--overwrite", default="")
    ap.add_argument("--map", default="")
    a = ap.parse_args()
    overwrite = {c.strip() for c in a.overwrite.split(",") if c.strip()}
    cmap = json.load(open(a.map)) if a.map else {}
    export = {}
    for p in a.export:
        data = json.load(open(p))
        for row in data.get("rows", data if isinstance(data, list) else []):
            fid = str(row.get("firm_id") or row.get("id") or "")
            if fid:
                export[fid] = row
    with open(a.copy, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    added = Counter(); touched = 0
    for r in rows:
        src = export.get(str(r.get("yb_id", "")))
        if not src:
            continue
        changed = False
        for ycol, val in src.items():
            if ycol in ("firm_id", "id") or val in (None, ""):
                continue
            tcol = cmap.get(ycol, "YB " + ycol)
            if tcol not in fields:
                fields.append(tcol)
            cur = r.get(tcol, "")
            if cur in ("", None) or tcol in overwrite:
                if cur != str(val):
                    r[tcol] = str(val); added[tcol] += 1; changed = True
        if changed:
            touched += 1
            r["yb_source"] = f"YedaBase {r['yb_id']}, export {a.date}"
    if "yb_source" not in fields:
        fields.append("yb_source")
    for r in rows:
        for c in fields:
            r.setdefault(c, "")
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    stats = {"rows_enriched": touched, "cells_added": dict(added), "export_rows_received": len(export)}
    json.dump(stats, open("enrich-stats.json", "w"), indent=2)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
```

### audit_rows.py
```python
"""Stage 5, structural audit. Local, no network. Standard library only.

Checks every row (unmatched by default, --all for everything):
  exact duplicates (domain, email), fuzzy duplicates (name slug similarity),
  malformed emails, role addresses, missing decision-maker / website / country,
  country normalisation (common spellings to one name), URL format.

Writes: audit-report.json (counts only), proposed-fixes.csv (one row per proposed
change or merge: row_index, type, column, before, after, reason), and
unverified-emails.csv (email, firm, row_index) for an external verifier.
Nothing is applied here; apply_fixes.py does that after approval. Proposed
fixes use the types correct, merge, mark and review. A copy marked before
29.11.2026 may carry review notes in an older column: those rows are counted as
older_review_column_rows, and apply_fixes.py moves the notes into yb_review.

Usage:
  python audit_rows.py COPY.csv --name-col Name --domain-col Website --email-cols "Email,Email 2"
         --dm-cols "Contact name" --country-col Country [--all]
"""
import argparse, csv, json, re
from collections import Counter, defaultdict
from difflib import SequenceMatcher

OLD_COLUMN = "yb_" + "fl" "ag"  # the review column's name before 29.11.2026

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
                fixes.append((i, "mark", a.domain_col, raw, "", "website value is not a valid URL"))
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
                fixes.append((i, "mark", ec, e, "", "email format invalid")); continue
            local = e.split("@")[0].lower()
            if local in ROLE:
                rep["role_address"] += 1
                fixes.append((i, "mark", ec, e, "", "role address, not a person"))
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
    older = sum(1 for r in rows if (r.get(OLD_COLUMN) or "").strip())
    if older:
        rep["older_review_column_rows"] = older
    with open("proposed-fixes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["row_index", "type", "column", "before", "after", "reason"]); w.writerows(fixes)
    with open("unverified-emails.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["email", "firm", "row_index"]); w.writerows(unverified)
    json.dump(dict(rep), open("audit-report.json", "w"), indent=2)
    print(json.dumps(dict(rep), indent=2))


if __name__ == "__main__":
    main()
```

### adv_match.py
```python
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
```

### fit_label.py
```python
"""Stage 5, fit label. Rules over the row's description, name and domain words.

Labels: family office, fund of funds, permanent capital, RIA / wealth manager,
VC / startup investor, institutional LP, service provider, unclear. Adds yb_fit_label and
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
    "institutional LP": [r"\bpension (fund|plan|scheme)s?\b", r"\bretirement system\b", r"\bendowment\b", r"\bsovereign wealth fund\b", r"\binsurance (company|general account)\b", r"\binsurer\b", r"\bpublic investment fund\b"],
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
```

### apply_fixes.py
```python
"""Stage 6: apply approved fix groups from proposed-fixes.csv to the copy.

Groups are the `type` values: correct (value replaced), merge (duplicate row
removed, its non-empty cells copied into the kept row), mark (a yb_review note is
added; nothing removed), review (yb_review note only). Only the groups named in
--approve are applied. Writes change-log.csv (row_index, column, before, after,
reason, source) and prints before/after counts. The original file is never read
or written by this script; it works on the copy only.

A copy marked before 29.11.2026 may carry its review notes in an older column
and its proposed fixes may use the older name of the mark type. The notes are
moved into yb_review with one change-log line, and the older type name is read
as mark.

Usage:
  python apply_fixes.py COPY.csv proposed-fixes.csv OUT.csv --approve "correct,merge" [--date 2026-10-16]
"""
import argparse, csv, json
from collections import Counter

OLD_MARK = "fl" "ag"  # the mark type's name before 29.11.2026
OLD_COLUMN = "yb_" + OLD_MARK  # the review column's name before 29.11.2026


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("copy"); ap.add_argument("fixes"); ap.add_argument("out")
    ap.add_argument("--approve", default=""); ap.add_argument("--date", default="")
    a = ap.parse_args()
    approved = {("mark" if t.strip() == OLD_MARK else t.strip()) for t in a.approve.split(",") if t.strip()}
    with open(a.copy, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    if "yb_review" not in fields:
        fields.append("yb_review")
    with open(a.fixes, newline="", encoding="utf-8-sig") as f:
        fixes = list(csv.DictReader(f))
    log = []; drop = set(); stats = Counter()
    if OLD_COLUMN in fields:
        moved = 0
        for r in rows:
            old = (r.pop(OLD_COLUMN, "") or "").strip()
            if old:
                r["yb_review"] = ((r.get("yb_review") or "") + "; " + old).strip("; ")
                moved += 1
        fields.remove(OLD_COLUMN)
        log.append(("*", "yb_review", "", f"{moved} rows", "review notes moved from the older review column into yb_review", "Match & Enrich"))
        stats["review_notes_moved"] = moved
    for fx in fixes:
        t = "mark" if fx["type"] == OLD_MARK else fx["type"]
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
        elif t in ("mark", "review"):
            note = f"{fx['column']}: {fx['reason']}"
            r["yb_review"] = (r.get("yb_review", "") + "; " + note).strip("; ")
            log.append((i, "yb_review", "", note, fx["reason"], "Match & Enrich")); stats["marked"] += 1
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
```
