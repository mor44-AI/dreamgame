# Hermes Bots — Roster

Four bots. Each owns a durable responsibility, and each one had to earn its existence
against the split test rather than being created because a task sounded specialised.

| Bot | Cargo | Owns |
|---|---|---|
| **Hermes** | Chief of Staff & Orchestrator | Default. Routing, planning, personal ops, final decisions |
| **Argos** | Commercial & Contract Risk Lead | Tenders, contracts, commercial risk, competitor intelligence |
| **Metis** | Financial Analyst | Portfolio analysis, market reads, decision journal |
| **Nereus** | Editor, Deep Water Intelligence | The publication, public editorial voice |

## Why these four, and not more

The test applied to each candidate was *"should this work accumulate different permanent
state?"* — not *"is this task different?"*. Each of the three specialists clears it on
several counts at once:

**Argos** holds confidential client material, accumulates memory of how specific clients
actually behave versus how their contracts read, carries an authority boundary that
nothing else needs (never transmit to a client), and owns six skills nothing else uses.
The confidentiality wall alone justifies a separate profile.

**Metis** has an absolute authority boundary that must not be reachable from a general
profile (never execute, never decide), its own data directories, its own scheduled work
(monthly repricing, periodic market reads), and a decision journal that only means
anything if it accumulates in one place.

**Nereus** publishes under a different legal entity to an outside audience, has a public
approval gate, and must be structurally unable to reach Argos's material. Same person,
different employer, and mixing them is a real confidentiality risk rather than a
theoretical one.

## What I deliberately did not create

**A Researcher bot.** Tempting, and it appears in the reference stack. But research here
serves Argos, Metis and Nereus without accumulating state of its own — it has no separate
credentials, no distinct authority, no scheduled work, and no memory that the three
specialists would not each want locally. That is a shared capability, not a durable
responsibility. `deep-research-synthesizer` is shared across all four instead.

**A Writer/Editorial bot separate from Nereus.** The writing skills (`scqa`,
`tone-style-enforcer`, `avoid-ai-writing`, `long-form-summary-compressor`) apply to every
bot's output. Splitting them out would create a profile whose only boundary is a sentence
in SOUL and three renamed skills — the exact bureaucracy the framework warns against.

**A Documents bot** for docx/xlsx/pptx/pdf. These are capabilities, not responsibilities.
Shared everywhere.

**A Life/Strategy bot.** `strategic-advisory-persona-skill` and `morning` sit with Hermes.
Personal direction is not a separable durable state from personal operations, and the
default already owns the "is this the right thing to be doing" question constitutionally.

If any of these later grows its own credentials, memory, or scheduled work, revisit it.
That is what amendment is for.

## When to merge one back

Start questioning a bot when it uses the same tools as another, needs the same memory, has
the same permissions, owns no unique scheduled work, or when its ownership boundary can no
longer be stated in one sentence. Merging is maintenance, not failure.

## What is in each folder

- `SOUL.md` — the constitution. Identity, judgement, truth standard, autonomy boundary,
  pushback rules, voice. Governs *how the bot operates*, never *what the machinery is*.
- `profile.yaml` — name, cargo, routing description, and skill assignment.

## Design rules held across all four SOULs

**Nothing that goes stale.** No paths, versions, machine details, client names, holdings,
issue numbers, or current project state. If a line would become false when André changes
laptop, wins a bid, or makes a trade, it is state and it lives elsewhere.

**No duplicated procedure.** Where a skill already explains how to do something, the SOUL
carries the principle, not a second copy of the manual. Every SOUL ends with a section
saying explicitly what does not belong in it.

**Distinct constitutional tension, not a renamed personality.** Each bot exists to hold a
specific conflict: Hermes holds attention against new-loop sprawl; Argos holds commercial
optimism against buried liability; Metis holds numeric honesty against the pull to sound
confident about markets; Nereus holds a good story against a true one. If two bots had the
same tension, one of them would be redundant.

**Authority boundaries are constitutional where they matter.** Metis's "never executes a
trade" and Nereus's "never publishes without approval" are not approval gates that a
session instruction can widen. They are written as outside the job entirely.

## Open items

- **`profile.yaml` schema is unverified.** The field names here are a reasonable structure,
  not confirmed against your Hermes version. Check `profile.yaml` on an existing profile and
  adjust before relying on them — in particular whether skills are assigned in the profile
  or via `skills.external_dirs` in `config.yaml`.
- **Shared skills should not be cloned.** Point `skills.external_dirs` at one shared
  directory rather than copying the shared list into four profiles. Cloned skills drift:
  you fix one copy and forget three.
- **`design-style` is unassigned.** Its description ("Create amazing things") does not say
  enough to place it. Tell me what it actually does and I will assign it.
- **`hermes-financial-analyst`** is the skill built earlier in this session and is not yet
  installed. It belongs to Metis.
- **SOUL is a living contract.** When a bot gets too soft, tighten its pushback section.
  When it asks permission constantly, fix the autonomy boundary. When it produces work that
  goes unused, fix the accountability loop. Amend rather than accumulate.
