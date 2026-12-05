# Proposal

## Why

The root `AGENTS.md` is the first file an agent reads in a governed repository, and every one of
them must convey the same operating contract: use the installed ETHOS product, follow the result of
`ethos status`, read the version-matched guidance, keep OpenSpec as the intent owner, and obtain a
lane decision before writing. ETHOS declares that contract nowhere, so each repository writes it
again and the copies drift.

Measured 2026-12-04 over the 15 governed repositories that track a root `AGENTS.md`:

- Sizes run from 6 to 133 lines, in three shapes: one paragraph (`architecture-publications`,
  `ddwg-essentials-film`, `ethos-film`), a few local sections (`rethinking-work`, `filmkit`,
  `ddwg-film`, `di-effect`), and many sections (`dmgr`, `openai-responses-proxy`, `aigw-cli`).
- 6 carry the formation blueprint's paragraph verbatim — `architecture-publications`,
  `ddwg-essentials-film`, `ddwg-film`, `ethos-film`, `filmkit`, `rethinking-work` — and that
  paragraph is already wrong: it names `agent_guidance.path`, which the result reports under
  `governance_context.agent_guidance.path`, and it omits the lane prewrite rule.
- 8 mention `agent_guidance` at all; only 4 mention `ethos lane prewrite` (`aigw-cli`,
  `architecture-publisher`, `dmgr`, `ethos`). 11 never state the write-admission rule in the entry.
- ETHOS's own entry states both correctly, but in its own words; `di-effect` is the only file that
  writes the precise guidance key.

The cause is structural: `required_documents` checks only that `AGENTS.md` exists
(`src/ethos/repository/paradigm/report.py:194-200`), and the one blueprint that exists —
`_AGENT_ENTRY` in `src/ethos/adapters/repo/starter/formation.py:47-53` — has no check behind it, so
nothing keeps a copy faithful and nothing kept the blueprint itself current. Repairing the entries
without giving the paragraph one owner would let the same drift return.

## What Changes

- The paradigm declares the paragraph once, as `[root] agents_entry`. The paradigm report raises an
  `agents-entry` gap when a governed entry's opening — the text before its first `## ` heading —
  does not carry that paragraph after whitespace normalization, with the paragraph as its repair.
  The obligation reports before it refuses, as every obligation shipped after beta.10 does.
- `ethos adopt create` writes `# Agent Entry` and the declared paragraph, replacing `_AGENT_ENTRY`.
- ETHOS's own `AGENTS.md` carries the paragraph, keeping its local sentences around it.
- A repository's own sections stay its own: only the opening paragraph is declared, and the heading
  and everything after the opening remain undecided by ETHOS.

Not breaking: no command, schema or result changes. One new reported gap joins an existing report.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the agent-entry requirement states the declared opening and its check.

## Impact

- Product: `src/ethos/contracts/paradigm/paradigm.toml`, `src/ethos/contracts/paradigm/declaration.py`,
  `src/ethos/repository/paradigm/documents.py`, `src/ethos/repository/paradigm/report.py`,
  `src/ethos/adapters/repo/starter/formation.py`.
- Spec: one requirement in `repository-paradigm`.
- ETHOS's own `AGENTS.md`.
- Fleet: each governed repository prepends the paragraph in its own Change; this Change makes the
  gap visible to each of them.
