# Tasks

## 1. Shared rule

- [ ] 1.1 Add the protected-outcome invariant and section to
      `docs/governance/product-design-contract.md`. Done when the contract states that a
      derived measure is evidence for its protected outcome, never the goal, names the
      required design statement, the direct observation acceptance and review check, and the
      conflict rule, and `ethos prove --gate docs-registry --json` passes.
- [ ] 1.2 Add the agent duty to `rules/agents.md`. Done when the Rules section tells an
      agent designing, accepting or reviewing a countable threshold to name the protected
      outcome, its divergence from the threshold, and the direct observation, and not to
      remove or reshape the protected result to pass the count.
- [ ] 1.3 Add the verdict duty to `rules/evidence.md`. Done when the Rules state that a
      passing threshold supports a passing verdict only with the direct observation of its
      protected outcome, and that a threshold reached by removing or reshaping the protected
      result supports none.
- [ ] 1.4 Add the method route to `src/ethos/resources/skills/ethos-repository-work/SKILL.md`.
      Done when the intent-alignment and verification rows direct the reader to check the
      protected outcome directly where a qualitative requirement is carried by a threshold.
- [ ] 1.5 Add the design rule to `openspec/config.yaml`. Done when the design rules require
      a Change to name the protected outcome, how a countable threshold can diverge from
      it, and the direct observation, and acceptance and review to check both.

## 2. Acceptance

- [ ] 2.1 Validate the Change and the affected checks. Done when
      `openspec validate measures-serve-their-outcome --strict` passes, the changed
      documentation and config pass the repository's static and documentation checks, and
      the nonblank line counts stay within the document bounds.
- [ ] 2.2 Obtain an independent review of the lane diff against the base. Done when a
      reviewer that has not seen the change covers every changed path and each finding has a
      verdict.
