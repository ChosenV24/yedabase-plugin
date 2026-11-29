---
name: yb-shortlist
description: "Investor Shortlist. Find the investors for this deal. Use when a YedaBase client wants a ranked list of family offices, VCs, funds of funds, permanent-capital vehicles, RIAs or institutional LPs for a specific raise, fund, deal or offering, from a pasted paragraph, a deck, a memo, a brief or a form export, or from their About us note. Triggers: \"find investors for\", \"who should I pitch\", \"shortlist\", \"LPs for my fund\", \"family offices for this deal\". Default source is YedaBase; can also run the same filters on the client's own Match & Enrich copy."
---

# Investor Shortlist

Find the investors for this deal.

Canonical copy: `get_playbook "yb-shortlist"`. Call it at the start and follow the server copy if it differs from this one. When a step needs the script, save the code block below as `filter_copy.py` in the client's YedaBase working folder and run it from there.

## Where this runs

| Client | Runs | Notes |
|---|---|---|
| Claude.ai, Cowork, Claude Code, ChatGPT | yes | decks and PDFs read natively |
| Gemini, Le Chat, Perplexity, Cursor, Codex, Copilot | yes | paste the text if the file cannot be read |

## The rule

YedaBase enriches your data. Your data never enriches YedaBase. The "mine" source runs on your machine on your Match & Enrich copy; nothing from it is sent anywhere. Every "why" quotes record evidence. No firm is ever invented. Blank beats a guess.

**Full records cost.** Opening a firm's full record (`get_investor`, `get_person`, `compare_investors`, `export_list`) counts it once this month toward 500 firms per seat; search, counts, teasers, lists and notes never count, and a firm already opened this month is free. Before any batch of full pulls, state the cost from `yeda_status` and ask: "This will open 50 firms, 212 to 262 of 500. Go ahead?" Never pull full records for firms the person has not chosen.

## Inputs

The document or text; `about-us` (workspace_note) if saved; stated constraints (geo, ticket, capital type, exclude firms already in a list). Read `yb-preferences` for tone and detail level.

## Steps

1. Deal profile. Extract: what it is, stage, sector, geography, ticket, capital type wanted (equity, LP commitment, co-invest, debt, acquisition), the target country or countries (where the company or asset is), who they've already talked to if the document says. For a real estate deal, also the role wanted (LP equity, co-GP or joint venture, lender) and the property type. Show it in six to eight lines. One confirmation.
2. Filters. Map to the YedaBase vocabulary (`vocabulary` resource or `list_fields`): modules to search (FO, VC, FoF, PPC, RIA, INST: Institutional LP (pensions, endowments, foundations, insurers, sovereign funds)), domain tags, stage, geo, check-size band. Then the arguments for where and how firms invest, with the exact values `list_fields` gives under `filter_arguments`:
   - `country_invested`: a country the firm states it invests in, as stored (common spellings such as United States read as USA).
   - `fo_approach` (family offices): Fund commitments | Direct | Co-invest | Independent sponsor deals | Search funds | Secondaries.
   - `real_estate_role` (family offices and permanent capital): LP equity in sponsors' deals | Co-GP or joint venture | Own developments | Direct ownership | Lending.
   - `property_type` (family offices and permanent capital): Multifamily | Hospitality | Industrial | Office | Retail | Land.
   - `latest_fund` (VCs and funds of funds): 6m | 12m | 24m (a new fund in the last 6, 12 or 24 months) | older5y (no new fund in 5 years).
   - `first_fund` (VCs and funds of funds): true, the latest fund is the manager's first on file.
   - `last_investment`: 6m | 12m (an investment made in the last 6 or 12 months).

   Map from the capital type wanted:
   - LP commitment to a fund: `fo_approach` "Fund commitments" for family offices, plus the FoF and INST modules.
   - Co-investment: `fo_approach` "Co-invest".
   - Independent sponsor deal: `fo_approach` "Independent sponsor deals". Search fund: "Search funds". Secondary sale: "Secondaries".
   - Real estate equity: `real_estate_role` "LP equity in sponsors' deals" or "Co-GP or joint venture", with `property_type`. Real estate debt: `real_estate_role` "Lending".
   - A company or asset outside the firm's home country: `country_invested` with that country.
   - A startup round: the VC module with `last_investment` 12m, and `latest_fund` 24m when the client wants funds with fresh capital.

   Show the filter set. One confirmation.
