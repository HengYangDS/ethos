# Proposal

## Why

ETHOS's product design contract and accepted specifications promise more than the product
enforces. Five `repository-governance` requirements say that ETHOS SHALL support or enforce
feedback closure, while no refusal code or test enforces it. And 21 refusal codes that guard the
kernel loop are named by no test (read 2026-12-09 by exact token). On 2026-12-05 the owner
delegated the split between kernel and extensions, asking for the essential, higher terminal state.
The scope was decided under that delegation: ETHOS guarantees the kernel loop
`status → plan → prove → land → publish` and its evidence, and nothing it does not enforce.

## What Changes

- The trust-kernel paragraph of the contract's "Product" section states the guaranteed scope and
  three classes: a **kernel** guarantee is what ETHOS derives from accepted intent and fresh facts,
  admits, effects, checks against the effect's own result, and attests; an **extension** is a
  judgement that accepted intent does not decide, or an observation of use beyond the effect's own
  result, carried by rules and OpenSpec records; a **product requirement** describes what ships.
- The contract passages that promise an extension as a kernel guarantee are reworded sentence by
  sentence; no section is renamed and no invariant renumbered.
- The feedback requirements of `repository-governance` are restated as extensions' rules, and the
  scenarios that assert their enforcement are retired.
- The requirement "Publish Falls Back To Local CI When Remote Is Unavailable" is renamed to say what
  it guarantees: remote unavailability keeps local readiness and claims no hosted result.
- The invariant map lives in the gap registry: a code that guards a kernel invariant names the
  requirement in its existing row (`guards`), and the registry's test checks that every named
  requirement exists and every guarded code is exercised by a test.
- Each untested kernel refusal gets a focused test, after a mutant run shows it is untested.
- Not breaking: no refusal, gap code or gate is added; the new registry key is ETHOS's own, and no
  governed repository declares it.

Out of scope: the efficacy of the 36 quality and structure gates, the archive Attestation's
predicate, and a term-to-symbol lexicon.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `kernel`: the registered gap vocabulary names the kernel invariant a code guards, and a refusal
  under a guarding code is observed by a test.
- `repository-governance`: feedback requirements become extensions' rules; one requirement is
  renamed.
- `command-plane`: the limit on interpretation keeps its kernel sentence and words its second
  sentence as an extension's rule.

## Impact

- Documents: `docs/governance/product-design-contract.md`.
- Code: `src/ethos/contracts/codes/gaps.toml` and `gaps.py` (one optional key).
- Tests: `tests/architecture/test_gap_registry.py`, and one focused test per untested kernel
  refusal in the module that owns it.
- Adopters: the agents of governed repositories receive the reworded "Product" paragraph through
  the product-meaning context; no governed repository's files change.
