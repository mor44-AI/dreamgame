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
3. **Branding profile** - defaults to `active_profile` in `~/.hermes/config/branding.yaml`. Supplies the template path, layout indices, fonts, and colour tokens.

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

## Start from the template, never rebuild it

The slide master already carries the logo, the colour bar, and the corner rectangle. Copy the template file to the working directory and delete its placeholder slides while keeping the master and layouts intact. Then add slides by layout index from the branding profile:

| Role | Purpose |
|---|---|
| `title` | Photo background plus overlay panel |
| `content` | White background, title and body area |
| `closing` | Full-bleed photo, closing line |

Never add a logo, colour bar, or accent rectangle by code. Never insert an image to replicate a brand element. If the profile has no template (`pptx_template: null`), build plain white slides using the profile's fonts and colours, and tell the user no master was available.

## Presentation style guide

These rules apply to every deck, whichever archetype is in use.

1. **Titles are 2 to 4 words.** No subtitles, no explanatory phrases, no punctuation carrying meaning.
2. **Title typography comes from the profile**: title font, title size, bold, and the `primary` colour. Do not deviate per slide.
3. **Never draw an accent line under a title.** A rule under a heading is the clearest tell of a machine-generated slide. Separate the title from the body with whitespace or a background fill.
4. **Density**: three to four bullets per column, maximum. If more is needed, the slide is really two slides, or the content belongs in a document.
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
- [ ] Titles are 2 to 4 words
- [ ] No accent line under any title
- [ ] Three to four bullets per column, maximum
- [ ] Assumptions and unconfirmed values carry the yellow highlight
- [ ] No source disclaimers, no "[est.]" tags
- [ ] No fabricated figures; placeholders used instead
- [ ] Colour tokens used for meaning, not decoration
- [ ] No strategy slides in an external-facing deck
- [ ] Text boxes merged where possible
- [ ] Visual QA done from rendered images, no overflow or collisions
- [ ] No AI language, no em dashes
