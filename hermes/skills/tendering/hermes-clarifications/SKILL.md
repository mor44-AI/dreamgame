---
name: hermes-clarifications
description: "Draft, review, and manage tender clarifications across multiple rounds. Use whenever the user mentions clarifications, clarification log, RFI, raising questions to a client, missing documents in a tender, inconsistencies between tender documents, or needs to review client responses to previous clarifications. Also trigger when the user uploads tender or contract documents and asks to identify gaps, inconsistencies, or questions. Produces clarification documents in the client's required format (Word table or Excel log) and manages the multi-round lifecycle through to disposition."
version: 1.0.0
author: Andre
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [tender, clarifications, rfi, bid, contracts, epci, procurement]
    category: tendering
    related_skills: [hermes-contract-risk, hermes-deliverable-qc]
---

# Clarifications

## Purpose

Turn gaps, ambiguities, and missing documents in a tender package into a clarification log in the client's required format, and manage that log across rounds until every item is closed or converted to a qualification.

## When to trigger

- The user uploads an ITT, RFQ, contract, spec, or addendum and asks what is missing, unclear, or contradictory.
- The user mentions clarifications, clarification log, RFI, queries to the client, or a question list.
- The client has returned responses to a previous round and the log needs updating.
- Another skill (`hermes-contract-risk`) flags an item as "needs the counterparty's input before a position can be taken".

Do not trigger for stating our commercial position. That is `hermes-contract-risk`.

## Inputs

Required:

1. **Tender documents** - ITT/RFQ, contract, technical specs, price sheet, drawings, interface data, survey reports, site visit notes, and every issued addendum or clarification bulletin.
2. **Client's required format** - Word table, Excel log, or the client's own template. Provide the latest issued revision if one exists.
3. **Our scope** - supply only, engineering only, transport and installation, EPC, EPCI, services/O&M, or a defined split.
4. **Revision and round** - Rev 0 for a first round, Rev 1+ when reviewing responses.

Optional:

5. **Consortium or subcontractor split** - who owns which clarifications.
6. **Client's categories** - Technical / Commercial / Contractual, or whatever split the client uses.
7. **Branding profile** - defaults to `active_profile` in `~/.hermes/config/branding.yaml`.

## Output

- A clarification log in the client's format: `.docx` table or `.xlsx` with one tab per category.
- A structured record set (below) held in the tender workspace, so the log can be re-rendered in any format and handed to other skills.
- A summary to the user: Open/Closed count per category, plus any item flagged for conversion to a qualification.

## CRITICAL: Questions Before Starting

Ask these in a single message before drafting anything.

1. **What format does the client require?**
   - Word table (Item / Date / By / Queries-Responses), Excel log with tab-per-category threads, or the client's own template.
   - A tender can switch format between rounds. Match the latest issued revision, not the first one.

2. **What is our scope?**
   - Scope decides which gaps are ours to raise. Never raise questions on scope we do not hold.

3. **Are we bidding alone or in consortium?**
   - If joint, confirm which party owns which clarifications so nothing is double-raised.

4. **What revision is this?**
   - Rev 0 = new questions. Rev 1+ = reviewing responses, closing resolved items, raising follow-ups, adding new items.
   - Revision numbers do not always map 1:1 to rounds. Confirm the current rev of the specific file being edited and carry its date.

5. **How does the client categorize clarifications?**
   - Common splits: Technical / Commercial / Contractual, sometimes as separate files. Some clients merge Commercial and Contractual. Some add "Other" or "General".

6. **What documents are available?**
   - Issued addenda and clarification bulletins are first-class references. Later items cite them by number.

## Clarification vs. Qualification

Keep these separate. Mixing them is the most common and most damaging error.

| | Clarification | Qualification |
|---|---|---|
| Purpose | Get information or confirmation | State our position, carve out scope |
| Voice | "Please confirm...", "Please advise...", "Kindly provide..." | "We exclude...", "Our price assumes...", "Subject to..." |
| Goes in | Clarification log to the client | Proposal qualifications list, contract markup |
| Reveals | Nothing about our pricing or limits | Our commercial stance |
| Owning skill | `hermes-clarifications` | `hermes-contract-risk` |

