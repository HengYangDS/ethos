---
title: "A Change's own Markdown was refused as another owner's and checked by no one"
state: "open"
since: "v0.2.0-beta.14"
workaround: >-
  Run Prettier over the Change's Markdown by hand (`npx prettier --check openspec/changes/<change>`).
---

`ethos lane format --check` on an active Change's `design.md` answered
`source_format_other_owner:<path>` with `files=0`. The `official-openspec` row of
`.config/checks/format-selection/policy.toml` claimed every path under `openspec/changes/*/**`, so
the Change's Markdown was neither formatted by this check nor named as anything else's; two real
Prettier failures in one Change were found by a reader instead. Reported 2026-12-14 at 20:53 local
by one governed repository's session under 0.2.0-beta.14, and read in this product's code at the
accepted head `6903eb095` the same evening.

The decision is in the Change `refusal-repairs` (D-4), not yet released: active Change Markdown
belongs to the repository's Markdown owner — Prettier, declared beside `markdownlint-cli2` — and the
`official-openspec` row narrows to `openspec/config.yaml`, `openspec/specs/**` and
`openspec/changes/*/.openspec.yaml`, whose own meaning that owner keeps. An archived Change stays
forbidden, and every `source_format_other_owner` refusal now names the owning formatter and the
command that checks it, so a path another owner holds never reads as unchecked.

The regressions are `tests/unit/adapters/gates/test_source_format.py` and
`tests/architecture/test_format_selection.py`.
