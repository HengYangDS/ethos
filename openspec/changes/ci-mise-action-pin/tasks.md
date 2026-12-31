# Tasks

## 1. Pin and verification

- [ ] 1.1 Move the `jdx/mise-action` pin in `.config/ci/verification.cue` to v5.8.0
      (52c224d3fd1306f28093070a2459b5ad26d3fcf7). Done when the prewrite passes and the review
      chain covers the committed change.
- [ ] 1.2 Regenerate any generated projection that copies the pin, if one exists. Done when
      each generated file matches its owner's output.
- [ ] 1.3 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
