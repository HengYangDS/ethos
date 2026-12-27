# Design

## Context

See the [proposal](proposal.md). Read at the lane base `0db71b3b1`:

- `promote_release(root, *, head, previous, tag="", apply=False, authorized=False,
identity_transition=False, base="")` (`src/ethos/adapters/mutation/accepted/release.py:392`).
  Its only production caller, `release_accepted_head`
  (`src/ethos/application/land/operation.py:470`), passes no `tag`; the CLI has had no tag field
  since `release-tag-argument-removal` (2026-12-07).
- `_selection_tag(root, head, previous, tag)` (`release.py:296`) returns the supplied tag when
  one is given, otherwise `release_tag_name(root, head)`; when `head` is empty it returns
  `("", None)` and the later `release_exact_coordinates_required` refusal decides.
- `ReleaseSelection` carries the resolved `tag`; `_observe` checks it with `release_tag_policy`;
  `data["tag"]` reports it.
- Two test call sites pass `tag=`: `tests/unit/cli/land/test_release.py` (the fault matrix uses
  `tag=""` for one combination and `"v1.2.3"` otherwise; the killed-writer script passes
  `tag='v1.2.3'`).

## Goals / Non-Goals

Goals:

- No caller can name the release tag through `promote_release`.
- The derived tag is unchanged: `release_tag_name(root, head)` from the committed version.
- Every existing test passes with the derived tag.

Non-Goals:

- A tag-name template (D-248: not built).
- Changing `release_tag_policy`, the CLI surface, the hook next action or documentation.

## Decisions

**D1. Remove the parameter, not only its assertion.** With the parameter gone there is one source
of the tag name inside the release owner: `release_tag_name`. A kept no-op parameter would keep a
hand-supplied value whose only effect is a mismatch.

**D2. `_selection_tag` keeps the block path.** With no supplied tag, the helper only derives:
when `head` is empty it returns `("", None)` so the existing `release_exact_coordinates_required`
gap decides; a head with no committed version returns the version owner's block as before. No
behavior changes on that path.

**D3. Tests derive the tag.** The two call sites stop passing `tag=`. In the fault matrix the
one `tag=""` combination (before-cas with independent mirror) was the untagged request; every
request now derives `v1.2.3`, the fixture's committed version, which the assertions already
expect.

## Risks / Trade-offs

- None outside the release adapter: no production caller passes the parameter. A caller outside
  this repository that imports `promote_release` would get a TypeError; the product surface is
  the CLI, and no such caller is known.

## Migration Plan

One lane: the signature change, the test updates, a full precheck and proof, then the normal
landing. Rollback is the revert of the commit.

## Open Questions

None.
