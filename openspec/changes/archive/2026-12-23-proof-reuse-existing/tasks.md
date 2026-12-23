# Tasks

## 1. Reuse the admitted proof before the gates

- [x] 1.1 In `src/ethos/application/proof/`, have an executed proof consult proof admission for
      its exact HEAD before running gates: a matching admitted proof is reported proven without
      running a gate or recording a proof, and `contradiction` blocks with that gap and a remedy.
- [x] 1.2 Refuse to answer for a source that differs from the commit or for another scope, read
      the proof as publication does outside a Work Lane, and ask again when the slot is held and
      before recording.
- [x] 1.3 Add `tests/unit/application/test_proof_reuse.py` on real repositories and real
      admission: dirty sources, a retired lane and its retirement, a new Lease holder, a
      contradiction, narrower requests, another binding and a proof recorded meanwhile; the proof,
      admission and publication tests pass.
- [x] 1.4 Have superseded retirement refuse with every reason that admission gives, on the
      accepted root and under a successor lane, and name a new commit for `contradiction`; tests
      cover both.

## 2. Records

- [x] 2.1 Add the `repository-governance` and `quality` spec deltas, the command-plane and
      gate-runner text and the Unreleased CHANGELOG line.

## 3. Review

- [x] 3.1 Resolve the findings of the independent reviews; every finding has a fix or a stated
      reason.
