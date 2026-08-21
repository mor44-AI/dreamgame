---
name: hermes-competitive-intel
description: "Map rival consortia bidding a tender and produce a branded competitive intelligence deck. Use whenever the user mentions competitor analysis, competitive intelligence, CI deck, consortium mapping, rival bidders, threat assessment, vessel or asset comparison, pricing posture, local presence, or scoring competitors against the client's evaluation criteria. Also trigger when the user asks who else is bidding, how we compare, or asks to compare cable suppliers, installation contractors, or EPCI consortia for a named project. Produces a client-presentable deck plus a structured competitor record set."
version: 1.0.0
author: Andre
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [competitive-intelligence, tender, consortium, benchmarking, epci, bid-strategy, deck]
    category: intelligence
    related_skills: [hermes-deck-builder, hermes-contract-risk, hermes-deliverable-qc]
---

# Competitive Intelligence

## Purpose

Map the consortia bidding against us on a tender, benchmark them on the assets and criteria the client actually scores, and render the result as a branded, client-presentable deck with no internal strategy in it.

## When to trigger

- The user names a tender and asks who else is bidding, or how we compare.
- The user mentions competitive intelligence, a CI deck, consortium mapping, threat assessment, or a competitor scorecard.
- The user asks to compare vessels, fleets, factories, local presence, or pricing posture across bidders.
- A bid review needs a competitor view before pricing is locked.

## Inputs

Required:

1. **Project name and key parameters** - scope, technical drivers (voltage, route length, water depth, product weight), and timeline.
2. **Competing consortia** - who is bidding, and the pairing within each consortium (supplier plus installer).
3. **Client evaluation criteria** - what the client actually scores on. Ask; do not assume a generic list.

Optional but usually decisive:

4. **Asset data** - the key vessels, factories, or plant per consortium, with the capacity figure that matters for this tender.
5. **Internal intelligence** - relationships, past project experience, local partners, resource availability. This is the part Hermes cannot know.
6. **Branding profile and client name** - defaults to `active_profile` in `~/.hermes/config/branding.yaml`.

## Output

- A branded `.pptx` deck rendered through `hermes-deck-builder`.
- A structured competitor record set retained in the tender workspace, so the deck can be regenerated as intelligence improves.
- An explicit list, given to the user in conversation, of every gap where internal intelligence was missing and a placeholder was used instead.

## Flag what you do not know

This is the rule that decides whether the deck is worth anything. Hermes does not hold the user's relationships, partner history, or resource availability. Where a fact is needed and not held, say so and ask. Never fill a gap with analytical speculation, and never dress an inference as a finding. Unconfirmed values go in as placeholders with the yellow assumption highlight.

## Deck structure

Sections, not a fixed slide count. Build the slides each section needs and cut anything that does not earn its place. Where the user supplies a reference deck, match its running order.

### Title

Project name, "Competitive Intelligence and Threat Assessment", date, and the profile's confidentiality line with the client filled in. Numbered section tabs along the bottom showing the running order.

### Competing consortia

One column per consortium, ordered by threat level. Column header carries the threat level using the profile colour tokens: `high`, `medium`, `low`, and `ours` for our own consortium. Under the header, the consortium name, then the assets it would deploy with the capacity figure and current status of each, then a coloured capacity callout.

Close each column with a neutral **key point** box. Label it "key point", never "key risk".

No financial rows: no revenue, no EBITDA, no backlog. No source disclaimers.

**Consortium naming**: product supplier first, then installer.

### Asset capacity against requirement

A horizontal bar chart of each consortium's key asset against the parameter the tender turns on. Dashed threshold line at the required figure. Bars coloured against the threshold. Annotate to the right of each bar with the operational consequence, for example the number of joints implied. Use footnotes for nuance rather than a caveat sentence in the body. Close with a single callout stating the client's stated preference.

### Pricing posture