3. Search, three passes with `search_investors`: strict; relaxed (drop the weakest filter); adjacent (neighbouring tags). The new field filters (`country_invested`, `fo_approach`, `real_estate_role`, `property_type`, `latest_fund`, `first_fund`, `last_investment`) are used in the strict pass and are the first dropped in the relaxed pass: most firms state nothing there, and a blank means "not stated", never "no". Say in the output how many strict hits came from a new field filter, and which one. Cap total hits at 150. Exclude firms already in a list the client named (`get_list`).
4. Score 1 to 5 from what the search result returns (tags, stage, geo, check size, evidence snippet, counts if present). No record opens yet. Every score has a one-line reason. When a score rests on a country, an investment approach, a real estate role, a property type, a latest fund or a last investment, the "why" names the value. Show the ranked table from search results.
5. Ask which firms to open, with the cost: "Opening the top 30 opens 30 firms, 212 to 242 of 500. Go ahead?" (used and allowance from `yeda_status`; firms already opened this month cost nothing). Open only the firms the client chooses, with `get_investor`, and complete the table. Once a record is open, a "why" that rests on one of those values carries its source link from `value_sources`.
6. Save: `save_to_list {list_name: "Shortlist · <deal> · <date>", firm_ids: top 30}`; `add_note` on each: `[YB] shortlist | <date> | status=shortlisted | next=research or way-in | due= | owner=<me> | path=<suggested_route> | fit <score>: <reason>`.

## Output

Ranked table: firm, module, fit score, why (evidence quoted; the value and, once opened, its source link when the score rests on a new field), suggested route, decision-maker to approach, contacts-restricted mark. Then: "widen" and "narrow" moves with the counts per pass; these moves may use `count_investors` with `group_by` `country_invested`, `fo_approach`, `real_estate_role` or `property_type` to show where the candidates sit. Then one line: "Run Way In or Research on the top 10?"

Stats: candidates seen; by module; by route type; contacts-restricted count; already in one of your lists (checked against `my_lists`).

## Source: YedaBase first, then your own list

Default `--source yedabase`. After the YedaBase table, one offer: "Want me to run the same search on your own list? It runs on your machine on the Match & Enrich copy."
- `--source mine`: the copy must exist in `YedaBase/Match & Enrich/`. Write the filters to filters.json and run `filter_copy.py`. Matched rows use the YedaBase columns now in the copy; unmatched rows use their own description, country, ADV fields and `yb_fit_label`. Output: a second table "From your own data" with an overlap mark where a firm is in both.
- `--source both`: both tables in one run.
- No copy: say so and offer Match & Enrich first. Never search a raw CRM.
- If the copy's `yb_index_as_of` is older than the current index as-of date, say once: "YedaBase data is newer than your copy; refresh when convenient."

## Preview

The new filters and breakdowns (`country_invested`, `fo_approach`, `real_estate_role`, `property_type`, `latest_fund`, `first_fund`, `last_investment`, and `group_by` on them) come with full access. On a preview grant the shortlist is built without them and says so in one line: "Filtering by where and how firms invest comes with full access. Plan details: https://yedabase.com/plans". A firm the preview account opens in full (one of its 10) shows the new fields and their source links, and the "why" may use them.

## Rules

Never invent a firm. No score without a reason. The shortlist never exceeds what was asked. Restricted countries are shown and marked as restricted, not hidden. A blank on a new field means "not stated", never "no". A cause in a record says what the firm gives to. Never state or infer anyone's religion from it. Save to `YedaBase/Shortlists/` as `<deal> shortlist <date>.csv` as well as the YedaBase list.

## Script

### filter_copy.py
```python
"""Run the shortlist filters on the client's Match & Enrich copy (source "mine").

Matched rows use the YedaBase columns in the copy (prefixed "YB ") and
yb_module; unmatched rows use their own description, country, adv_* fields and
yb_fit_label. Filters are a JSON object with any of: modules (list), fit_labels
(list), countries (list), keywords (list, matched in description/YB columns),
min_adv_aum (number), require_dm (bool). Writes a ranked CSV; the rank is the
count of filters satisfied, with the overlap column yb_match.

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
