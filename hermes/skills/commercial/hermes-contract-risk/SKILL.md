---
name: hermes-contract-risk
description: "Analyze contracts, RFQs, ITTs, and tender documents to produce risk registers, commercial and contractual position sheets (Heads of Terms, qualifications, deviations), and amendment drafts. Use whenever the user mentions contract risk, risk register, risk analysis, qualifications, commercial positions, Heads of Terms, HOT, term sheet, deviations list, clause-by-clause review, risk mitigation, or asks to identify risks, flags, or negotiating positions in a tender or contract. Also trigger when the user uploads a contract, ITT, or EPC document and asks for risks, qualifications, or a position. Produces Excel risk registers, Word or Excel position sheets, and structured records for ingestion into a tender workspace."
version: 1.0.0
author: Andre
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [contract, risk, register, qualifications, heads-of-terms, epci, negotiation, tender]
    category: commercial
    related_skills: [hermes-clarifications, hermes-deliverable-qc, hermes-competitive-intel]
---

# Contract Risk

## Purpose

Read a contract or tender package and produce two linked deliverables from one record set: a scored execution risk register, and a clause-referenced commercial and contractual position sheet that says what we accept, amend, or reject and why.

## When to trigger

- The user uploads a contract, ITT, RFQ, EPC/EPCI document, or Heads of Terms and asks what the risks are.
- The user asks for a risk register, qualifications list, deviations list, term sheet, or "our position on X".
- A clarification response from `hermes-clarifications` changes our commercial exposure.
- A live register needs new items loaded after a risk session.

Do not trigger for asking the counterparty a question. That is `hermes-clarifications`.

## Inputs

Required:

1. **Which deliverable** - risk register, position sheet, or both.
2. **Our role and scope** - which party are we (supplier, installer, EPCI contractor, employer), and what scope do we hold.
3. **Alone or in consortium** - if shared scope, who owns which clauses.
4. **Documents** - contract or ITT text, form of contract and edition, technical specs, interface data, schedule, scope split.

Optional:

5. **Form of contract and edition** - FIDIC Yellow/Silver, NEC, bespoke. State if amended.
6. **Key milestones, LD structure, liability cap, security instruments proposed.**
7. **Total project cost** - calibrates the impact scale. Without it, scoring is uncalibrated and must be flagged as such.
8. **Positions submitted in a prior round** - so we stay consistent across rounds.

## Output

- **Execution Risk Register** as `.xlsx` (or `.xlsm` when a macro-enabled register template is in play), scored before and after mitigation.
- **Position Sheet** as `.docx` or `.xlsx`, grouped by commercial section, two columns minimum: Contract Clause Reference | Position.
- **Structured records** persisted to the tender workspace with stable IDs and populated cross-references.
- Two renderings of each: an internal working version, and a counterparty-facing version with restricted content filtered out.

## Two deliverables, do not confuse them

| | Execution Risk Register | Position Sheet |
|---|---|---|
| Question it answers | What could go wrong in delivery, how bad, what we do about it | What contract terms do we accept, amend, or reject, and why |
| Keyed by | Category code + sequential number | Contract clause reference, "No corresponding clause", or "General" |
| Organised by | Lifecycle category (ENG, OPS, FAB) | Commercial section (I to V below) |
| Scored | Yes, probability x cost x schedule | No, it is a stated position |
| Example item | "Soil data not frozen, may force burial redesign" | "Delay LDs capped, sole remedy for delay" |

If the user uploads a HOT or term sheet, or asks for "our position on X", produce the position sheet. If they ask "what are the risks", produce the register. When in doubt, produce both and link them.

## CRITICAL: Questions Before Starting

Do not start until the four required inputs above are answered. Ask upfront in a single focused message. Do not raise risks or positions on scope we do not hold, unless it is an interface to ours.

This skill is tender-, client-, and contractor-agnostic. Never hardcode party names, project names, contract values, or commercial figures. Take all of those from the documents in front of you. Branding for the rendered output comes from `~/.hermes/config/branding.yaml`, not from the analysis.

## Structured records

Both deliverables render from records. Keep field names stable. Flag any field you add.

### Risk / opportunity record

| Field | Notes |
|---|---|
| `id` | Category code + sequential number, e.g. ENG-03 |
| `category` | One of the category codes below |
| `type` | risk / opportunity |
| `status` | open / closed |
| `restricted` | true if held back from counterparty-facing versions |
| `title` | 2 to 8 words |
| `cause` | What creates the risk. Factual, cites document and section |
| `consequence` | What happens if it materialises |
| `prob_before`, `cost_before`, `sched_before` | Very Low to Very High |
| `level_before` | From the probability x impact matrix |
| `strategy` | mitigate / accept / avoid / transfer |
| `action_plan` | Specific, dated or milestone-tagged |
| `owner` | Person or function responsible |
| `prob_after`, `cost_after`, `sched_after`, `level_after` | Residual |
| `related_position_ids` | Positions this risk drives |

### Position record

