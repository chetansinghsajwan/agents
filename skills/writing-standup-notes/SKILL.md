---
name: writing-standup-notes
description: Writes short, scannable standup notes or a project update from rough notes, a transcript or a draft, with colour-coded people and sections grouped by workstream, as HTML or plain text. Use when asked for standup notes, a standup summary or an internal update across several workstreams. The outward-facing update of one workstream belongs to the writing-workstream-updates skill.
---

# Writing Standup Notes

Turn rough notes, a transcript or a draft into short, scannable standup notes or a project update.

## Gathering the inputs

- Standup title and meeting date. Take them from the notes; default the date to today. Ask only if the title cannot be worked out.
- For each workstream: its owner and members. Priority if known. Whether a separate team (e.g. Managed Service) handles it.
- Use only what the notes say. Never invent owners, members, priorities, allocations, dates or status.

## Asking before writing

Confirm the owner and the member list of every workstream with the user before producing the notes, even when the notes imply them. Skip the confirmation only when the user already gave them or shared earlier notes that list them. Do not assume that the person with the most actions is the owner. If the user does not know or cannot be asked, write `TBC`.

Also ask when a task has no person on it. If the user does not know or cannot be asked, write `No one assigned`.

- Put all gaps into one question, listed by workstream.
- Present every question as a list of choices the user can pick, with the likeliest answer first and an Other choice. Use the agent's question tool when it has one.
- Never ask just for a priority; it is optional.

## Ordering the notes

Keep this order the same every time.

1. Heading: `<Standup title> – Wed, 23 Dec 2026` (short weekday, day, short month, year). Check that the weekday matches the date.
2. Availability and priorities: priorities first, then leave, allocations and holidays.
3. One section per workstream or project, ordered by priority where known. Each workstream appears as a section once. Nest a sub-workstream under its parent workstream, never as a second top-level section.
4. Other items: anything that fits no workstream. Always last.

Omit empty sections.

## Writing allocations

Part-time allocations go only in Availability and priorities. State what each percentage applies to, since it can be a team in total or a single workstream, e.g. `Allocation: Asha is 50% allocated to Managed Service; Ravi is 50% allocated to Reporting.` If that is unclear, ask.

## Writing workstream sections

- Section heading: exactly `<Workstream> (P1):`. Leave out the bracket if the priority is unknown. Put no other information in the heading, such as a team, a status or a date.
- Separate team: when a team apart from the main one handles the work, make the team a workstream of its own, e.g. `Managed Service (P2):`, and nest its workstreams under it, e.g. `P&L` and `Adhoc requests`. Their priorities stay in Availability and priorities. One-off requests go under `Adhoc requests`.
- First line under the heading: `Owner: <name> | Members: <name>, <name>`.
  - Names only. No allocations, roles or notes about what someone is doing; that belongs in the task bullets.
  - Do not repeat the owner under Members. If there is no one besides the owner, leave out Members.
  - Members belong to the workstream. A person doing a task in it can be a non-member who gives support or review, such as someone from another workstream. Do not copy the member list into the bullets, and do not add that person to Members.
- Put open items as bullets under the first line, then a `Done:` subsection with the completed items. Omit `Done:` when nothing is complete. Colour the `Done:` heading green (#00A651).

## Writing bullets

- Write each bullet as `Label: what is happening, who does what.`
- Bold the label. One or two short sentences.
- Name the person working on every item. If no one is named, ask, and write `No one assigned` only when the user cannot say.
- Use italics sparingly for caveats and context.

## Colour coding people

Bold and colour **every** mention of a person, including in headings, italics and possessives.

- Give each person one colour and keep it throughout the notes.
- If the user shares earlier notes or a colour list, reuse those colours.
- Otherwise assign from this palette in order of first appearance: #7B1FA2, #C2185B, #1565C0, #2E7D32, #E65100, #00838F, #6D4C41, #C62828, #3949AB, #827717, #9A7B00, #607D8B.
- With more than 12 people, add other dark, distinct colours.

Teams and companies are not people; do not colour them.

## Choosing the output format

Use HTML by default. Use plain text or another format when asked.

### Writing the HTML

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
<p style="margin:6px 0 2px 0;"><b><span style="color:#00A651;">Done:</span></b></p>
<ul style="margin:0 0 0 18px;">
<li><b>Export:</b> <b><span style="color:#C2185B;">Ravi</span></b> shipped the CSV export.</li>
</ul>
</body>
</html>
```

Section headings are #2E75B6, except Availability and priorities (#C55A11) and Done (#00A651). Escape `&` as `&amp;`.

### Copying into Microsoft Teams

When the notes will be copied into Teams, use only the colours Teams supports: Blue #1E53A3, Bright red #FF0000, Green #2B9B62, Maroon #A5397A, Neon #BDCB4C, Orange #CD5937, Pink #E3008C, Purple #5C2E91, Red #C4314B, Teal #37797B, Yellow #FDC030.

- Title and section headings: Blue #1E53A3. Availability and priorities: Orange #CD5937. Done: Green #2B9B62.
- People, in order of first appearance: #5C2E91, #E3008C, #37797B, #A5397A, #C4314B, #FF0000, #FDC030, #BDCB4C. Neon and Yellow read poorly on a light background, so they come last.
- With more than 8 people, colours repeat; give the same colour to people in different workstreams where possible.

### Writing plain text

Same structure and order, no colour or markup.

```text
Team Standup – Wed, 23 Dec 2026

Availability and priorities:
- P1: Release to production today.
- Asha: On leave on 24 Dec.

Reporting (P1):
Owner: Ravi | Members: Asha
- PR review: Asha to review; Ravi to share the link.
Done:
- Export: Ravi shipped the CSV export.

Other items:
- Dev setup: Asha to set up the new machine.
```
