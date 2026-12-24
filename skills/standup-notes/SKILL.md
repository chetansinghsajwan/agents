---
name: "standup-notes"
description: "Use when writing standup notes or project updates from rough notes or transcripts: colour-coded people, grouped by workstream, HTML by default or plain text."
---

# Standup notes

Turn rough notes, a transcript or a draft into short, scannable standup notes or a project update.

## Inputs
- Standup title and meeting date. Take them from the notes; default the date to today. Ask only if the title cannot be worked out.
- For each workstream: its owner and members. Priority if known. Whether a separate team (e.g. Managed Service) handles it.
- Use only what the notes say. Never invent owners, members, priorities, allocations, dates or status.

## Ask before writing
If it is unclear who owns a workstream or who its members are, ask the user before producing the notes. Put all gaps into one question, listed by workstream. Do not assume that the person with the most actions is the owner. If the user does not know or cannot be asked, write `TBC`.

Never ask just for a priority; it is optional.

## Structure, in this order
Keep this structure the same every time.

1. **Heading:** `<Standup title> – Wed, 23 Dec 2026` (short weekday, day, short month, year). Check that the weekday matches the date.
2. **Availability and priorities:** priorities first, then leave, allocations and holidays.
3. **One section per workstream or project**, ordered by priority where known. Keep one team's sections together.
4. **Other items:** anything that fits no workstream. Always last.

Omit empty sections.

## Allocations
Part-time allocations go only in Availability and priorities. State what each percentage applies to, since it can be a team in total or a single workstream, e.g. `Allocation: Asha is 50% allocated to Managed Service; Ravi is 50% allocated to Reporting.` If that is unclear, ask.

## Workstream sections
- **Section heading:** `<Workstream> (P1):`. Leave out the bracket if the priority is unknown.
- **Separate team:** when a team apart from the main one handles the work, use `<Team> (<Workstream>):` for each workstream, e.g. `Managed Service (P&L):` then `Managed Service (Adhoc requests):`. Their priorities stay in Availability and priorities. One-off requests go under `Adhoc requests`.
- **First line under it:** `Owner: <name> | Members: <name>, <name>`.
  - Names only. No allocations, roles or notes about what someone is doing; that belongs in the task bullets.
  - Do not repeat the owner under Members. If there is no one besides the owner, leave out Members.
  - Members are those working on the workstream. Someone who is only contacted or followed up with, such as a person from another team, is not a member, but can appear in the bullets.

## Bullets
- Format: `Label: what is happening, who does what.`
- Bold the label. One or two short sentences.
- Name the person for every action when known.
- Use italics sparingly for caveats and context.

## Colour code people
Bold and colour **every** mention of a person, including in headings, italics and possessives.

- Give each person one colour and keep it throughout the notes.
- If the user shares earlier notes or a colour list, reuse those colours.
- Otherwise assign from this palette in order of first appearance: #7B1FA2, #C2185B, #1565C0, #2E7D32, #E65100, #00838F, #6D4C41, #C62828, #3949AB, #827717, #9A7B00, #607D8B.
- With more than 12 people, add other dark, distinct colours.

Teams and companies are not people; do not colour them.

## Output formats
Default to **HTML**. Use plain text or another format when asked.

### HTML
Save as a `.html` file and share it. Use inline styles only, so it survives pasting into email. Names below are placeholders.

```html
<html>
<head><meta charset="utf-8"><title>Standup Notes - 23 Dec 2026</title></head>
<body style="font-family:Calibri,Arial,sans-serif;font-size:11pt;color:#222222;">
<p style="font-size:14pt;margin:0 0 8px 0;"><b><span style="color:#1F3864;">Team Standup</span></b> &ndash; Wed, 23 Dec 2026</p>

<p style="margin:12px 0 2px 0;"><b><span style="color:#C55A11;">Availability and priorities:</span></b></p>
<ul style="margin:0 0 0 18px;">
<li><b>P1:</b> Release to production today.</li>
<li><b><span style="color:#7B1FA2;">Asha:</span></b> On leave on 24 Dec.</li>
</ul>

<p style="margin:12px 0 2px 0;"><b><span style="color:#2E75B6;">Reporting (P1):</span></b></p>
<p style="margin:0 0 2px 0;"><b>Owner:</b> <b><span style="color:#C2185B;">Ravi</span></b> | <b>Members:</b> <b><span style="color:#7B1FA2;">Asha</span></b></p>
<ul style="margin:0 0 0 18px;">
<li><b>PR review:</b> <b><span style="color:#7B1FA2;">Asha</span></b> to review; <b><span style="color:#C2185B;">Ravi</span></b> to share the link.</li>
</ul>
</body>
</html>
```

Section headings are #2E75B6, except Availability and priorities (#C55A11). Escape `&` as `&amp;`.

### Plain text
Same structure and order, no colour or markup.

```
Team Standup – Wed, 23 Dec 2026

Availability and priorities:
- P1: Release to production today.
- Asha: On leave on 24 Dec.

Reporting (P1):
Owner: Ravi | Members: Asha
- PR review: Asha to review; Ravi to share the link.

Other items:
- Dev setup: Asha to set up the new machine.
```