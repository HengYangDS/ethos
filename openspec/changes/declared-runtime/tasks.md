# Tasks

## 1. The refusal

- [ ] 1.1 Declare the observed runtimes in one table and keep the observed runtime whether or not
      it declares a session marker; refuse a ref that names any runtime other than the observed
      one at lane start and at every lane write. Done when a Codex caller under a Claude ref, a
      Claude caller under a test label, and a Codex caller under a test label are each refused and
      a detached caller is not.
- [ ] 1.2 Name the runtime in the step, and the caller's own ref when it is derived.
- [ ] 1.3 Record the Change under `[Unreleased]` in `CHANGELOG.md`.

## Workflow follow-up

- Review, archive, prove, publish, land and retire with the lane that carries this Change.
