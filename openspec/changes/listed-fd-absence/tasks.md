## 1. Reader

- [x] 1.1 Read a listed name that the host answers with a bad descriptor as absent; done when `retirement._reference_paths("/dev/fd/42")` returns without raising on macOS.
- [x] 1.2 Add a listing regression that names `/dev/fd/42` and expects the reclamation to complete; done when it passes and the `EIO` regression still expects a deferral.
- [x] 1.3 Run the hook exit and activation tests with a process that names `/dev/fd/77`; done when all of them pass.

## 2. Proof

- [x] 2.1 Prove the lane head with `ethos prove --execute --full --json` and see `verdict` `pass`.
