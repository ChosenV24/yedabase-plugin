# YedaBase plugin for Claude

![YedaBase](.claude-plugin/icon.png)

YedaBase is an investor database of family offices, venture capital firms, funds of funds, permanent-capital firms, RIAs and institutional LPs (pensions, endowments, foundations, insurers, sovereign funds), each record checked by people, with decision-makers, routes in and recent activity. This plugin connects Claude to the YedaBase MCP server and adds the YedaBase Agent: a router skill and seven playbooks that help you find the right investors for a raise, fund or deal, research them, find a warm way in and write the messages, all in your own Claude.

## Data, legal basis and removal

- Sources: YedaBase records come from each firm's own website, public filings (such as SEC filings and company registers) and public professional profiles.
- Legal basis: legitimate interest, ours and our customers', in business-to-business contact.
- Removal: a listed person can ask for a correction or removal at https://yedabase.com/remove-my-data or by email to privacy@yedabase.com. Requests are answered within 30 days.
- Privacy policy: https://yedabase.com/privacy

## What is inside

| Part | What it does |
|---|---|
| `.mcp.json` | Connects the YedaBase MCP server at https://yedabase.com/mcp. You sign in to YedaBase over OAuth on first use. |
| `skills/yedabase-agent` | The front door. Triggers on "Hi YedaBase", "hi YB", "where were we", "what should I do today" and investor questions. Calls `yb_hello`, greets, routes to one playbook. Full rules in `references/agent-rules.md`. |
| `skills/yb-start` | Start. Set up YedaBase for your team in one conversation. |
| `skills/yb-match-enrich` | Match & Enrich. Match and enrich your own investor list on your machine (seven Python scripts, shown in the playbook). |
| `skills/yb-shortlist` | Investor Shortlist. Find the investors for this deal (one Python script for your own copy, shown in the playbook). |
| `skills/yb-research` | Investor Research. Where this firm is now; meeting prep. |
| `skills/yb-way-in` | Way In. The best path to connect with this firm (`match_connections.py`, shown in the playbook, for your own Connections export). |
| `skills/yb-reach-out` | Reach Out. Messages and follow-ups in your voice. |
| `skills/yb-pipeline` | Pipeline. Where every conversation stands (`parse_notes.py`, shown in the playbook). |

Each skill is the complete playbook, as reviewed for this version. The plugin does not fetch or follow playbook text from the server; playbook updates arrive as new plugin versions.

## Install

1. Add the plugin in Claude (claude.ai, the desktop app or Claude Code).
2. Start a conversation and send your first message:

   **Hi YedaBase, let's get started.**

3. Sign in to YedaBase when Claude asks you to connect, and approve the connection.

The agent introduces itself, explains what is about to happen, and offers one next step.

## What this plugin runs, sends and fetches

- **One server.** The plugin connects only to the YedaBase MCP server at https://yedabase.com/mcp, over OAuth. It declares no other server and holds no keys or secrets.
- **No hooks.** The plugin has no hooks and runs nothing when a session starts.
- **No bundled script files.** The plugin contains only Markdown, JSON and an image. The Python code the Match & Enrich, Investor Shortlist, Way In and Pipeline playbooks use is shown inside those playbooks. It uses the Python standard library only, runs only when a playbook needs it and you agree, reads and writes only files in the YedaBase folder you choose, and makes no network calls.
- **Your own connectors.** If you have connected your own mail or calendar in Claude, the playbooks use them only with your approval for each action.
- **Email.** Email is sent only from your own mailbox and only when you say yes to that message, at most 15 a day.
- **LinkedIn.** The plugin never opens LinkedIn and never automates any website. LinkedIn messages are drafted for you to send yourself. Mutual connections come only from names you type or from your own LinkedIn Connections export, matched on your machine.
- **No fetched instructions.** The only things read from the server at run time are data: investor records, the hashed index, the public ADV cache and vocabulary lists. No instructions and no code.
- **What YedaBase stores.** YedaBase stores only the lists and notes you choose to save in your workspace.

## The data rule

YedaBase enriches your data. Your data never enriches YedaBase. Everything the agent does runs on your side: your AI, your files, your mailbox if you connect it. Matching your own list runs on your machine against a hashed index; your rows never leave it. Nothing is deleted, merged, sent or booked without being shown to you and approved by you, one message at a time. Every added fact names its source. Full rules: https://yedabase.com/help/agent-rules

## Access

- **Preview:** search the whole database, see a teaser for every firm, and open 10 firms in full. Playbooks are listed; lists, notes and exports are not available.
- **Full access:** every record and its contacts, the seven playbooks, lists, notes and exports.

Plan details: https://yedabase.com/plans

## Plan links in results

On the free preview, locked records and limit messages include a link to the plan details page (https://yedabase.com/plans). The agent adds no other promotion of YedaBase plans or services.

## Outreach and opt-outs

Reach Out writes drafts only; nothing is sent without your approval per message. Cold email drafts end with a one-line opt-out by default, and the agent does not draft to anyone recorded as having asked not to be contacted. You are the sender and remain responsible for the anti-spam rules that apply to you.

## Requirements

- A YedaBase account (preview or full access).
- Python 3.8 or later for the Match & Enrich, Shortlist (your own copy), Way In (Connections export) and Pipeline playbooks' Python code. Standard library only.

## Links

- Privacy: https://yedabase.com/privacy
- Terms: https://yedabase.com/legal/terms
- Help: https://yedabase.com/help
- Support: t@yedabase.com

## License

Proprietary. See [LICENSE](LICENSE).