| Field | Notes |
|---|---|
| `id` | Section + sequential, e.g. III-07 |
| `section` | One of the five sections below |
| `clause_ref` | Clause number, "No corresponding clause", or "General" |
| `topic` | Short title, e.g. "Limitation of Liability" |
| `position` | The stated position, as the counterparty would read it |
| `position_type` | Controlled vocabulary below |
| `priority` | must_have / should_have / nice_to_have |
| `standard_position` | Playbook default wording |
| `acceptable_range` | What we can agree without escalation |
| `escalation_trigger` | The condition forcing internal sign-off |
| `rationale` | Why we take it |
| `risk_if_conceded` | Exposure if we give it up |
| `fallback` | Next acceptable positions, in priority order |
| `variation_trigger` | true/false, does this create a Variation Order entitlement |
| `commercial_impact` | Qualitative or priced, where known |
| `status` | proposed / agreed / rejected / open |
| `restricted` | true/false |
| `owner` | Person or function responsible |
| `related_risk_ids` | Risks this position mitigates |

The `restricted` flag is how one record set serves both audiences. For a counterparty-facing render, filter out `restricted = true` and drop `rationale`, `risk_if_conceded`, `fallback`, `standard_position`, `acceptable_range`, and `escalation_trigger`. This is a rendering choice at output time, not two datasets.

### Playbook model

`standard_position`, `acceptable_range`, and `escalation_trigger` are the playbook: the term we prefer, the band we can agree without sign-off, and the line that forces escalation. Keep them tender-agnostic. Measure each clause against the playbook and set `priority` and `status` from the gap:

- At or better than `standard_position` -> note, no action.
- Within `acceptable_range` -> negotiate, usually `should_have`.
- Outside the range, or hits an `escalation_trigger` -> escalate, usually `must_have`.

### Negotiation strategy view

`priority` drives the plan. Lead with `must_have`. Trade `nice_to_have` concessions to secure `should_have` wins. Never concede a `must_have` without escalation. Render a strategy summary grouped by priority on request.

### Position type (controlled vocabulary)

`risk_allocation`, `variation_trigger`, `cap_or_limit`, `indemnity`, `payment_or_security`, `reliance_information`, `condition_precedent`, `schedule_or_completion`, `termination_suspension`, `insurance`, `governing_terms`, `compliance_sanctions`.

## Position sheet structure

### Sections

Map the tender's clauses into these.

| # | Section | Covers |
|---|---|---|
| I | Financial and Security | Price basis, payment milestones, profit and overhead, fuel, indexation, emission schemes, taxes and customs, performance and warranty bonds, parent guarantees, direct agreement |
| II | Obligations and Execution | Reliance on employer's requirements, design scope split, rely-upon site data, unforeseeable conditions, execution obligations and reasonable-endeavours mechanisms, free-issue material, contractor's equipment, commencement, cooperation with other parties, change of law, permits, third-party coordination |
| III | Taking-Over, Delay, Suspension, Termination, Variations, Claims | Sectional take-over, tests on completion, taking-over certificate, site access, delay and liquidated damages and caps, weather downtime, document review cycles, equipment availability dates, variation orders, suspension, termination, sanctions, force majeure |
| IV | Care of the Works, Liability, Defects, Insurance | Indemnity regime such as knock-for-knock, pollution, third parties, consequential loss exclusion, limitation of liability, defects notification period, defect definition and serial defects, cost of remedying defects, construction all-risk insurance, marine and P&I insurance, marine warranty surveyor |
| V | Miscellaneous | Conditions precedent, form of contract, agreement vs. deed, governing law, notice periods, dispute resolution |

### Layout

Two-column table per section: **Contract Clause Reference | Position**. Group rows under section headers. For the working version add `rationale`, `risk_if_conceded`, `fallback`, `status`, `owner`. Drop those columns and all restricted rows for the counterparty-facing version.

### Common position levers

Use as a checklist of what to take a position on. Set actual values, caps, and percentages from the tender in front of you, never from memory or a prior deal.

- **Security**: performance bond and warranty bond values, parent company guarantee, employer payment security.
- **Pricing**: lump sum vs. rates, mark-up where rates are not agreed, indexation, fuel adjustment, emission-scheme and tax pass-through.
- **Reliance**: which information is rely-upon (site and soil data), and the consequence of it being wrong.
- **Design split**: what we design vs. what the employer is responsible for.
- **Variation triggers**: differing site conditions, weather beyond the priced basis, employer delay or hindrance, suspension, change of law, MWS demands beyond good industry practice, cooperation beyond scope.
- **Delay**: LD basis, the cap, and whether LDs are the sole remedy.
- **Liability**: overall cap, exclusion of consequential and indirect loss, indemnity regime.
- **Defects**: notification period and extensions, defect definition, serial defects, exclusions such as seabed mobility, cost sharing during root-cause investigation.
- **Insurance**: who provides CAR, named-assured and waiver-of-subrogation requirements, P&I premium carve-outs.
- **Conditions precedent and governing terms**: vessel and resource availability, permits, board approval, form of contract and edition, governing law, dispute resolution tiers.

