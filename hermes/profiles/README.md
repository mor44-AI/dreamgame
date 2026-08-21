# The tender desk: five bots

Five Hermes profiles, each owning a durable responsibility on Andre's tender
desk. Named after the Greek figures whose job each one is. Rename any of them by
changing `display_name` in its `profile.yaml`; nothing else depends on the name.

| Bot | Role | Owns | Skill |
|---|---|---|---|
| **Iris** | Tender Clarifications Officer | What we ask the client, and the log across every round | `hermes-clarifications` |
| **Themis** | Contract Risk and Commercial Position Lead | The playbook, positions, the risk register, the restricted line | `hermes-contract-risk` |
| **Calliope** | Presentation and Deck Lead | The masters, house style per deck class, every slide | `hermes-deck-builder` |
| **Argus** | Competitive Intelligence Analyst | The competitor knowledge base across tenders | `hermes-competitive-intel` |
| **Momus** | Deliverable QC and Release Gate | The verdict on anything leaving the building | `hermes-deliverable-qc` |

Iris carries messages between parties. Themis is law and counsel. Calliope is
the muse of eloquence. Argus is the watchman with a hundred eyes. Momus is the
god of criticism, who was thrown off Olympus for it.

## What lives where

Following the constitution model:

- **`SOUL.md`** governs how the bot operates: identity, stance, truth standard,
  autonomy boundary, pushback rules, accountability, voice. Nothing in it goes
  stale when a tender closes or a machine changes.
- **`profile.yaml`** is routing: role, one-paragraph description, what it owns,
  what it does not own, which skills it loads.
- **Skills** hold procedure: formats, taxonomies, schemas, checklists.
- **Branding config** holds colours, fonts, templates, party terminology.
- **Project state** holds tenders, clients, values, deadlines. None of it in
  SOUL.

The test applied to every line of every SOUL here: *if this became false when a
tender closed or a template changed, it was never identity.*

## Split test

A profile is justified when the durable state should be different, not when the
task is different. Each bot scored against that:

| Bot | Different memory | Different authority | Different skills | Different voice | Verdict |
|---|---|---|---|---|---|
| Iris | Clarification threads per tender | Client-facing wording | Yes | Client-facing | Clear |
| Themis | The playbook, across tenders | Escalation, the restricted flag | Yes | Internal commercial | Clear |
| Calliope | Masters, branding, archetypes | None, renders only | Yes | Slide copy | Clear |
| Argus | Competitor KB, compounding | Source discipline | Yes | Flat, sourced | Clear |
| Momus | Defect record | **Release verdict** | Yes | Blunt findings | Strongest |

**Momus is the strongest case**, and not because of memory. A reviewer that
reports to the thing it reviews is not a reviewer. The independence is the
point, and it is why `momus/profile.yaml` carries `independent_of`.

**Iris and Themis is the weakest boundary.** Both live in tender commercial work,
read the same documents, and hand items to each other constantly. The split holds
because the authority is genuinely different: Iris's words go to the client and
must reveal nothing, Themis holds positions that must never leave the building.
One asks, one declares, and the failure mode of merging them is exactly the error
both skills warn about most. Worth watching. If in six months they are passing
trivial work back and forth and the boundary needs a paragraph to explain, merge
them into one commercial profile with two skills.

**Calliope is a service profile.** She owns no claim on any slide. That is
deliberate: it keeps authorship and rendering separate, so a fabricated number
has an owner. If the desk ever stops producing decks, she merges into whoever
does.

## Routing

```
              Andre
                │
   ┌────────────┼────────────┬─────────────┐
   │            │            │             │
 Iris ◀──────▶ Themis      Argus ──────▶ Calliope
 asks the      positions,   knows the     renders it
 client        playbook     competition
   │            │            │             │
   └────────────┴────────────┴─────────────┘
                      │
                    Momus
              releases, or does not
                      │
                    client
```

Iris and Themis hand items both ways: a clarification that would force a
carve-out becomes a position, a position that needs the client's input becomes a
clarification. Argus hands content to Calliope and never builds slides himself.
Everything client-facing passes Momus, and Momus reports to Andre alone.

## Install

```bash
cp -r hermes/profiles/* ~/.hermes/profiles/
```

Each profile gets its own Hermes home. Note that separate profiles isolate Hermes
state, not the filesystem: they run as the same OS user and see the same files.
Treat the boundaries here as ownership and authority, not as a sandbox.
