# Hermes Agent skills: tender workflow

Five skills covering the tender lifecycle, adapted from the equivalent Claude skills.

## Layout

Hermes discovers skills by walking `~/.hermes/skills/`, probing each subdirectory for a
`SKILL.md`. Category folders sit between the root and the skill folder, matching
`metadata.hermes.category` in the frontmatter.

```
~/.hermes/
  config/
    branding.yaml                 shared branding profiles, party terminology
  skills/
    tendering/
      hermes-clarifications/SKILL.md
    commercial/
      hermes-contract-risk/SKILL.md
    presentations/
      hermes-deck-builder/SKILL.md
    intelligence/
      hermes-competitive-intel/SKILL.md
    quality/
      hermes-deliverable-qc/SKILL.md
```

Each skill folder may also carry `references/`, `templates/`, `scripts/`, and `assets/`.
Only `SKILL.md` is required.

## Install

```bash
mkdir -p ~/.hermes
cp -r hermes/skills ~/.hermes/
cp -r hermes/config ~/.hermes/
```

Then put the corporate PPTX master where the branding profile expects it:

```bash
mkdir -p ~/.hermes/assets/branding/hengtong
cp /path/to/template.pptx ~/.hermes/assets/branding/hengtong/template.pptx
```

## Branding

Skills read `~/.hermes/config/branding.yaml` rather than hardcoding company names,
colours, or template paths. `active_profile` sets the default; `hengtong` ships as that
default and `generic` is the fallback for a client with no master available. Add a
profile by copying a block. No skill file needs editing.

## How they chain

```
hermes-clarifications  ──flags items needing a carve-out──▶  hermes-contract-risk
hermes-contract-risk   ──flags items needing client input──▶  hermes-clarifications
hermes-competitive-intel ──renders through──▶  hermes-deck-builder
                                                      │
  every client-facing file  ────────────────────────▶ hermes-deliverable-qc
```

`hermes-deliverable-qc` is the release gate. Nothing goes to a client without it.
