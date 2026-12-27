# Design

## Context

Owner instructions G-20 (2026-12-25 06:05), C-46 (2026-12-25 06:2x,
"注意遵循 `ethos` 作为统一底座的定位，抽取共性下沉至 `ethos` 提供系统化制度性保障"),
C-44 (research first), C-45 (use mature tools fully). Evidence: fleet inventory
(`build/runtime/work/plan-team-20261224/notes/fleet-checks-inventory-20261225.md`),
tool inventory (`.../quality-tool-inventory-20261225.md`), verification audit
(`.../quality-gate-audit-20261225.md`), one-pager
(`.../quality-tightening-onepager-20261225.md`). Status: draft; nothing is implemented.

## Goals / Non-Goals

Goals: dead-code and scc size/complexity as ETHOS adapters, the paradigm default set, and
default `required` for all 20 governed repositories and ETHOS. Non-goals: other tightenings
(separate Changes by priority), in-file unused checks (existing linters), and any new tool
beyond the four dead-code tools and scc.

## Architecture (C-46)

**Who provides the gate.** ETHOS provides one gate adapter per capability and language.
The adapter knows the tool's command line, output format and exit codes; it is packaged
with ETHOS and updated with ETHOS. Current adapters cover format, lint, types, tests,
coverage, secrets, supply and import boundaries; this Change adds dead code and scc size.

**What a repository declares.** Only `.config/checks/<tool>/<tool>.toml`: the language
selection, the policy (for example vulture confidence and whitelist, knip entry files) and
the thresholds. A repository does not write a script that calls the tool, and does not
choose a different tool for the same capability. The tool version stays in the
repository's `mise` lock, as `docs/governance/adoption-contract.md:33` assigns tool-named
native inputs.

**Where the default set lives.** Once in the paradigm (`repository-paradigm`): for each
language, the required capabilities and their default thresholds. ETHOS's own
`.ethos/profile.toml` declares the same set for ETHOS itself, with no separate exception.
A repository's profile names the baseline gates as `required`; adding gates is local,
removing a baseline gate is a dated waiver.

**How it is enforced.** The proof reads the profile's gate declarations and runs the ETHOS
adapter for each baseline gate. A missing policy file uses the paradigm default and is
reported; a gate declared required fails the proof on findings. Tightening order: report
first, then refuse, per repository.

**How repository implementations retire (C-11).** After the ETHOS adapter is accepted for
a capability, the repository-private script and its config are removed in the same batch
that switches the profile gate to the adapter: openai-responses-proxy
`tools/quality/governance.py`, aigw-cli `tools/ci/size.go`, architecture-publisher's knip
script, and any other private runner found in migration. ETHOS itself has no
repository-private wrapper script to retire: its gates already run through ETHOS adapters, and
its `.config/checks/<tool>/` directories hold only native configuration, such as
`markdownlint-cli2`, `shellcheck`, `yamllint` and `pre-commit`, which stay (confirmed
2026-12-27; none holds a script or executable). No dual track: the old script is retired when
the new gate is armed, not kept beside it. The migration and its order are carried by
`quality-fleet-baseline`.

## Review corrections (from the verification review of 2026-12-25)

- di-effect has 14 checks and no vulture; the earlier count of 15 was wrong.
- "other 19 governed repositories" (the fleet is 20 governed repositories + ETHOS; an earlier
  count of 19 omitted agentic-workstation-notes).
- Impact names the base development role (not "base research role").

## Preconditions

- Budget: this Change changes documents only and uses no budget. The implementation (gate
  adapter code and tests) adds product and test lines; the source-budget recheck line is
  already crossed (product past 93,000) and tests have 393 free lines. Before
  implementation starts, run the DR-0010/DR-0047/DR-0054 review, or cut scope first; no
  overrun is carried into the implementation.
- New header release: the Change lands after the `v0.3.0-beta.1` release window.
- Re-measure: the ruff/ty readings were taken at dev `03961ef13`; the current head is
  `86f6eeae4`. Re-measure before implementation.

## scc thresholds by category

Measured in ETHOS (2026-12-25): `openspec/changes/.../specs/repository-governance/spec.md`
8,221 lines, `quality/spec.md` 4,765, `repository-paradigm/spec.md` 2,652,
`docs/reference/commands.md` 1,070. A uniform 500/500 budget would immediately refuse
ETHOS's own accepted specs, so thresholds are set by category:

