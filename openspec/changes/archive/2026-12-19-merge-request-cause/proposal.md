# Name the field that makes a merge request stale

## Why

A merge that `ethos lane refresh-base --strategy merge` prepared or ran keeps the request it was
given: the Lease, the candidate and source heads, the runtime, the mode and the commit subject. A
later request for the same merge is compared with the recorded one, and any difference is refused
as `merge_request_stale`. The refusal does not say which part differs. On 2026-12-13 a session that
changed only `--subject` between the preview and the start received the bare code, and had to find
the cause by trying requests one at a time (peer report 7 of 2026-12-13).

The refusal itself is right; only its report is incomplete. Naming the differing fields changes no
verdict, so it is a reporting fix that the 0.2.0 freeze admits (DR-0029, DR-0035).

## What Changes

- `merge_request_stale` carries the request fields that differ from the recorded request, sorted
  and comma-separated, for example `merge_request_stale:subject`. A request that differs in the
  expected head or the expected state names `head` or `state`.
- One comparison owns this: the merge effect returns the differing fields, and every site that
  refused the bare code refuses through it.
- A recorded request that holds no runtime is compared field by field like any other, where the
  replay and the preview read its runtime unconditionally and ended in a traceback.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The refusal and its verdict are unchanged; the gap registry row states what the code's detail
carries.

## Impact

- `src/ethos/adapters/repo/merge/effect.py`: the comparison and the refusal it raises.
- `src/ethos/adapters/mutation/lane_lifecycle/merge.py`: the preview and the replay check use it.
- `src/ethos/contracts/codes/gaps.toml`: the row of `merge_request_stale` states its detail.
- A consumer that compares the whole gap text with `merge_request_stale` now sees a detail after the
  colon; ETHOS reads gap codes through `gap_code`, and no site in the repository compares the whole
  text.
