---
name: hermes-deck-builder
description: "Build branded PowerPoint decks from a corporate template, following the house presentation style guide. Use whenever the user asks for a presentation, deck, slides, pitch, board pack, or client-facing PPTX, or when another skill needs to produce a slide output. Provides the slide archetypes (comparison tables, scorecards, timelines, bar charts, three-panel cards, two-column splits) that other Hermes skills call. Also trigger when the user asks to restyle, rebrand, or clean up an existing deck. Always start from the branding profile's template so logos, colour bar, and master elements are inherited rather than redrawn."
version: 1.0.0
author: Andre
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [presentation, pptx, slides, deck, branding, template, powerpoint]
    category: presentations
    related_skills: [hermes-competitive-intel, hermes-deliverable-qc]
---

# Deck Builder

## Purpose

Produce a branded PPTX that looks like it came from the company template, by cloning the corporate slide master and filling defined archetypes, never by redrawing brand elements in code.

## When to trigger

- The user asks for a presentation, deck, slides, pitch, board pack, or client update in PPTX.
- Another skill needs a slide deliverable. `hermes-competitive-intel` calls this skill for every deck it produces.
- The user has an off-template deck and wants it rebranded or cleaned up.

## Inputs

Required:

1. **Audience and purpose** - internal, client-facing, or board. This decides what can go on a slide at all.
2. **Content** - the substance of each slide, or the upstream skill's record set.
3. **Branding profile** - defaults to `active_profile` in `~/.hermes/config/branding.yaml`. Supplies the template path, layout names, fonts, and colour tokens.

Optional:

4. **Client name** - for the confidentiality line on the title slide.
5. **Slide count or running order** - if the user has a structure in mind. Otherwise derive it from the content.
6. **Date** - defaults to today.

## Output

- A single `.pptx` at the profile's slide size, built on the corporate master.
- Rendered page images used for visual QA before the file is handed over.
- A short note to the user listing every value left as a placeholder and every assumption highlighted in yellow.

## Slide count is not the deliverable

Do not target a number of slides. Build the number the content needs, then cut. A deck that says the same thing in six slides as in ten is the better deck. Where an upstream skill defines a running order, follow it; otherwise let the content set the length.

## Deck classes

Two classes, different rules. Ask which one you are building if it is not obvious from the request.

**Working deck** - kick-off, project review, internal status, technical walkthrough. The audience needs to find things. Titles are descriptive and name the scope, phase, or register: `Subsea Equipment Scope - SURF`, `Key Challenges and Mitigation Plan`, `Deliverables Overview - C/T Appendix Register`. A title may carry the headline finding when that is the point of the slide: `Vessel Register - 35 identified, 4 likely candidates`. Dense tables and multi-panel layouts are expected.

**External positioning deck** - competitive intelligence, threat assessment, client-facing pitch. The audience reads it once, in a room, while someone talks. Titles run tight, two to four words, no subtitle. Density is capped hard.

Do not apply one class's rules to the other. A kick-off deck with two-word titles is unusable as a reference document; an intelligence deck with descriptive titles reads as a report someone pasted onto slides.

## Start from the template, never rebuild it

The slide master already carries the logo, the colour bar, and the corner rectangle. Copy the template file to the working directory and delete its placeholder slides while keeping the master and layouts intact. Then add slides using the layout names from the branding profile:

| Role | Purpose |
|---|---|
| `title` | Photo background plus overlay panel |
| `content` | White background, title and body area |
| `closing` | Full-bleed photo, closing line |

**Resolve layouts by name, never by index.** Template files accumulate layouts over time, and a single layout added at the front shifts every index after it. The same corporate master has been seen with the title layout at index 1 in one file and index 0 in another, with content and closing shifted to match. Index-addressed code renders onto the wrong layout silently, with no error. Look the layout up by name and fail loudly if it is not found.

Never add a logo, colour bar, or accent rectangle by code. Never insert an image to replicate a brand element. If the profile has no template (`pptx_template: null`), build plain white slides using the profile's fonts and colours, and tell the user no master was available.

## Presentation style guide

These rules apply to every deck, whichever archetype is in use.

