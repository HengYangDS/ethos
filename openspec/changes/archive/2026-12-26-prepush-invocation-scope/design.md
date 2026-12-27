# Design

## Context

See the [proposal](proposal.md). `execute_hook` (`protocol.py:48-59`) runs under
`repository_parameters(repo)`; `_reference_transaction` enters `invocation_scope()` at line 109
because "a rebuild moves every ref at once, and its verification is one fact of the
transaction". The other branch, `admission.admit_hook(repo, name, args, stdin=stdin)`, covers
pre-commit, commit-msg and pre-push and enters no scope. `read_attestation_set`
(`attestation_set.py:348-359`) caches only through `invocation_fact(("attestation-set", repo,
root), ...)`, which caches only inside a scope; `_pre_push` (`admission.py:343-361`) calls
`push_admission_report` once per pushed ref line.

## Goals / Non-Goals

Goals:

- One pre-push hook process validates the Attestation set and shares its declared immutable
  repository reads across every ref the push updates.
- A regression test proves the scope is entered for the pre-push admission (and so the cache is
  shared), using the existing protocol test seam.

Non-Goals:

- Changing the push timeout formula or `git_history` budget.
- Caching across hook processes, or persisting validated Attestations.
- Touching pre-commit and commit-msg: each admits one staged change and the reported profile
  names the pre-push path only.

## Decisions

1. **Wrap the pre-push admission in `invocation_scope()` in `protocol.py`.** The scope belongs to
   the hook process (one invocation), beside the reference-transaction scope, not inside the
   admission loop. Nested scopes are already supported (`invocation_scope` yields the existing
   scope), so the reference-transaction path is unchanged.
2. **Minimal scope: `name == "pre-push"`.** Pre-commit and commit-msg are left as they are: the
   defect report names the pre-push path, and the change keeps its surface to the failing path.
3. **The regression test uses the existing `admit_hook` seam.** A stub replaces
   `push_admission_report`; each call records `invocation_fact(("probe",), ...)`; with two pushed
   refs the test asserts one observation object is shared. This would fail before the change
   because `_SCOPE` is then `None` and each observation returns a new object.
4. **The defect entry is closed in this Change**, following
   `accepted-ref-no-recovery-to-attested-head.md`: the fix lands on dev in the same Change.

## Risks / Trade-offs

- Inside the scope, an undeclared Git command ends shared reads (the existing rule in
  `invocation_facts.py`); the admission is read-only and issues no ref write, so nothing in the
  push loop needs fresh reads after an effect.
- The scope caches what an earlier ref's admission read; a pushed ref that changes repository
  state would need that sharing ended. Admission never changes repository state.

## Migration Plan

One lane, the hook fix, its test and the entry; a full proof at the head, then the normal
landing. Rollback is the revert of the commit.

## Open Questions

None.
