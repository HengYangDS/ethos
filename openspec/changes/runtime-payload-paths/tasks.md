# Tasks

## 1. Payload differences

- [x] 1.1 Add the one payload check that names unexpected (bytecode included), missing and changed
      paths, with the bytecode deletion as its next action only when bytecode alone differs;
      selection and materialization call it. Done when the manifest, selection and materialization
      tests pass with assertions on the observation, and the decision-density baseline holds the
      re-measured counts. Done: `72b4a12c8`, reworked after review in `c548046aa` and `5ecc8d77d`;
      the manifest, selection, materialization, binding, activation and rollback tests pass, and
      the pin of 18 follows the walk to `runtime_payload_inventory`.
- [x] 1.2 Make `ethos hook install` report a refusal's observation as `contract_observation` and
      take its next action. Done when the hook command test passes with a payload mismatch case.
      Done: `9342bcba1` and `c548046aa`; the hook command test passes with four refusal shapes, and
      a rollback test installs a supplied runtime holding `__pycache__` end to end.

## 2. Records

- [x] 2.1 Say in the defect entry `installed-image-bytecode-refuses-hook-install` what the refusal
      now names, and add the changelog line (`CHANGELOG.md`, Fixed). Done when the static
      pre-check passes on the head. Done: `88d179e35`, reworded in `c548046aa`; the static pre-check
      passes on `5ecc8d77d`.
