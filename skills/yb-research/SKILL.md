---
name: yb-research
description: "Investor Research. Where this firm is now, and meeting prep. Use when a YedaBase client wants a deep dive on one investor or a short list of up to five (family office, VC, fund of funds, permanent-capital vehicle, RIA): what happened to them recently, deals and exits, people moves, fund raises, public appearances, what they appear interested in this quarter, and a page to prepare for a call or meeting. Triggers: \"research [firm]\", \"prep me for my meeting with\", \"deep dive on\", \"what's [firm] up to\". No outreach advice here; that is Way In."
---

# Investor Research

Where this firm is now. Meeting prep is a mode of the same skill.

Canonical copy: `get_playbook "yb-research"`. Call it at the start and follow the server copy if it differs from this one.

## Where this runs

| Client | Runs | Notes |
|---|---|---|
| Claude.ai, ChatGPT, Gemini, Perplexity, Le Chat, Claude Code, Cursor | yes | uses the client's own web search for the live layer |
| Cowork, Codex, Copilot | yes | live layer only if the client has web search; otherwise record-based brief, said in one line |

## The rule

YedaBase enriches your data. Your data never enriches YedaBase. The live layer runs on your side with your AI's web search. Nothing undated, nothing unsourced. "Nothing new found" is a valid result. No route and no outreach advice here.

## Inputs

Firm id or name, or a list name (max 5 firms per run; this is deep work). `about-us`. Meeting context if any ("call Thursday, they asked about our LP terms"). `yb-preferences` for detail level.

## Steps, per firm

1. Baseline: `get_investor` and `get_person` on every decision-maker. Identity, module, what they back with the evidence quote, check size, geo, deal submission, AUM and its source, giant flag, philanthropy, events, podcasts, news, data-as-of.
2. Live layer, up to 10 web searches per firm, every finding dated with its URL: news; deals, exits, fund raises; hires and departures; public appearances, podcasts, interviews; LinkedIn post snippets via Google search only (never open LinkedIn); regulatory or 13F signals where public; philanthropy moves.
3. Cross-check: what changed since the record's data-as-of (new decision-maker, new focus, new fund, new site). List as "newer than the record" so the client knows which to trust in the room.
4. Interests now: three lines on what they appear to be looking at this quarter, each tied to a source.
5. Write: `add_note` `[YB] research | <date> | status=researched | next=way-in | due= | owner=<me> | path= | <three key points>`. Save the page to `YedaBase/Research/<firm> <date>.md`.

## Output, one page per firm

- Snapshot: who they are, three lines, evidence quote.
- What they back, from the record.
- Recent activity: dated lines with URLs.
- People: who is there, their recent public voice.
- Interests now: three sourced lines.
- Changes since the record.
- Meeting prep (when a meeting is named): six questions to ask; three things to avoid; what they have said publicly that can be referenced, with source.

For a list: a summary table first (firm, headline change, interest now), then the pages.

## Rules

Max 5 firms per run. Max 10 searches per firm. Every line dated and sourced or not written. No fit score, no route, no draft messages. If the live layer finds nothing, write "nothing new found since <date>".
