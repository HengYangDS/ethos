## Context

See proposal.md - Why. Before an exit or a reclamation, ETHOS resolves every absolute path
that the process listing names, and keeps a generation that any of them reaches. The reader
asks the name itself first; only the answers that no entry is there (`ENOENT`, `ENOTDIR`),
that the observer may not look (`EACCES`), or that the name is not a valid path
(`ENAMETOOLONG`, `EINVAL`) mean absent. Every other failure leaves the observation unknown, so
that a host fault never lets a generation in use be removed.

A descriptor path names the observer's own descriptor table, whatever process printed it.
Read on 2026-12-10 with the observer holding descriptors 0 to 2:

| Host                 | `/dev/fd/0` | `/dev/fd/3`, `/dev/fd/42`, `/dev/fd/999` |
| -------------------- | ----------- | ---------------------------------------- |
| macOS (Darwin 27.2)  | exists      | `EBADF`                                  |
| Linux (python:3.12)  | exists      | `ENOENT`                                 |

On Linux the name already reads as absent. On macOS the `EBADF` answer is read as a host
failure, so one process anywhere on the host whose command names another process's
descriptor defers every reclamation and blocks every exit.

## Goals / Non-Goals

- Goal: a listed name the host reports as a bad descriptor reads as absent on every host.
- Non-goal: changing which other answers mean absent, or how a dangling link is read.

## Decisions

- **Classify the answer, not the name.** `EBADF` joins the answers that mean absent. A
  `/dev/fd` prefix rule was the alternative; it would be a second rule beside the errno class,
  would miss `/dev/stdin`-style aliases that resolve through the same table, and would not
  match Linux, which already answers by errno.
- **The answer cannot hide a generation in use.** `EBADF` at a listed name says the observer
  holds no such descriptor, so the name reaches no file and no generation under the git common
  directory can be behind it. When the observer does hold the descriptor, the lookup succeeds
  instead: macOS answers with the name itself, Linux with its target, and both are compared.
- **Other faults keep deferring.** The regression that injects `EIO` at a listed name stays,
  and the new regression lists a foreign descriptor beside it.

## Risks / Trade-offs

- [A future host reports a real fault as `EBADF` at a path lookup] → `lstat` on a path takes no
  descriptor from the caller, so the only source of `EBADF` there is a descriptor path; one
  regression injects both answers on any host, and the `/dev/fd/42` case holds the end-to-end
  path where the host answers that name `EBADF`.
