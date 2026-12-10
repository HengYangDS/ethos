---
subject: ethos:local-state
role: explanation
state: canonical
relations:
  canonical_for: ignored runtime state
---

# Local State

Status: canonical.

Purpose: define the boundary between repository truth and ignored host-local
coordination state.

See also: [Runner And Mutation](runner-and-mutation.md) and
[Command Plane](../reference/command-plane.md).

ETHOS stores host-local runtime state under `<git-common-dir>/ethos/`, shared by
every linked worktree without materializing files in any checkout. The current
database is `<git-common-dir>/ethos/state.sqlite`. Durable Attestations are selected
by `refs/ethos/attestations-set`; local requests and operation receipts remain
under `<git-common-dir>/ethos/requests/` and `receipts/`. These are distinct
owners and lifetimes, not an alternative local Attestation store. The Lease owns
lane-holder coordination ([Git-Native Repository Substrate](../governance/product-design-contract.md#git-native-repository-substrate));
everything else here is re-observed from Git and OpenSpec and substitutes for neither, nor for
tracked records.

Immutable hook runtimes and generated launchers are also common-dir projections:
`<git-common-dir>/ethos/runtime/<digest>/` and
`<git-common-dir>/ethos/hooks/<digest>/`. Repository-common Git config owns the
single effective `core.hooksPath` and `gc.packRefs=false` activation. Linked
worktrees inherit that activation; worktree-local values for those keys are
invalid parallel owners and `ethos hook install` removes them.

After activation, the runtime retirement owner retains the selected runtime and
hook generation, effective repository-config references, live process-command
references and linked `.venv` interpreter bindings. A supply wheel under
`<git-common-dir>/ethos/packages/` survives while a retained runtime generation
manifest or an accepted release identity names it, or a live reference points
into it; an unreadable retained manifest keeps every wheel. An operation or
diagnostic record naming a former generation or wheel is historical observation,
not a dependency on that executable; recovery uses the current selected runtime.
Retirement neither edits nor deletes those records.

Each removal re-observes dependencies and the exact generated directory under
the bounded native selector lock. Unknown observations, contention or stale
coordinates defer reclamation without denying a completed activation. Partial
results preserve actual removed, retained and deferred paths; the public install
command can derive a fresh retry. This observation boundary does not claim
complete fd/mmap coverage, same-UID isolation or strong-kill orphan scavenging.

Installed supply pinned outside a repository lives in the host store,
`<host data>/ethos/installations/<index>/`. Each pin records the common directory
of the repository that selects it or holds it as rollback supply under
`consumers/`, and a successful activation names the preserved predecessor in
`<git-common-dir>/ethos/runtime/ROLLBACK`. `ethos hook install` ends with
`host_store_cleanup`: it retires a recorded installation only when no recorded
repository still selects or holds it and no running process or binding refers
into it. An installation pinned before consumers were recorded has unknown users
and stays. `ethos hook retire-supply --scan <root> --root <repository> --json`
previews those: it reads the selectors of every repository at or directly under
each scanned root and keeps an installation that one of them names or cannot
read, that a running process uses, or that changed within `--grace-days`
(default 7). It lists each retirable installation with its size and returns the
plan's digest; only `--expect-plan <digest> --apply --authorize`, a user
decision, records the naming repositories and retires exactly that plan.

A recorded repository whose path is gone keeps its record and its installations: a moved
repository and an unmounted volume look the same as a removed one, and the cleanup only names
it. `ethos hook retire-supply --scan <root> --release-absent --root <repository> --json` previews
those records, each with its installation and the bytes it holds. It plans a record only when the
host answers that no entry exists at the path, never for a place it cannot look at, and none of
an installation while a scanned repository cannot say whether it names it. Under
`--expect-plan <digest> --apply --authorize` it first records each scanned repository that names
an installation, so a moved repository keeps what it selects, and then unlinks exactly the planned
records, each read absent again. It removes no installation: the next `host_store_cleanup`
retires one that no record needs.

A cutover names its predecessor in `ROLLBACK` only when an install of the root can admit it. Where
the accepted source names the one expected build, as in the product's own repository, a predecessor
of another build is reported under `rollback_supply` as `unrunnable` and is neither pinned nor held.
`status.data.hook_runtime.rollback` reports a held rollback whose manifest is gone or whose build no
install admits as `unrunnable`, with the gap the install would name and one `next_action`: the
selected runtime's `hook install`, which stops holding it and reports `rollback_released`.

Where the accepted branch declares the exact GitHub pin, `CURRENT` follows it forward only.
`hook install`, `lane start` and `adopt --select-runtime` read the pin and the lock entry of the
host's platform from the accepted branch, ask Mise where that release is installed and select the
install only when it is newer than `CURRENT`; a development build precedes the release of its
version. Otherwise `CURRENT` stays and `data.runtime_pin` names the state:
`runtime_pin_behind_current` for an older pin, `runtime_pin_unattested` for a lock entry that is
absent or does not record what binds the release (`github-attestations`, or the checksum in the
checksum class), and `runtime_pin_not_installed` with `mise install --locked` as the next action.
With nothing selected the last two refuse. ETHOS installs and fetches nothing, and a repository
without the pin selects the invoking build and reports `runtime_pin_absent`.

To select another release than the accepted pin, a Work Lane runs
`ethos hook install --runtime <absolute-runtime-path> --reason <text> --root <lane> --json`. After
the declaration preflight and before any other effect it writes a `successor` or `rollback` receipt
to `<git-common-dir>/ethos/receipts/runtime-selection/<pin>.json`; without a reason or a lane it
refuses with `runtime_selection_receipt_required`. While the accepted pin and the lane's ref last,
transitions keep `CURRENT` on that release and report `runtime_selection_open`, and the first
transition after either changes deletes the receipt.

Records in the Git-common store retire only through `ethos hook retire-records`,
which the selected runtime runs. Its preview reads the age floors
`retention.grace_seconds` and `retention.record_seconds` from the accepted
branch's binding, classifies proof-check documents, merge preimages, gate attempt
archives, the run records of gate results under `gate-results/`, which retire under the record
floor, and terminal lane retirement units by their writers' forms, keeps every
record that a live Attestation member, another kept store file or the accepted
tree names, read through zip, gzip, tar and base64 content, and writes the plan
of the rest to `requests/record-retirement/<digest>.json`. Only
`--expect-plan <digest> --apply --authorize`, a user decision, deletes. Each
batch renames the planned records that a fresh scan still selects to
`.<name>.retiring` tombstones, defers while another ETHOS interpreter of the
repository runs, and unlinks under the custody lock only what the refreshed roots
do not name. Every run first restores the tombstones that an interrupted one
left, and each apply writes its receipt to
`receipts/record-retirement/<digest>.json`.

The preview also reports what the store holds: for each top-level name the regular files, their
bytes and the directories it could not read, with the time of the read, following no link. Its
summary carries one budget row, the bytes of the directories that record retirement owns against
`retention.status_bytes`, and the preview of `ethos hook retire-supply` carries the row of the
host store's installations against `retention.host_bytes`. A row is `within` or `over`; a row
whose read could not reach a place is `unread`, with the count of those places, and never
`within`. A budget reports and refuses nothing: a row that is over or unread changes no verdict,
exit, required gap or next action. Sizes are the sizes of files, so a file system that shares
blocks holds fewer bytes.

Tracked `.ethos/` paths are repository declarations, never mutable runtime
storage. All state readers and writers resolve the same Git-common owner; a
linked worktree cannot introduce a parallel state authority.

Use the public reader to inspect the current repository boundary:

```bash
ethos lane status --json
```

`ethos status` reports Lease counts only. `ethos lane status` reports each Work Lane
Lease with the state
[`workspace-status.schema.json`](../../system/schemas/kernel/workspace-status.schema.json)
declares. `unknown` means a row exists but its wire is malformed, retired,
mismatched, or otherwise unverifiable; it is never treated as missing and is
observe-only. These facts guide the next action but do not authorize a write,
renewal, handoff, retirement, repair, or cleanup.

Every Lease row holds the fields
[`lane-lease.schema.json`](../../system/schemas/kernel/lane-lease.schema.json) requires.
It coordinates one actor-lane relationship and contains no Git
HEAD, tree, index, worktree, OpenSpec identity, Commitment, path scope,
handoff state, or effect outcome. Commands compile those values from fresh
Facts and exact intent, then compare-and-swap only that relation when
ownership changes.

Tool caches belong under ignored runtime locations. Evidence becomes durable only
as an Attestation that its command owner records in `refs/ethos/attestations-set`
(see [Proof Recording](generated-artifact-topology.md#proof-recording)).