A clarification asks. A qualification declares. If the client's answer creates a risk we cannot absorb, flag the item and hand it to `hermes-contract-risk`. It does not stay in the log as a statement of exception.

Confirm whether the client accepts qualifications as tracked changes in the contract or as a separate list before issuing.

## Structured records

Hold every item as a record. Render the client's format from the records, never the other way round. Keep IDs stable across revisions.

| Field | Notes |
|---|---|
| `id` | Category prefix + sequential number, e.g. COM-014 |
| `category` | technical / commercial / contractual / other |
| `doc_ref` | Document number, revision, clause / appendix / line item |
| `question` | The clarification text as it goes to the client |
| `raised_rev`, `raised_date` | Revision and date first issued |
| `thread` | Ordered list of `{date, by, text}` exchanges |
| `status` | open / closed / moved_to_qualifications |
| `owner_party` | Which consortium member owns it |
| `confidential` | true/false, see Confidential Tagging |
| `transferred_from` | Source category and rev, if moved |
| `related_position_ids` | Links into `hermes-contract-risk` position records |

## Lifecycle

### Stage 1: Initial identification (Rev 0)

- Read every tender document, including addenda and site visit notes.
- Identify missing documents, inconsistencies between documents, undefined parameters, ambiguous scope boundaries, unreferenced or unpopulated appendices.
- Draft each question against a specific document reference: number, revision, clause, appendix, or price-sheet line.
- Categorize each item and assign the owning party if bidding jointly.

### Stage 2: Review client response (Rev 1+)

For each existing item:

- **Satisfactory** = close. Write "Closed." in the next response row. Do not paraphrase the client's answer back.
- **Partially satisfactory** = acknowledge what is clear, raise a tight follow-up on what remains. State only what is still open, not the whole history.
- **Unsatisfactory or no response** = re-raise with sharper framing or a narrower ask.
- **New information triggers a new question** = add as a new item at the next number.
- **Response changes our commercial position** = flag for conversion to a qualification.
- **Wrong category** = transfer to the correct file or tab, tag the move, keep the thread intact.

### Stage 3: Disposition

Every item ends as **CLOSED**, **OPEN**, or **Moved to Qualifications**. No item is left without a disposition at the close of a round.

## Content taxonomy

Use as a checklist when scanning a new tender. Filter to the scope being bid. Examples are illustrative, not exhaustive.

### Engineering / design

- **Design basis inputs**: metocean, geotechnical, thermal, electrical load flow data needed before design starts. If the client is still producing an input, ask when it will be issued.
- **Specification ambiguity**: which scope or component a clause applies to.
- **Conflicting requirements**: two clauses or two documents specifying different test regimes, tolerances, or limits.
- **Design responsibility boundaries**: who designs what across each interface.
- **Standards**: referenced without a specific edition or revision.

### Installation / construction

- **Shore approach, landfall, tie-in points**: existing structures, as-built drawings, defined depth or elevation bands.
- **Burial and protection**: target depth, stable reference level, reliance on survey and risk assessment reports.
- **Rock, berm, backfill**: dimensions, grading, design loads, local regulatory requirements.
- **Crossings and interfaces**: design criteria, third-party asset interfaces.
- **Route or corridor**: permitted deviations, constraints, optimization opportunities.
- **Environmental and permitting constraints** affecting method or sequence.

### Commercial / contractual

- **Bonds and guarantees**: tender bond validity, expiry, jurisdiction; parent company guarantee scope (each member vs. lead, one instrument vs. several).
- **Contract structure**: single vs. split contracts, which entity signs which, how milestones split across them.
- **Payment**: milestone definition and allocation, whether joint bidders invoice their own scope, currency, retention.
- **Permits and licenses**: full list, who obtains what, client support obligations, status and timeline for outstanding items, unpopulated permit appendices.
- **Liability and warranty**: defects liability period where unpopulated, caps, testing-after-completion obligations.
- **Security and escrow**: arrangements and who administers them.
- **Price sheet mechanics**: unpopulated or ambiguous line items, spare parts (client stock vs. reimbursable contractor stock), quantities and how they apply, items double-counted across work packages.
- **Scope of services**: O&M or support scope too loosely defined to price (response times, duration, resourcing). Request a definition timeline or state the pricing assumptions.
- **Third-party interfaces**: responsibility for third-party agreements and our coordination role.
- **Process**: how the client wants qualifications submitted, and the submission mechanics.