Three tiers, budget leader through mid-range to premium, as three panels graded `positive`, `medium`, `high`. Two to four short factual statements per tier.

No cost estimates. No currency-per-kilometre figures, no percentage ranges, no "[est.]" tags. Pricing posture is about behaviour and positioning, not numbers. The bottom callout carries the user's own strategic read, supplied by the user and quoted, not invented.

### Local presence

One column per relevant jurisdiction. Consortium entries in a consistent order across columns, our consortium first. Accent bars matching each consortium's threat colour. Yellow highlight on anything unconfirmed. Close with a callout on our own position.

This section depends almost entirely on internal intelligence. Ask for it explicitly: local entities, government and agency relationships, yard or port arrangements, named past projects in country.

### Evaluation criteria scorecard

Criteria as rows, consortia as columns, five-point star ratings in the cells with a one-line descriptor under each. Our column carries the `ours` border. Overall summary row at the bottom.

Criteria must be the client's actual evaluation criteria. Ask for them. A scorecard against invented criteria is worse than no scorecard.

### Closing

Template closing layout.

## Never include

- Threat scenario analysis, meaning "if X wins" narratives with strengths and risks.
- Strategic bid positioning or imperatives. Internal strategy stays in the conversation or in a separate internal-only pack.
- Financial summary comparisons: revenue, EBITDA, backlog, market share.
- Source verification disclaimers of any kind.
- Anything sourced from a confidential clarification or a partner-restricted record. Cross-check against `restricted` items in `hermes-contract-risk` before a slide goes in.

## Structured records

| Field | Notes |
|---|---|
| `consortium_id` | Short stable key |
| `members` | Ordered list, supplier first, then installer |
| `threat_level` | high / medium / low / ours |
| `assets` | List of `{name, type, capacity, unit, status, source}` |
| `pricing_tier` | budget / mid / premium |
| `local_presence` | Per jurisdiction: `{entity, relationships, past_projects, confirmed}` |
| `criteria_scores` | Per client criterion: `{score_1_to_5, descriptor, confirmed}` |
| `key_point` | One neutral sentence for the consortium column |
| `gaps` | Every field where internal intelligence is missing |

Anything with `confirmed: false` renders with the yellow assumption highlight, and appears in the gap list given to the user.

## Content rules

1. Titles are 2 to 4 words. No subtitles.
2. Three to four bullets per column, maximum.
3. Placeholders for unconfirmed figures. Never fabricate a specific number.
4. Factual, not alarmist. Present, do not prescribe.
5. Let the data speak. No analytical commentary sentences.
6. No source disclaimers.
7. Flag missing intelligence to the user rather than inventing filler.
8. Yellow highlight on every assumption.
9. All branding, colour, and typography rules come from `hermes-deck-builder`.
10. No AI language, no em dashes.

## Implementation

1. Gather the required inputs. Ask for the client's actual evaluation criteria and for internal intelligence explicitly.
2. Build the competitor record set. Mark every unconfirmed field.
3. Call `hermes-deck-builder` with the running order above and the active branding profile.
4. Run the deck-builder visual QA from rendered images.
5. Give the user the gap list alongside the file.
6. Hand the deck to `hermes-deliverable-qc` before it goes to the client.

## QA checklist

- [ ] Every consortium named with supplier first, then installer
- [ ] Threat colours applied consistently, our consortium marked with the `ours` token
- [ ] Key point boxes worded neutrally, not as risks
- [ ] No financial summary rows anywhere in the deck
- [ ] No cost estimates or percentage ranges in the pricing section
- [ ] Scorecard criteria are the client's own, confirmed by the user
- [ ] Star ratings render correctly and every rating has a descriptor
- [ ] Every unconfirmed item highlighted yellow and listed in the gap report
- [ ] No content sourced from a confidential clarification or restricted record
- [ ] No threat scenarios, no strategy slides, no source disclaimers
- [ ] Deck-builder QA checklist passed in full
- [ ] No AI language, no em dashes