| Category          | Applies to                                                  | Budget                                                           |
| ----------------- | ----------------------------------------------------------- | ---------------------------------------------------------------- |
| Product code      | `src/`, `tools/` (by language)                              | 500 code lines per file (aigw-cli's existing value)              |
| Documentation     | `docs/`, `README.md`                                        | set from the measured maximum after the report pass              |
| Accepted specs    | `openspec/specs/`                                           | separate ceiling above the current maximum; never a 500 line cut |
| Generated pages   | generated artifacts (D-164 exempt from page-length ceiling) | reported, not blocked                                            |
| Immutable records | `openspec/changes/archive/`, history, evidence              | excluded                                                         |

- scc complexity is an approximation and comparable only within one language. Cross-
  language comparison is reported first and never blocks; a per-language complexity
  budget is set from the report pass.
- The report pass on each repository supplies the actual maxima before any threshold is
  made `required`.

## Language blind spots and false positives

- Python vulture: unified `min_confidence = 80` (not the proxy's 100); the 60 band has
  false positives on `getattr`, decorators and plugins and needs a generated whitelist.
  Report first, then refuse.
- Go: `unused` reports only unexported symbols; exported dead code in the aigw-cli CLI is
  not reported and is named as a known limit.
- Rust: only openai-responses-proxy-rust holds Rust; cargo-machete matches crate names
  textually with moderate false positives; cargo-udeps needs a nightly toolchain and is
  not adopted by default.
- JavaScript/TypeScript: knip depends on entry declarations; ddwg-film, `ethos-film` and
  filmkit have no knip config, and dynamic entry points produce false positives on the
  first run. Entry declarations come from package.json `main`/`exports`, bin, and the
  framework entry (Next.js, Vite, Vitest), declared in `.config/checks/knip/knip.toml`.

## Deduplication and single owners

| Finding                                                         | Owner                                                                         |
| --------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| Unused import or local in one file                              | ruff `F401`/`F841`, ESLint, golangci-lint (existing)                          |
| Unused module, export, function, class, dependency across files | new dead-code gate (this Change)                                              |
| Static analysis report                                          | `code_quality` `static_report` (existing; dead code joins its axis)           |
| Aggregate line-equiValent ceiling                               | `source-budget` (existing)                                                    |
| scc complexity cross-check                                      | format-selection scc cross-check (existing; single owner of the tool version) |
| Per-file size and complexity budget                             | new scc size gate beside `source-budget`                                      |

## 20-repository coverage matrix (all governed repositories)

Legend: ✅ has the gate; ⚠ thin or missing; — not applicable. "Gap" is for this Change's
two capabilities (dead code, scc size) unless noted. Active worktrees must yield their
lane before migration (prerequisite).

| Repository                      | Language and type     | Current gates                                                                                          | Dead-code gap                             | scc gap            | Target baseline                                                 | Retirement                                                               | Prerequisite       |
| ------------------------------- | --------------------- | ------------------------------------------------------------------------------------------------------ | ----------------------------------------- | ------------------ | --------------------------------------------------------------- | ------------------------------------------------------------------------ | ------------------ |
| agent-rules                     | Markdown rules        | prettier                                                                                               | n/a                                       | ⚠ none             | scc docs + prettier                                             | none                                                                     | no active lane     |
| agentic-workstation-notes       | Python + JS           | c8, coverage, ESLint, pre-commit, prettier, pytest                                                     | ⚠ vulture, knip                           | ⚠ none             | vulture 80 + knip + scc                                         | none                                                                     | no active lane     |
| aigw-cli                        | Go CLI                | 11 checks incl. scc 500/500, golangci-lint `unused`                                                    | ⚠ `unused` only; adapter takeover         | ✅ keep thresholds | ETHOS adapter replaces `tools/ci/size.go`                       | `tools/ci/size.go`                                                       | active lane yields |
| architecture-publications       | Markdown publications | ci-projection, prettier, Taplo                                                                         | n/a                                       | ⚠ none             | scc docs + gitleaks                                             | none                                                                     | no active lane     |
| architecture-publisher          | TypeScript            | c8, ESLint, knip, prettier, Taplo, typescript                                                          | ✅ knip; adapter takeover                 | ⚠ none             | knip adapter + scc                                              | knip script                                                              | active lane yields |
| data-department-recruitment     | Python + docs         | lychee, markdownlint, prettier, pytest, ruff, yamllint                                                 | ⚠ vulture                                 | ⚠ none             | vulture 80 + scc                                                | none                                                                     | active lane yields |
| data-department-work-guidelines | Markdown guidelines   | ci-projection, Vale                                                                                    | n/a                                       | ⚠ none             | scc docs + gitleaks                                             | none                                                                     | no active lane     |
| ddwg-film                       | Python + JS           | ci-projection, ESLint, prettier, ruff                                                                  | ⚠ vulture, knip (no config)               | ⚠ none             | vulture + knip (entry declared) + scc                           | none                                                                     | active lane yields |
| di-effect                       | Python                | 14 checks incl. coverage, deptry, gitleaks, import-linter, pip-audit, pytest, ruff, ty, Vale           | ⚠ vulture (no vulture today)              | ⚠ none             | vulture 80 + scc                                                | none                                                                     | active lane yields |
| dmgr                            | Python + SQL + docs   | 20 checks incl. coverage, deptry, gitleaks, import-linter, pip-audit, pytest, ruff, sqlfluff, ty, Vale | ⚠ vulture                                 | ⚠ none             | vulture 80 + scc                                                | none                                                                     | no active lane     |
| `ethos-film`                    | Python + JS           | ci-projection, ESLint, prettier, ruff                                                                  | ⚠ vulture, knip (no config)               | ⚠ none             | vulture + knip (entry declared) + scc                           | none                                                                     | active lane yields |
| filmkit                         | Python + JS           | ci-projection, deptry, ESLint, prettier, pytest                                                        | ⚠ vulture, knip (no config)               | ⚠ none             | vulture + knip (entry declared) + scc                           | none                                                                     | active lane yields |
| local-models                    | Python                | coverage, pytest, ruff                                                                                 | ⚠ vulture                                 | ⚠ none             | vulture 80 + scc                                                | none                                                                     | no active lane     |
| memory-ops                      | Python                | no `.config/checks`; profile static, behavior                                                          | ⚠ from zero                               | ⚠ from zero        | build `.config/checks` from scratch: ruff, pytest, vulture, scc | none                                                                     | active lane yields |
| openai-responses-proxy          | Python                | 17 checks incl. coverage, deptry, gitleaks, pytest, ruff, ty, vulture 100                              | ✅ vulture; adapter takeover; raise to 80 | ⚠ none             | vulture adapter + scc                                           | `tools/quality/governance.py`                                            | active lane yields |
| openai-responses-proxy-rust     | Rust                  | only ci-projection; rust-format/lint/test/layout                                                       | ⚠ cargo-machete                           | ⚠ none             | cargo-machete + scc                                             | none                                                                     | active lane yields |
| rethinking-work                 | Python + docs         | ci-projection, coverage, prettier, pytest, ruff, Vale                                                  | ⚠ vulture                                 | ⚠ none             | vulture 80 + scc                                                | none                                                                     | no active lane     |
| symphron                        | Python                | coverage, pytest                                                                                       | ⚠ vulture, ruff missing                   | ⚠ none             | vulture + ruff + scc                                            | none                                                                     | no active lane     |
| toolchain-management            | Python                | coverage, pytest, ruff                                                                                 | ⚠ vulture                                 | ⚠ none             | vulture 80 + scc                                                | none                                                                     | no active lane     |
| web-ingestion-benchmark         | Python + docs         | ci-projection, prettier, ruff, Taplo                                                                   | ⚠ vulture                                 | ⚠ none             | vulture 80 + scc                                                | none                                                                     | no active lane     |
| ETHOS                           | Python + tools        | 23 checks, `code_quality`                                                                              | ⚠ vulture                                 | ⚠ cross-check only | vulture 80 + scc gate beside source-budget                      | none: ETHOS adapters own its gates; native `.config/checks` config stays | no active lane     |

Migration order: (1) ETHOS itself (adapter built and proved here), (2) repositories that
already run the tool (openai-responses-proxy, aigw-cli, architecture-publisher) to retire
their scripts, (3) repositories with no dead-code gate but a ruff/ESLint base, (4) thin
repositories and memory-ops from zero. The order and retirement are carried by
`quality-fleet-baseline`.

## Decisions

- vulture unified confidence 80, not the proxy's 100; report then refuse.
- scc budgets by category; immutable records excluded; cross-language complexity report
  only.
- New dead-code gate covers cross-file and cross-module dead code only; in-file unused
  stays with ruff, ESLint and golangci-lint.
- This Change is limited to dead code, scc, the paradigm standard and default required;
  the other tightenings are separate Changes by priority (see proposal Impact).

## Risks / Trade-offs

- Enabling a baseline gate for 20 repositories will surface existing findings; the report
  pass per repository is the budget for fixing them.
- A repo-private script can silently stay active after the adapter lands; the migration
  checks the profile gate and removes the script in one batch.
- Budget: implementation needs a review before any code is written.
