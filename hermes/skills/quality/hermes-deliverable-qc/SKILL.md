---
name: hermes-deliverable-qc
description: "Review a deliverable before it goes to the client, checking completeness, internal consistency, formatting, and confidentiality leakage, then issue a release verdict. Use whenever the user says review this, check this before I send it, QC this, pre-flight, proofread, is this ready to go out, or final check. Also trigger automatically as the last step of any skill producing a client-facing file, and when a document has been assembled from several sources or edited across multiple revisions. Produces a severity-graded findings report and, on request, a corrected copy, never modifying the original."
version: 1.0.0
author: Andre
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [quality-control, review, qa, pre-flight, deliverable, proofreading, release-gate]
    category: quality
    related_skills: [hermes-clarifications, hermes-contract-risk, hermes-deck-builder, hermes-competitive-intel]
---

# Deliverable QC

## Purpose

Act as the last gate before a deliverable leaves the building: read the file as a sceptical client would, find what is missing, contradictory, mislabelled, or should never have been in there, and issue a clear release verdict.

## When to trigger

- The user asks for a review, a check, a QC, a pre-flight, or "is this ready to send".
- Any Hermes skill has produced a client-facing file. This skill is the final step of `hermes-clarifications`, `hermes-contract-risk`, `hermes-deck-builder`, and `hermes-competitive-intel`.
- A document was assembled from several sources, or has been through more than one revision.
- A submission deadline is close and the pack has not been checked end to end.

## Inputs

Required:

1. **The deliverable** - one file or a submission pack.
2. **Who it goes to** - client, partner, or internal. This sets how hard the confidentiality checks bite.

Optional but sharply improve the review:

3. **The requirement it answers** - the ITT instruction, submission checklist, client template, or the brief. Completeness cannot be judged without it.
4. **The previous revision** - so changes between revisions can be checked for consistency.
5. **Deadline and submission mechanics** - format, file naming, size limits, portal rules.
6. **Related deliverables in the same pack** - so cross-document consistency can be checked.

## Output

A findings report, given in conversation and as a file when the pack is large:

- **Verdict**: `RELEASE`, `RELEASE WITH FIXES`, or `HOLD`.
- **Findings table**: ID, severity, location, what is wrong, what to do.
- **Counts by severity.**
- **What was checked and what was not**, stated plainly.

On request, a corrected copy saved alongside the original with a `_QC` suffix. The original is never modified.

## Severity model

| Level | Meaning | Effect on verdict |
|---|---|---|
| **P1** | Would embarrass us, mislead the client, or breach confidentiality. Wrong party name, leaked internal position, missing mandatory section, contradictory commitment, wrong figure in a priced document. | Any P1 open means **HOLD** |
| **P2** | Visible quality defect a client would notice. Inconsistent terminology, broken formatting, stale revision block, unresolved placeholder, broken cross-reference. | **RELEASE WITH FIXES** |
| **P3** | Polish. Spacing, capitalisation drift, a clumsy sentence. | Note it, do not block |

Never soften a P1 to keep a deadline. Say what is wrong and let the user decide.

## Check families

Run all six. Report per family, not as one undifferentiated list.

### 1. Completeness

- Every section the requirement asks for is present, and answers what was asked rather than something adjacent.
- No placeholder left live: `TBC`, `XXX`, `[insert]`, `Lorem`, `?`, an empty table cell in a populated table, a yellow highlight that was never resolved.
- Every referenced attachment, appendix, annex, or drawing actually exists in the pack.
- Signature blocks, dates, revision blocks, and confidentiality lines are filled.
- Where the client issued a template or checklist, every line of it is accounted for.

### 2. Internal consistency

- Party names, project name, project number, and contract references are identical everywhere, including headers, footers, and file names.
- One terminology pair for the two sides throughout the file. Never Contractor in one table and Tenderer in the next.
- Numbers agree across the document: totals against their components, a figure in the text against the same figure in a table, a date in the schedule against the same date in the narrative.
- Cross-references resolve. Clause numbers, item numbers, and figure numbers point at something that exists and says what the reference claims.
- Units, currencies, and date formats are consistent and stated.
- Revision number and date match the revision block, the file name, and any covering note.

### 3. Cross-document consistency

When reviewing a pack rather than a single file:

- A commitment in one document is not contradicted in another. A clarification response must not concede what a qualification carves out.
- The same risk, clause, or item carries the same ID and the same wording across documents.
- The technical proposal and the commercial proposal describe the same scope.
- Nothing in the pack answers a question that a different document says is still open.

### 4. Formatting

