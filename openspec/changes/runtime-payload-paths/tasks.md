# Tasks

## 1. Payload differences

- [ ] 1.1 Add the one payload check that names unexpected (bytecode included), missing and changed
      paths, with the bytecode deletion as its next action only when bytecode alone differs;
      selection and materialization call it. Done when the manifest, selection and materialization
      tests pass with assertions on the observation, and the decision-density baseline holds the
      re-measured counts.
- [ ] 1.2 Make `ethos hook install` report a refusal's observation as `contract_observation` and
      take its next action. Done when the hook command test passes with a payload mismatch case.

## 2. Records

- [ ] 2.1 Say in the defect entry `installed-image-bytecode-refuses-hook-install` what the refusal
      now names, and add the changelog line (`CHANGELOG.md`, Fixed). Done when the static
      pre-check passes on the head.
