---
subject: ethos:decision:source-budget-non-compensation
role: decision
state: canonical
decision_id: DR-0010
decision_status: superseded
date: 2026-09-02
relations:
  current_owner: ../../.config/checks/format-selection/policy.toml
  updated_by: DR-0019
  superseded_by: DR-0019
---

# DR-0010: Source Budget Non-Compensation

> Superseded by [DR-0019](dr-0019-layout-invariant-source-budget.md) on 2026-11-07. This record no
> longer governs.

Purpose: preserve why unrelated source classes cannot compensate for one
another and why size remains a tripwire rather than a design target.

See also: [Documentation Root](../README.md),
[Terminal Governance Product Design](../plans/terminal-governance-product-design.md),
and `.config/checks/format-selection/policy.toml`.

## Context

A single repository-wide line budget allowed deletion in one carrier to hide
growth in an unrelated owner. It also rewarded minification, moving behavior
into declarations or literals, and splitting files to satisfy a surface metric.
The opposite design—a private metric DSL with parser, replay, shadow, debt, and
migration machinery—made measurement itself a second product.

The useful invariant is narrower: unexplained growth must be visible where its
semantic owner changes, but no number can decide whether an abstraction or
carrier is necessary.

## Decision

Measure owned source deterministically by carrier and Python role, enforce the explicitly declared
ceilings, and cross-check measurements independently. (Added to by
[DR-0019](dr-0019-layout-invariant-source-budget.md).) Python product and test ceilings are required
and independent. Other categories and the heterogeneous global total remain observations unless
explicitly bounded; the September 8 user decision removes the previous mandatory aggregate ceiling.
Structural duplication, competing owners, and semantic overlap decide deletion; line count alone
does not.

Budgets are non-compensating: a surplus in tests, documentation, or one source
role cannot pay for excess in another. Per-file limits remain readability
tripwires. A breach triggers semantic review—delete, absorb, rename, or split by
real ownership—not mechanical file fragmentation.

An enforced aggregate ELOC ceiling may increase by exactly 5,000 in one reviewed step only when
further meaningful simplification cannot preserve the necessary complexity. (Added to by
[DR-0019](dr-0019-layout-invariant-source-budget.md).) The growing owner must first retire proved
duplication and superseded mechanics, reject zero-benefit abstractions, and identify the remaining
behavior or acceptance boundaries that require the space. This is a source-policy change, never
automatic growth admission or evidence that the repository is globally minimal. Each later step
requires a fresh necessity judgment. Independent role accounting, the 500-ELOC per-file limit,
measurement, coverage and all other quality obligations remain unchanged.

## Alternatives Rejected

- **One aggregate repository budget:** rejected because unrelated domains can
  subsidize one another and obscure the source of growth.
- **Raw LOC as semantic currency:** rejected because formatting, literals, and
  carrier movement can game it.
- **A private metric vector runtime:** rejected because its parser, replay,
  shadow, debt, and migration machinery exceeded the invariant it protected.
- **Splitting solely to satisfy a threshold:** rejected because it preserves the
  same mixed ownership under more physical entities.

## Consequences and Boundary

- Every governed carrier must be classified into one measured owner or fail
  closed; hidden exclusions cannot make a budget green.
- Budget changes require evidence at the owner that grows and cannot be justified
  by unrelated repository shrinkage. A qualified increase uses one 5,000-ELOC
  step in the existing numeric owner; no parallel exception registry is needed.
- Test necessity is judged by distinct observable obligations, not test count or
  physical lines removed. Runtime-selection freshness, formatter effect fences
  and merge-task authority remain distinct acceptance boundaries.
- Direct native measurement and independent cross-checks are preferred over a
  custom metric runtime.
- Passing a size gate never proves architectural quality; semantic ownership and
  behavior-preserving tests remain authoritative.
- Generated outputs and archived OpenSpec remain separately visible, not charged
  to maintained source. Handwritten generators, active intent, tests, and docs
  remain measured; moving live authority into an excluded class is not deletion.

## Evidence and Revisit

- `.config/checks/format-selection/policy.toml` owns current classifications,
  thresholds, native commands, and the independent `scc` cross-check.
