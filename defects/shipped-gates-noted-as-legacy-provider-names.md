---
title: "A proof tells an adopter to redeclare the providers of the gates that ETHOS ships"
state: "open"
since: "v0.2.0-beta.11"
workaround: >-
  Ignore `gate_provider_legacy_name` for a gate that ETHOS ships; the note changes no verdict.
---

`system/gates.toml` names the provider of its provider-mode gates (`docs-registry`, `schemas`,
`skills`, `openspec`, `markdown-links`, `config-quality`, `markdown-lint`, `source-format`, `prose`)
by the legacy `ethos.<module>:<callable>` form, and such names are keys of the `[legacy]` table in
`src/ethos/contracts/gate-providers.toml` (five read for this entry; all nine in an earlier count).
`_legacy_notes` in `src/ethos/adapters/gates/verification.py:252-263` adds a
`gate_provider_legacy_name` note, "next: declare provider.<id>", for each one a proof runs. The
declaration is ETHOS's, so the adopter cannot act on it. A peer saw eight such notes in two
adopters' readiness receipts under 0.2.0-beta.12; the source was read on dev, nothing was run.
