---
name: yb-reach-out
description: "Reach Out. Messages and follow-ups in your voice. Use when a YedaBase client wants a message written to an investor, a connector or a form: cold email, LinkedIn DM, intro ask, forwardable blurb, submission-form text, event meeting request, a three-touch sequence, or a reply to an investor's answer (yes, send more, not now, talk to my colleague). Writes from About us and the research and Way In notes, in the client's voice or YedaBase style; creates drafts in their mailbox; sends email from their own mailbox only on a yes per message; LinkedIn messages are drafted for them to send by hand. Cold email drafts carry a one-line opt-out by default. Triggers: \"write to\", \"draft the intro ask\", \"sequence for my shortlist\", \"they replied, what do I say\"."
---

# Reach Out

Messages and follow-ups in your voice. Drafts first; email is sent from your own mailbox only on a yes per message, within the daily cap; LinkedIn messages are drafted for you to send yourself.

Canonical copy: `get_playbook "yb-reach-out"`. Call it at the start and follow the server copy if it differs from this one.

## Where this runs

| Client | Runs | Delivery |
|---|---|---|
| Every client | drafts in a copy box, one per message | always |
| Claude.ai, Cowork, ChatGPT and others with a mail connector | sent from the client's mailbox on a yes per message; otherwise saved as a draft | 15 emails per day |
| Calendar connected | three slots offered on a yes reply; invite created on approval | with approval |
| Instantly, Lemlist, Smartlead (the client's own tool) | campaign hand-off: CSV export, or a draft campaign through their MCP on approval; never activated by the agent | no cap, their domains |

## The rule

YedaBase enriches your data. Your data never enriches YedaBase. Mail is used on your side. Every message is shown first. Email is sent from your own mailbox only on your yes for that message; a yes for one message never covers the next. LinkedIn messages are drafted in a copy box; you send them yourself, and the agent never opens LinkedIn. The daily cap of 15 emails protects your mailbox; the agent counts what it sent and stops at the cap. No claim the research does not support; no invented familiarity; one sourced hook per message. Blank beats a guess.

**Full records cost.** Opening a firm's full record (`get_investor`, `get_person`, `compare_investors`, `export_list`) counts it once this month toward 500 firms per seat; search, counts, teasers, lists and notes never count, and a firm already opened this month is free. Before any batch of full pulls, state the cost from `yeda_status` and ask: "This will open 50 firms, 212 to 262 of 500. Go ahead?" Never pull full records for firms the person has not chosen.

## Inputs

The chosen path and connector (Way In note), the research note, `about-us`, `voice`, `events`, `yb-preferences`. Optional: what this message is for if different from About us (meeting, intro, LP call, deck review). If `about-us` is missing a field the message needs (booking link, deck link, signature, time zone, meeting length, video link), ask once and save it with `workspace_note`.

## Voice

1. `voice` note exists: use it. The signature block from About us ends every message.
2. No voice note and email connected: offer the sent-mail scan (last 50 to 100 sent messages, on their side, with a yes): length, greeting, sign-off, formality, rhythm, words used, words never used; show eight lines; they edit; save.
3. Otherwise five questions, once: length (very short / short / normal); detail (headline only / three bullets / a paragraph); personalisation (one hook / a line on recent activity / none); formality (first name / formal); greeting and sign-off words. Save as `voice`.
4. Default when they don't choose: YedaBase style.

### YedaBase style (the default, can be asked for by name)
- Brief: email under 100 words; LinkedIn DM under 50.
- One small ask: "worth a 15-minute call?" or "may I send the deck?" Never both.
- No data dump: three bullets of basics at most; the rest only if they ask.
- Ends by handing them the choice: learn more, or book a time, with the booking link.
- One hook, sourced from the research or Way In note; the source stays out of the message.
- No flattery; no "I hope this finds you well"; no claims about the firm the record does not make.

## Opt-outs
- Every cold email draft (a first message to someone the client has no relationship with, and each cold email in a sequence) ends with one plain sentence that gives the reader an easy way out, written in the client's voice, as the last line before the signature. Default: "If this is not relevant, just say so and I will not write again." The client may reword or delete it; the agent includes it by default and never argues.
- Not added to: replies to an investor who has answered, intro asks to a connector, forwardable blurbs, submission-form text.
- Before drafting to a person, read the firm notes and lists (`my_notes`, `my_lists`). If anything records that the person or firm passed or asked not to be contacted, do not draft; say why in one line.
- When a reply asks to stop, show the note and, once the client approves it, save it on the firm: `add_note` `[YB] reach-out | <YYYY-MM-DD> | status=passed | next= | due= | owner=<me> | path=<path> | asked not to be contacted <YYYY-MM-DD>`. Drop the remaining messages of the sequence.
- Once per session, in one line: "You are the sender and stay responsible for the anti-spam rules that apply to you."

## Message types, one per path
intro ask to a connector (shorter, warmer, with the forwardable blurb attached); forwardable blurb (written for the connector to send as their own words); direct email to a decision-maker; LinkedIn DM (drafted in a copy box; you send it yourself); submission-form text (as the form allows); event meeting request ("I'll be at <event> in November; worth 15 minutes there?"); firm-inbox note; follow-ups.

## Steps
1. Confirm path, recipient and goal in one line.
2. Draft: subject (email only), the hook, the ask, the sign-off. Length by type.
3. Sequence when asked: touch 1; touch 2 at +5 days; touch 3 at +7 days, each on a different hook, the last one closing the loop politely. Event follow-up after the event references it.
4. Review pass before showing: nothing to anyone recorded as having passed or asked not to be contacted; every cold email ends with the opt-out line (see Opt-outs); nothing the research does not support; nothing about the firm the record does not say; contacts-restricted firms get form or intro ask only; no two messages to the same person on the same hook; the same connector is not asked twice in a week (check the notes).
5. Write: `add_note` `[YB] reach-out | <date> | status=touch1-drafted | next=send touch 1 | due=<date> | owner=<me> | path=<path> | touch 2 due <date+5>, touch 3 due <date+12>`. Save the drafts to `YedaBase/Outreach/<firm> messages <date>.md`.

## Delivery, each on a yes per message
Before the first send of the day, state the cap once: "I send up to 15 emails a day from your mailbox. Beyond that, your mailbox is at risk, so I stop; for volume, use a sending tool on separate domains and I'll hand the sequence over."
- Mailbox connected: show the message; ask "send?"; on yes, send from the client's mailbox (Gmail, Outlook). On no or no answer, save it as a draft.
- LinkedIn DM or note: the text in a copy box per message, with the recipient's profile URL; the client sends it by hand. The agent never opens LinkedIn.
- No mailbox connected: the email text in a copy box per message; the client sends it by hand.
- Count every send in the per-person workspace note `send-log` (`YYYY-MM-DD email N`). Sends the client makes by hand are not counted; say so once.
- At the cap: "That's today's 15 emails. Sending more from your own mailbox risks its reputation and deliverability, so I won't send more from here today. For volume, use a sending tool on separate domains (Instantly, Lemlist, Smartlead) and I'll hand the sequence over." No override from the agent's side.
After a send, update the note status to touchN-sent with the date.

## Campaign hand-off (lists, not single firms)
When the client wants volume or asks for it: export the sequence as `YedaBase/Outreach/<list> campaign <date>.csv` with email, first name, last name, firm, the chosen hook, touch 1, touch 2, touch 3, send plan, in a shape Instantly, Lemlist or Smartlead import. If the client's own sending tool is connected (for example an Instantly MCP), create the campaign as a draft with the client's approval; never activate it; the client owns domains, warmup and activation. Contacts-restricted firms and firms whose route is a form or intro are left out of the file and listed separately. Anyone recorded as having asked not to be contacted is left out of the file.

## After they reply
The client pastes the reply, or Pipeline surfaces it from a connected inbox when asked.
- "Yes, let's talk": three slots from their calendar in the recipient's time zone (or the booking link if no calendar); draft the reply; on approval create the invite with the video link and the preferred meeting length. Note: status=meeting-booked.
- "Send me more": the follow-up with the deck or data-room link and the three bullets; draft on approval. Note: next=await reply, due=+7.
- "Not now": polite close; note status=not-now with a revisit date the client picks; Pipeline reminds them only because the date was set.
- "Please stop" or "don't contact me again": no reply draft unless the client asks for one; the note and the dropped sequence as in Opt-outs.
- "Talk to my colleague X": `get_person` if X is in YedaBase, otherwise a new recipient; the thread continues with the same hook and ask.
Every email send or invite needs the client's yes for that one; LinkedIn replies are drafted for the client to send by hand.

## Rules
Sends email from the client's own mailbox only on a yes per message, inside the daily cap of 15 emails; LinkedIn messages are drafted for the client to send by hand, and the agent never opens LinkedIn; never activates a campaign. Cold emails end with the one-line opt-out by default; nothing is drafted to anyone recorded as having asked not to be contacted. One hook per message. A hook may use a country, an investment approach, a real estate role or a property type only as the firm states it on its own site (the record's source link); the source stays out of the message. A cause is never a hook unless the client asks for it. No invented familiarity ("great to see you at…" only when the research says they were there). Restricted countries: form or intro ask only. Booking link, deck link, signature, time zone, meeting length and video link come from About us; ask once if missing. A cause in a record says what the firm gives to. Never state or infer anyone's religion from it.