- `src/ethos/domain/source_budget/measurement.py` executes deterministic
  measurement; `src/ethos/repository/policy/quality/source_budget.py` owns the
  typed policy and native declaration parser shared by budget and carrier-format
  consumers.
- `tests/unit/domain/source_budget/` covers non-compensation, classification,
  exact boundaries, deterministic output and public observation; remeasurement
  uses the same gate.
- `tests/architecture/test_format_selection.py` and the native import-linter
  contract verify shared carrier ownership without an adapter-to-domain dependency.
- The October 18 necessity review retained duplicated-test retirement
  `a84bf1bce` (192 ELOC removed), rejected a zero-saving fixture abstraction,
  and checked the remaining owner-specific tests at source `17a52bec5`.
  Structural relocation `efc63f685` removed physical lines but increased test
  ELOC by 343; it is not budget compression evidence.
- The October 21 necessity review, approved by the maintainer, took a second
  step to 90,000 test ELOC at 84,998 of 85,000 on source `80885ee6d`. Six
  duplicated helper groups total 22 ELOC, and moving them into shared support
  saves at most 8 after imports, a zero-benefit abstraction. Five same-shape
  test pairs would merge distinct named obligations for about 25 ELOC.
  Retiring the comment-wrapped docs metadata reader (legacy-carrier-retirement
  2.16) frees 57 test ELOC once no adopter tracks such a document. Open
  regressions, such as native-supply-and-configuration 11.4.2 and
  quality-evidence-admission 11.9.2.6 to 11.9.2.8, need the space, and 16 test
  files are within 31 ELOC of the per-file limit.
- The November 2 necessity review, under the owner's 2026-11-01 rule for 5,000-ELOC steps, took
  the first product step to 75,000 ELOC at 70,079 of 70,000 and a third test step to 95,000 ELOC
  at 90,055 of 90,000, for `declared-parameters` on base `e5f2f1942`. The Change adds 166 product
  ELOC: one parameter resolution that replaces the size rule (+124 for `parameters.py`, -59 for
  `size.py`), every gate's deadline with its evidence, and the waits of 36 modules routed through
  `seconds(kind, given)`, most of them one import and a wrapped call. Its 127 test ELOC are the
  resolution's cases and the literal-wait architecture check. Rejected first: bounding every Git
  command by `timeout.git_seconds` by default, which would drop the 23 explicit Git timeouts but
  also bound 78 unbounded Git observations, history walks among them, without a measurement;
  per-module wrappers, a zero-benefit indirection; and merging the 14 same-shape test pairs (about
  128 lines), which would merge distinct named obligations. No dead top-level function remains in
  `src/`.
- The landed head `9b124f1e7` measured 70,075 product and 90,069 test ELOC, 162 and 141 above
  `e5f2f1942` (69,913 and 89,928, `source_budget_report`). The figures above, 70,079 and 90,055,
  were taken before the lane's proof-deviation test (`a5b316f36`, 14 test ELOC) and its lock-path
  commit (`bb411345d`, minus 4 product ELOC); both landed totals stay within the stepped bounds.
- `history-rebuild-map` (DR-0024) met DR-0019's revisit when the tests passed 100,000, and DR-0023
  answered it with one test step to 105,000. Its landing 2 is expected to remove the bundle-based
  re-tag test (`tests/unit/cli/land/publication/test_mapped_retag.py:61-97`, 33 test
  line-equivalents at `f420780e8`) and the fixtures repeated across
  `tests/unit/mutation/test_history_repair.py` and
  `tests/unit/adapters/repo/commit/test_repair_chain.py`, measured when landing 2 removes them.
- [Module Layout And Visibility Rules](../../rules/module-layout.md) prevents
  size thresholds from authorizing suffix-flat or metric-driven splits.

Revisit if direct measurement becomes nondeterministic, materially gameable, or
unable to classify a governed carrier without hidden exclusions. Retire this
record when the executable quality owner preserves the rejected alternatives,
semantic-review boundary, and revisit trigger without turning configuration into
a second architecture document.
