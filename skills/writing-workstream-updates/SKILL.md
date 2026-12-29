---
name: writing-workstream-updates
description: Writes the outward-facing updates of one workstream (a project, product, programme or team stream) with status, completed and outstanding tasks, risks and next priorities, as HTML or plain text. Use when asked for updates on one workstream, built from standup notes, a list of what people did, earlier updates or a transcript. Standup notes that cover several workstreams belong to the writing-standup-notes skill.
---

# Writing Workstream Updates

Write the outward-facing summary of a single workstream. Internal standup notes cover several workstreams, are organised by owner and priority, and belong to the writing-standup-notes skill.

## Choosing the time of day

Never tie an update to a time of day on your own, and never assume end of day.

- If the user gives a time of day (morning, mid-day, EOD, or similar), put it in the title and the status label.
- If the user gives none, ask once which time of day it is (morning, mid-day, EOD, or none). If the user skips it, says none or cannot answer, leave the time of day out and carry on.

## Choosing the output format

Use HTML by default. Use plain text only when the user asks for it, for example "plain text" or "to paste into chat".

- HTML: save one file named `<Workstream> Updates <D Mon>.html` and share it.
- Plain text: the same content in the reply (or a .txt file if the user asks), with `*` bullets and no styling.

## Structuring the update

Use the same order and headings in both formats.

1. Title line: `<Workstream name> Workstream – Updates, <D Mon YYYY>`. With a time of day, write `<Time> Updates` (for example `EOD Updates`, `Morning Updates`, `Mid-day Updates`).
2. `Status:` one of On track, Slightly at risk, At risk. With a time of day, prefix the label (`EOD Status:`, `Morning Status:`). Choose from the evidence: open blockers, slipping dates, outstanding work with no owner. State the status only; do not explain it in this line.
3. `Completed tasks:` one bullet per task, in the form `Name: Past-tense description.` Several bullets can start with the same name. Use "Currently working on ..." for in-progress work tied to a person.
4. `Outstanding tasks:` `Task: Status (owner).` or `Task: Owner to do X.` Only items that remain open.
5. `Risks/Blockers:` `Label: Description.` Access problems, waiting on someone, tooling limits, dependencies. Carry over blockers raised earlier that are still open, and say so.
6. `Next priorities:` `Name: Action.` One line per person who has a priority; if someone has no task yet, write `Name: Work to be assigned.` Only for an EOD update, the heading is `Next Day priorities:`.
7. `Other updates (not related to <Workstream>):` work people did on other workstreams, as `Stream: What was done.` Omit the section if there is nothing.

## Writing the bullets

- Flat bullets only: no nested bullets, no tables, no emojis.
- Each bullet is one line, specific and factual. Past tense for completed work; no filler.
- Use only what the notes support. Never invent completed work, statuses or risks. If something is unclear (for example whether a task finished), put it under Outstanding and say so in the reply.
- Spell names in full and keep them consistent; expand initials.
- Anything that belongs to another workstream goes under Other updates, not under Completed tasks.
- If the user gives a date, use it; otherwise use the date of the day being reported.
- Reply in one or two lines: the status chosen and why, plus anything omitted or assumed. Do not repeat the updates in the reply.

## Styling the HTML

Calibri 11pt body, colour-coded headings, flat lists. Shown here without a time of day.

```html
<html>
<head><meta charset="utf-8"><title>Updates - Workstream name</title></head>
<body style="font-family:Calibri,Arial,sans-serif;font-size:11pt;color:#222222;">
<p style="font-size:14pt;margin:0 0 8px 0;"><b><span style="color:#1F3864;">Workstream name Workstream</span></b> &ndash; Updates, 22 Dec 2026</p>
<p style="margin:10px 0 2px 0;"><b><span style="color:#2E75B6;">Status:</span></b> <b><span style="color:#ED7D31;">Slightly at risk</span></b></p>
<p style="margin:12px 0 2px 0;"><b><span style="color:#2E75B6;">Completed tasks:</span></b></p>
<ul style="margin:0 0 0 18px;"><li><b>Person A:</b> Completed the ...</li></ul>
<p style="margin:12px 0 2px 0;"><b><span style="color:#C55A11;">Outstanding tasks:</span></b></p>
<ul style="margin:0 0 0 18px;"><li><b>Task name:</b> In progress (Person B).</li></ul>
<p style="margin:12px 0 2px 0;"><b><span style="color:#C00000;">Risks/Blockers:</span></b></p>
<ul style="margin:0 0 0 18px;"><li><b>Access:</b> Still not provided, as mentioned previously.</li></ul>
<p style="margin:12px 0 2px 0;"><b><span style="color:#7030A0;">Next priorities:</span></b></p>
<ul style="margin:0 0 0 18px;"><li><b>Person A:</b> Work to be assigned.</li></ul>
<p style="margin:12px 0 2px 0;"><b><span style="color:#595959;">Other updates (not related to Workstream name):</span></b></p>
<ul style="margin:0 0 0 18px;"><li><b>Other stream:</b> Helped with the ...</li></ul>
</body>
</html>
```

Status colours: On track #70AD47, Slightly at risk #ED7D31, At risk #C00000.

### Copying into Microsoft Teams

When the updates will be copied into Teams, use only the colours Teams supports: Blue #1E53A3, Bright red #FF0000, Green #2B9B62, Maroon #A5397A, Neon #BDCB4C, Orange #CD5937, Pink #E3008C, Purple #5C2E91, Red #C4314B, Teal #37797B, Yellow #FDC030.

- Title, Status and Completed tasks headings: Blue #1E53A3. Outstanding tasks: Orange #CD5937. Risks/Blockers: Red #C4314B. Next priorities: Purple #5C2E91. Other updates: no colour, as Teams has no grey.
- Status: On track Green #2B9B62, Slightly at risk Orange #CD5937, At risk Red #C4314B.

## Using the plain text template

```text
Workstream name Workstream – Updates, 22 Dec 2026

Status: Slightly at risk

Completed tasks:
* Person A: Completed the ...

Outstanding tasks:
* Task name: In progress (Person B).

Risks/Blockers:
* Access: Still not provided, as mentioned previously.

Next priorities:
* Person A: Work to be assigned.

Other updates (not related to Workstream name):
* Other stream: Helped with the ...
```
