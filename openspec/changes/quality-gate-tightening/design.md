# Design

## Context

Source: owner instruction G-20 (2026-12-25 06:05, "要求进一步全面优化补充质量体系，并且要收紧提高要求"), the verification audit
(`build/runtime/work/plan-team-20261224/notes/quality-gate-audit-20261225.md`) and the one-pager
(`.../quality-tightening-onepager-20261225.md`). Status: draft for the coordinator to put to the owner; nothing is implemented yet.

## Ownership split for group A (zero-cost items)

| Item | Contract-document role (this Change) | Base development role (product gate wiring) | Other repositories |
| --- | --- | --- | --- |
| A1 | `.ethos/rules.toml`: `quality-gate-governance` and `skill-portfolio-governance` move from advisory to required; the reason `local-state-boundary` stays advisory goes into the rule text | none | none |
| A2 | none | `local-install-smoke` policy `None` to `required` | none |
| A3 | none | `schemas` into a proof set, or remove the registered gate | none |
| A4 | none | `mutmut` into proof as an independent gate, single file first | none |
| A5 | paradigm/reference text: full proof excludes `external-links`, which is hosted-only | none | none |
| A6 | none | `repository-hygiene` into the default proof set | none |
| A7 | none | gate efficacy ledger: add `secrets`, `dependency-vulnerabilities`, `repository-hygiene`, `python-types` to `CREDITED` with marked tests | none |
| A8 | none | pre-commit: add `ty` and `secrets` | none |
| A9 | rule text: strict settings for installed tools (vulture 100 to 80 with whitelist; di-effect `ty all = "error"`; aigw-cli thresholds) | none | each repository's session applies its own config |
| A10 | scc complexity output as a report item (rule text) | open complexity output in the product gate as a report | aigw-cli adds its scc complexity threshold |

## Measured readings (2026-12-25, this lane's worktree at dev `03961ef13`)

- ruff with the global ignores removed (`/tmp/ruff-noignore.toml`, `ignore = []`),
  `ruff check --statistics src tests tools`: 1,782 errors. D103 1,475; S603 123; D102 73;
  S607 59; D101 30; D107 21; D105 1. Consequence: removing the ignores wholesale is a
  multi-day docstring and subprocess change, so it is a B-group item with a staged target, not
  an A-group item.
- ty with the four ignores set to `error` (`/tmp/ty-noignore.toml`,
  `ty check --project . --config-file /tmp/ty-noignore.toml --output-format concise`):
  368 diagnostics. truthiness-test-of-none-union 179; unsound-return 170;
  unsound-assignment 16; unsound-yield 3. Consequence: same, B group.
- pytest in the proof: `src/ethos/adapters/gates/python_quality.py`
  `_native_configuration` passes `-c pytest.toml --rootdir` and `--cov --cov-config`, with no
  `-m` filter, and `pytest.toml` `addopts` has no `-m`. So the proof runs every marker; the
  `integration`/`slow`/`benchmark` marker names only affect local runs. Four marker uses in
  `tests/`. This moves C7's marker question to a naming question, not a coverage gap.
- Rust repository `openai-responses-proxy-rust`: `.config/checks` holds only `ci-projection`;
  profile gates `rust-format`, `rust-lint` (`cargo clippy --workspace --all-targets --locked
  -- -D warnings`), `rust-test`, `rust-layout`; `Cargo.toml` workspace lints only
  `unsafe_code = "forbid"` (edition 2024, rust-version 1.100); no cargo-audit, cargo-deny,
  cargo-machete or clippy.toml configuration. Consequence: the Rust baseline in
  `quality-fleet-baseline` starts from a thin gate set.
- ETHOS total coverage: not measured. The coverage data files in the worktree reference
  another worktree's source paths, so `coverage report` cannot read a total. Still unproved;
  measuring it needs a fresh full pytest run with coverage, which is heavy work and goes
  through host admission.

## Decisions

- Keep `quality-dead-code-and-size` separate from this Change: it is already reviewed and
  waiting for the release window. This Change carries group A only.
- Report before refuse: every item starts as a report, and moves to a refusal after the
  measured baseline is clean.

## Risks

- Making two of the three ETHOS rules required can turn an existing warning into a failed
  full proof; the first run on the landing candidate will show whether any repository trips
  it.
- A9 and A10 touch other repositories, so they land through those repositories' sessions.
