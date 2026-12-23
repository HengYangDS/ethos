# Tasks

## 1. Reuse the admitted proof before the gates

- [x] 1.1 In `src/ethos/application/proof/operation.py`, have an executed proof consult proof
      admission for its exact HEAD before running gates: a matching admitted proof is reported
      proven without running a gate or recording a proof, and `contradiction` blocks with that
      gap.
- [x] 1.2 Add tests in `tests/unit/application/test_proof_operation.py`: an admitted proof of the
      same Commitment and policy is reported without running gates or recording a second proof;
      a contradicted HEAD blocks with `contradiction`; another Commitment's proof is not reused.
- [ ] 1.3 Run the proof operation and proof admission tests, then the full proof on the lane head.

## 2. Records

- [x] 2.1 Add the `repository-governance` spec delta and the Unreleased CHANGELOG Fixed line.