1. **Titles follow the deck class.** Two to four words on an external positioning deck. Descriptive, naming the scope or the finding, on a working deck. Never a generic label that could sit on any slide in the deck.
2. **Title typography comes from the profile**: title font, title size, bold, and the `primary` colour. Do not deviate per slide.
3. **Never draw an accent line under a title.** A rule under a heading is the clearest tell of a machine-generated slide. Separate the title from the body with whitespace or a background fill.
4. **Density follows the deck class.** Three to four bullets per column on an external deck; if more is needed, it is two slides. A working deck carries the table it needs, but every row must be legible at projection size. Shrinking type to fit is a decision not to be read.
5. **One idea per slide.** If the title needs "and", split it.
6. **Numbers**: use `XXX`, `?`, or `TBC` for anything unconfirmed, and apply the `assumption` highlight. Never fabricate a specific figure to fill a gap.
7. **Highlight assumptions in yellow.** Anything inferred rather than sourced carries the `assumption` colour so the reader can see the difference at a glance.
8. **Tone is factual, not alarmist.** Present, do not prescribe. No italic opinion sentences under a chart.
9. **No source disclaimers on slides.** No "[est.]", no "[unverified]", no "verified from annual reports". If a figure is not solid enough to state, use a placeholder.
10. **Minimise text boxes.** Merge related text into one box. Every extra box is another thing that drifts out of alignment.
11. **Colour carries meaning, consistently.** `high` / `medium` / `low` for severity, `ours` for our position, `positive` for a favourable fact. Do not use them decoratively.
12. **No strategy content in an external-facing deck.** Internal positioning stays in the conversation or in an internal-only deck.
13. **No AI language, no em dashes, no filler.** Write as a project lead would write for a client meeting.
14. **Everything inside its bounds.** No overflow, no shape overlapping a master element.

## Slide archetypes

Compose decks from these. Each is defined so any calling skill gets the same result.

### 1. Title slide

Template photo background and overlay panel. Project or subject name large, purpose line beneath, date, and the profile's confidentiality line with the client name filled in. Where the deck has clear sections, add numbered section tabs along the bottom.

### 2. Content slide

White background, master furniture inherited. Title in profile typography, body area for tables, bullets, or a chart.

### 3. Comparison columns

One column per entity, ordered by whatever the slide ranks on. Coloured column header per entity. Three to four rows maximum. Separate columns with cell fills, not rules. Close each column with a short labelled box.

### 4. Horizontal bar chart

For capacity, cost, or duration comparisons. Dashed threshold line where a requirement exists. Bars coloured against the threshold using `positive` / `medium` / `high`. Annotations to the right of each bar, not inside it. Footnotes carry nuance rather than a caveat sentence in the body.

### 5. Scorecard

Criteria as rows, entities as columns, ratings in the cells. Filled and empty stars (U+2605 and U+2606) on a five-point scale, with a one-line descriptor under each rating. Our column carries the `ours` border. Close with an overall summary row.

### 6. Two-column split

Two headed columns with a background fill on each header, divided by a rectangle rather than a rule. Entries in a consistent order across both columns. Yellow highlight on assumptions. Close with a single bottom callout.

### 7. Three-panel cards

Equal-width rectangles with coloured header fills, body text beneath. Use `positive` / `medium` / `high` to grade the panels. Two to four bullets each.

### 8. Timeline

Horizontal, milestones marked, phases colour-coded, today marked. Milestone labels above and below alternately so they do not collide.

### 9. Closing slide

Template closing layout, closing line in the profile's primary colour.

## Implementation

1. Resolve the branding profile and read the template.
2. Read the Hermes presentation toolset documentation before writing any generation code.
3. Copy the template, clear its placeholder slides, keep the master and layouts.
4. Add slides by layout index and fill the archetypes.
5. Render every slide to an image and inspect it. Fix overflow, collisions, and stray accent lines before delivering.
6. Hand the file to `hermes-deliverable-qc` when it is going to a client.

## QA checklist

- [ ] Built from the profile's template, not reconstructed
- [ ] Logos, colour bar, and corner rectangle come from the master, not from code
- [ ] No image inserted to replicate a brand element
- [ ] Title typography matches the profile on every content slide
- [ ] Layouts resolved by name, not by index
- [ ] Deck class identified, and its title and density rules applied
- [ ] No accent line under any title
- [ ] Nothing shrunk below legible size to make it fit
- [ ] Assumptions and unconfirmed values carry the yellow highlight
- [ ] No source disclaimers, no "[est.]" tags
- [ ] No fabricated figures; placeholders used instead
- [ ] Colour tokens used for meaning, not decoration
- [ ] No strategy slides in an external-facing deck
- [ ] Text boxes merged where possible
- [ ] Visual QA done from rendered images, no overflow or collisions
- [ ] No AI language, no em dashes
