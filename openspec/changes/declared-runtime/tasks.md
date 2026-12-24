# Tasks

## 1. The refusal

- [ ] 1.1 Keep the observed runtime when it declares no session marker, and refuse a ref that
      names another declared runtime at lane start and at every lane write. Done when a Codex
      caller under a Claude session's ref is refused at both and a detached caller is not.
- [ ] 1.2 Name the runtime in the step, and the caller's own ref when it is derived.
- [ ] 1.3 Record the Change under `[Unreleased]` in `CHANGELOG.md`.

## Workflow follow-up

- Review, archive, prove, publish, land and retire with the lane that carries this Change.