When a position deviates from the unamended clause, cite the clause and state the deviation so the counterparty sees exactly what changed.

## Risk register structure

**Columns**: A CAT, B No., C R/O, D Status, E Restricted, F Title, G Cause/Description, H Consequence, I-K Before (Prob/Cost/Sched), L Level, M Strategy, N Action Plan, O Owner, P-R After, S Level After.

For a counterparty version, drop Status, Owner, and all restricted rows.

**Sheets**: FRONTPAGE (criteria, project value, rating definitions), Scoring Guide, Contingency.

**Category codes**: TEN Tender, PMT Project Management, ENG Engineering, SCM Supply Chain, FAB Fabrication, LOG Logistics, OPS Operations, COM Commercial/Contractual, HSE HSE/Environmental.

**Restricted flag**: set true when disclosure would reveal cost or pricing strategy, a consortium partner weakness, supply chain or vessel strategy, or an internal capability gap.

### Working from an existing register template

When the user has a macro-enabled register template, copy it and populate it. Do not rebuild the workbook and do not write VBA. Open with `keep_vba=True` and save as `.xlsm`, or a binary copy where no formatting edits are needed. Set the total project cost on the front page so the impact thresholds recalculate; never type currency bands by hand. Leave any macro-generated contingency sheet empty for the user to generate.

## Linking records

A risk and a position are two views of the same exposure.

- When a risk is best handled by a contract term, create the matching position and cross-reference both ways.
- When a position is agreed, update the linked risk's residual rating or close it.
- Example: ENG risk "soil data may be wrong" links to a Section II position "site and soil data treated as rely-upon; differing conditions are unforeseeable and trigger a Variation". The position is the mitigation.

This linkage is the main thing the tender workspace needs from this skill. Keep IDs stable and cross-references populated.

## Content rules

### Where each thing belongs

- A scored, manageable delivery exposure -> risk register.
- A stance on a contract term -> position sheet. Do not score these.
- A missing document or genuine ambiguity needing the counterparty's input -> `hermes-clarifications`, flagged so it becomes a position once answered.

### Read the whole contract before flagging

Clauses interact. Score and position on the net risk allocation, not each clause alone. An uncapped indemnity is partly offset by a liability cap. A strong Variation regime offsets a tight schedule. A weak payment-security position is worse when termination-for-convenience terms are also thin. Read the full document, then assess how terms combine before setting scores and priorities.

### What not to include

1. No assumptions beyond the documents. If the spec states a value, use it. Flag uncertainty, do not invent.
2. No risks or positions outside our role and scope.
3. No party names, project names, or figures carried over from other tenders.
4. In a counterparty-facing render, no rationale, risk-if-conceded, fallback, or restricted items.
5. Write like an engineer or commercial lead, not a consultant.

### What to include

1. Genuine technical interface uncertainties.
2. Risk-allocation positions, caps, indemnities, Variation triggers.
3. Items the counterparty must act on: information they provide, decisions they make.
4. Opportunities, not just risks.
5. Specific references: clause number, spec section, drawing, interface data ID.

## Scoring discipline

Five-level scale. Separate cost and schedule impact. HIGH is rare. Do not inflate scores to look comprehensive. Bands are configurable per project on the front page and calibrated to contract value. Defaults:

| Level | Cost impact (% of contract value) | Schedule impact | Probability |
|---|---|---|---|
| Very Low | < 0.5% | < 1 week | Remote, no precedent |
| Low | 0.5 to 1% | 1 to 2 weeks | Unlikely, limited precedent |
| Medium | 1 to 2% | 2 to 4 weeks | Possible, some precedent |
| High | 2 to 4% | 1 to 2 months | Likely, clear precedent |
| Very High | > 4% | > 2 months | Near certain on current terms |

If total project cost is unknown, score qualitatively and state on the front page that the cost bands are uncalibrated.

## Implementation

1. Ask the mandatory questions.
2. Read the full contract before scoring or positioning anything.
3. Build the record set. Populate cross-references as you go.
4. Render the register and the position sheet using the Hermes spreadsheet and document toolsets, applying the active branding profile.
5. Produce both the working and counterparty-facing versions where the user needs an external file.
6. Hand every counterparty-facing file to `hermes-deliverable-qc` before release.

## QA checklist

- [ ] Correct deliverable produced (register, position sheet, or both)
- [ ] Every item within our role and scope, interfaces excepted
- [ ] Every risk cites a document and section; every position cites a clause reference
- [ ] No party names, values, or positions carried over from another tender
- [ ] Cross-references populated in both directions
- [ ] Restricted items flagged, and filtered out of the counterparty version
- [ ] Counterparty version drops rationale, risk_if_conceded, fallback, standard_position, acceptable_range, escalation_trigger
- [ ] Scores calibrated to contract value, or the front page states they are not
- [ ] HIGH and VERY HIGH used sparingly and justified
- [ ] Residual ratings set for every mitigated risk
- [ ] Opportunities present, not only risks
- [ ] Macros intact if a macro-enabled template was used
- [ ] Priority set on every position, must_have items identified
- [ ] No AI language, no em dashes