## Confidential tagging

Tag an item **Confidential** when asking it would reveal our supply chain or pricing approach, a design limitation or capability gap, consortium-internal information, or intelligence we hold on competitor positioning.

Confidential items go through a separate channel or get rephrased to be competitively neutral before submission.

Reveals a constraint:
> "Our cable OD exceeds the 183mm limit specified in section 9.2."

Neutral rephrasing:
> "Please confirm whether the export cable diameter can be adjusted from the 183mm reference in section 9.2."

## Format templates

### Word table

Often split into separate Technical and Commercial files, where Commercial may also carry Contractual items.

| Column | Header |
|---|---|
| Item | Sequential number |
| Date | DD/MM/YYYY |
| By | Our side / client side |
| Queries / Responses | The clarification text |

**Thread structure**: each item opens with our question, then the client's response, then our acknowledgment or follow-up. Each exchange is a new row with its own date and "By". Leave a placeholder row for the next response. A common client instruction reads: "If the clarification is closed, write 'Closed' in this cell, otherwise expand your query here."

**"By" naming**: pick one pair from `party_terms` in `~/.hermes/config/branding.yaml` and hold it for the whole file. Match whatever the latest issued revision uses.

**Category transfer**: prefix a moved item with a tag naming its source category and revision, and keep its original thread.

### Excel log

**Tabs**: one per category. **Header block**: Project Name, Tenderer, Revision No. and Date.

| Column | Header |
|---|---|
| A | Item No. |
| B | Section / Clause |
| C | Date |
| D | Comment By |
| E | Exception / Clarification |
| F | Reason (if applicable) |
| G | Status |

Show the OPEN / CLOSED count at the top of each tab. Alternate our-side and client rows. Leave placeholder rows between items.

## Writing style

- Reference specific document numbers, revisions, clause or appendix numbers, addendum numbers, and price-sheet line items.
- State the need in one to three sentences. Do not over-explain.
- Acknowledging a response: "Closed." is enough.
- Following up: state only what remains open.
- Where stating an understanding for confirmation, label it: "We understand that... Please confirm."
- Match the client's terminology and the "By" pair already in use.
- No AI language, no em dashes, no filler.

## Tone

Professional and direct, not adversarial. These are genuine requests for information. Frame questions as enabling a correctly priced proposal, not as criticism of the tender package. On commercial points, state our understanding clearly but ask for confirmation rather than demanding. If the answer would force a carve-out, that belongs in qualifications.

## Implementation

1. Ask all mandatory questions.
2. Load the latest issued revision and match its format, "By" pair, and rev/date convention exactly.
3. Build the record set from the tender documents.
4. Render to `.docx` or `.xlsx` using the Hermes document toolset.
5. Report Open/Closed counts per category and list items flagged for qualification.
6. Hand the file to `hermes-deliverable-qc` before it goes to the client.

## QA checklist

- [ ] Client format matched exactly (column structure, file or tab split, thread layout)
- [ ] Latest issued revision used as the base
- [ ] Every item references a specific document, section, appendix, addendum, or line
- [ ] Categories correct, owning party assigned if bidding jointly
- [ ] Filtered to our scope
- [ ] No item is a qualification in disguise (no "we exclude", no "our price assumes")
- [ ] Items needing a carve-out handed to `hermes-contract-risk`, not left as exceptions here
- [ ] Category transfers tagged with source and rev
- [ ] Open/Closed counts accurate
- [ ] No confidential item included without neutral rephrasing
- [ ] Revision number, date, and "By" terminology consistent within the file
- [ ] Follow-ups state only what remains open
- [ ] No AI language, no em dashes