- House style honoured for the file type. For decks, the `hermes-deck-builder` rules apply in full.
- Fonts, sizes, and colours match the branding profile. No stray pasted formatting.
- Headings follow one level structure. No skipped levels, no manual numbering fighting automatic numbering.
- Tables: headers repeat across pages, no row splits mid-cell, no column running off the page.
- Page setup: orientation, margins, page numbers, headers and footers correct on every page, including the first and any landscape section.
- No text overflow, no overlapping shapes, no content behind a master element.
- Track changes and comments resolved and removed. Hidden rows, hidden columns, hidden slides, and speaker notes checked before release.
- Document properties cleaned: author, company, title. These travel with the file.

### 5. Factual and source integrity

- Every specific figure traces to a source in the input material. Anything that cannot be traced is flagged, not silently kept.
- Anything inferred is either marked as an assumption or removed.
- Quotes from client documents match the source wording exactly.
- Standards, specifications, and regulations are cited with an edition or revision.
- No figure or party name carried over from a different project. This is the most common defect in a document built from a previous bid.

### 6. Confidentiality and audience fit

The check that matters most for a client-facing file.

- No internal pricing, margin, cost build-up, or contingency figure.
- No `restricted` record from `hermes-contract-risk`: no rationale, no risk-if-conceded, no fallback position, no escalation trigger.
- No confidential clarification, and nothing revealing a capability gap, supply chain strategy, or vessel strategy.
- No partner or consortium-internal material the partner has not cleared.
- No internal strategy commentary, and no competitor intelligence in a document going to a client who is not the intended audience.
- No stale recipient details from the document this one was copied from.
- Confidentiality marking present and correct for the audience.

## File-type specific checks

**Presentation**: render every slide to an image and inspect it. Text within bounds, no accent line under any title, titles at 2 to 4 words, master furniture present on every content slide, no hidden slides, colour tokens used consistently.

**Spreadsheet**: no `#REF!`, `#VALUE!`, `#DIV/0!`, or `#N/A` on any visible sheet. Formulas intact where they should be, values where they should be. Filters cleared, panes frozen at the header, print area and page breaks set. Macros still present if the workbook is macro-enabled. No orphaned sheets from the template. Dropdown validations still resolve against their named ranges.

**Document**: table of contents regenerated, page numbers correct, cross-references updated, no broken field codes, styles applied rather than direct formatting, headers and footers correct across sections.

**PDF**: fonts embedded rather than substituted, page order and orientation correct, bookmarks present where the pack expects them, file size within the portal limit, and text selectable rather than a flat image where searchability is required.

## Review method

1. Confirm the audience and get the requirement it answers. Without the requirement, say so and scope the review to consistency and formatting only.
2. Read the deliverable end to end once, as a client, before checking anything. First-pass impressions catch what checklists miss.
3. Run the six check families in order. Record each finding with its exact location.
4. Grade each finding. Be strict on P1.
5. Verify rather than assume: open the linked file, recompute the total, compare the two revisions.
6. Write the report. Where a fix is obvious, state the fix, not just the problem.
7. If asked to fix, apply P1 and P2 fixes to a copy with the `_QC` suffix, list every change made, and present both files.

## Report format

```
DELIVERABLE QC
File:      <name and revision>
Audience:  <client / partner / internal>
Checked:   <what was reviewed>
Not checked: <what was out of scope and why>

VERDICT: HOLD | RELEASE WITH FIXES | RELEASE
P1: n   P2: n   P3: n

FINDINGS
ID   Sev  Location            Finding                        Fix
Q01  P1   Slide 4, col 3      Competitor margin figure       Remove, internal only
Q02  P2   Sheet REGISTER r14  Owner blank                    Assign or mark TBC
```

Keep findings specific. "Section 3.2, second table, row 4" is a finding. "Some tables need work" is not.

## Tone

Direct and unsentimental. The point is to catch defects before the client does, not to be diplomatic about them. No praise padding, no "overall this is a strong document" preamble. State what is wrong, where, and what to do. If the file is clean, say it is clean and release it.

## QA checklist

- [ ] Audience confirmed before reviewing
- [ ] Requirement or template obtained, or its absence stated in the report
- [ ] All six check families run and reported separately
- [ ] File-type specific checks run for every format in the pack
- [ ] Presentation reviewed from rendered images, not from the source structure
- [ ] Every finding carries an exact location and a stated fix
- [ ] Severity graded, no P1 softened for a deadline
- [ ] Verdict stated explicitly
- [ ] Original file unmodified; corrected copy saved with the `_QC` suffix
- [ ] What was not checked is stated plainly
- [ ] No AI language, no em dashes
