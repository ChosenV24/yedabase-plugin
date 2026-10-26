---
name: yb-shortlist
description: "Investor Shortlist. Find the investors for this deal. Use when a YedaBase client wants a ranked list of family offices, VCs, funds of funds, permanent-capital vehicles or RIAs for a specific raise, fund, deal or offering, from a pasted paragraph, a deck, a memo, a brief or a form export, or from their About us note. Triggers: \"find investors for\", \"who should I pitch\", \"shortlist\", \"LPs for my fund\", \"family offices for this deal\". Default source is YedaBase; can also run the same filters on the client's own Match & Enrich copy."
---

# Investor Shortlist

Find the investors for this deal.

Canonical copy: `get_playbook "yb-shortlist"`. Call it at the start and follow the server copy if it differs from this one. The script below is also bundled in this skill's `scripts/` folder (`filter_copy.py`), identical to the code block; copy it to the client's YedaBase folder or run by path instead of pasting.

## Where this runs

| Client | Runs | Notes |
|---|---|---|
| Claude.ai, Cowork, Claude Code, ChatGPT | yes | decks and PDFs read natively |
| Gemini, Le Chat, Perplexity, Cursor, Codex, Copilot | yes | paste the text if the file cannot be read |

## The rule

YedaBase enriches your data. Your data never enriches YedaBase. The "mine" source runs on your machine on your Match & Enrich copy; nothing from it is sent anywhere. Every "why" quotes record evidence. No firm is ever invented. Blank beats a guess.

## Inputs

The document or text; `about-us` (workspace_note) if saved; stated constraints (geo, ticket, capital type, exclude firms already in a list). Read `yb-preferences` for tone and detail level.

## Steps

1. Deal profile. Extract: what it is, stage, sector, geography, ticket, capital type wanted (equity, LP commitment, co-invest, debt, acquisition), who they've already talked to if the document says. Show it in six lines. One confirmation.
2. Filters. Map to the YedaBase vocabulary (`vocabulary` resource or `list_fields`): modules to search (FO, VC, FoF, PPC, RIA), domain tags, stage, geo, check-size band. Show the filter set. One confirmation.
3. Search, three passes with `search_investors`: strict; relaxed (drop the weakest filter); adjacent (neighbouring tags). Cap total hits at 150. Exclude firms already in a list the client named (`get_list`).
4. Score 1 to 5 from what the search result returns (tags, stage, geo, check size, evidence snippet, counts if present). No record opens yet. Every score has a one-line reason.
5. Open the top 30 with `get_investor`. Build the ranked table.
6. Save: `save_to_list {list_name: "Shortlist · <deal> · <date>", firm_ids: top 30}`; `add_note` on each: `[YB] shortlist | <date> | status=shortlisted | next=research or way-in | due= | owner=<me> | path=<suggested_route> | fit <score>: <reason>`.

## Output

Ranked table: firm, module, fit score, why (evidence quoted), suggested route, decision-maker to approach, contacts-restricted flag. Then: "widen" and "narrow" moves with the counts per pass. Then one line: "Run Way In or Research on the top 10?"

Stats: candidates seen; by module; by route type; contacts-restricted count; already in one of your lists (checked against `my_lists`).

## Source: YedaBase first, then your own list

Default `--source yedabase`. After the YedaBase table, one offer: "Want me to run the same search on your own list? It runs on your machine on the Match & Enrich copy."
- `--source mine`: the copy must exist in `YedaBase/Match & Enrich/`. Write the filters to filters.json and run `filter_copy.py`. Matched rows use the YedaBase columns now in the copy; unmatched rows use their own description, country, ADV fields and `yb_fit_label`. Output: a second table "From your own data" with an overlap flag where a firm is in both.
- `--source both`: both tables in one run.
- No copy: say so and offer Match & Enrich first. Never search a raw CRM.
- If the copy's `yb_index_as_of` is older than the current index as-of date, say once: "YedaBase data is newer than your copy; refresh when convenient."

## Rules

Never invent a firm. No score without a reason. The shortlist never exceeds what was asked. Restricted countries are shown with the flag, not hidden. Save to `YedaBase/Shortlists/` as `<deal> shortlist <date>.csv` as well as the YedaBase list.

## Script

### filter_copy.py
```python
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
```
