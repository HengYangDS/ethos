# Design

## Context

See `proposal.md` — Why. This section names only the movers a derivation must pass through, read at
the candidate head `a306b6b74` on 2026-12-06.

A release request reaches `promote_release` (`src/ethos/adapters/mutation/accepted/release.py`)
with `head`, `previous`, an optional `tag` and an optional `base`. The function builds
`_Selection`, whose `request()` is both the stored request's digest key and the `release_request`
value in the plan facts. `_observe` runs `release_tag_policy` when the selection names a tag,
requires a tag when `base` is set, and admits a preview only when a plan exists or the release ref
still must move.
`_prepare_plan` creates the signed tag through `create_signed_tag`; `_execute` runs the native CAS
and keeps any pending linked-worktree sync explicit. `reserves_update` and `applies` decide the
lock, the effect and the result word; `_held_attestation` returns the effect a held request already
holds.

`release_tag_policy` (`src/ethos/adapters/repo/release.py`) already owns the naming rule: the tag
must be declared by committed policy and must equal `v` followed by `committed_release_version`,
and the released head's changelog must name that version. Today a correct tag can only be supplied;
the check never produces the name.

Three surfaces render or pass a tag today: the reference-transaction hook's next action
(`release_selection_command`, at `src/ethos/adapters/admission/git_admission.py`), the hosted
release job and the release journey, all with `--tag v<version>`; the guides
`docs/guides/release-and-publication.md` and `docs/reference/integration-and-release.md` tell a
reader to pass it. `release_publication` and the pre-push hook validate whatever tag exists through
`release_tag_policy`; they never name one.

## Goals / Non-Goals

Design-level boundaries, beyond the proposal's scope:

- One owner for the naming rule: the same function that decides whether a tag is the version's tag
  also produces the name, so derivation and check cannot disagree.
- The tag is part of the request's identity from the moment the selection exists; nothing downstream
  derives, defaults or restates it.
- Non-goal: a per-repository naming template beyond the declared pattern. Every release declaration
  read for D81 declares `v*`, and the derived form is `v` followed by the version; a template
  would join at the paradigm release declaration, read by both the derivation and the check, and
  belongs to a Change that needs it.
- Non-goal: removing `--tag`. It stays a declared assertion; removing it joins at the operation
  declaration and the hook's next action once no caller passes it.

## Decisions

**D1. Derive at selection construction, not inside observation.** `promote_release` fills an empty
`tag` from the committed version before it builds `_Selection`. The alternative — deriving in
`_observe` after the request digest is read — would give one release two request identities (the
stored digest would key on `""`, the plan on the name), and `_existing_plan` would either miss its
own request or find one whose facts disagree. Deriving earlier also means the effect, the plan facts
and `data.tag` all carry one value.

When `head` is empty the derivation is skipped and the existing `release_exact_coordinates_required`
gap decides; a request that cannot be admitted must not fail on a version lookup first.

**D2. The check stays the check.** A new `release_tag_name(root, head)` returns `v` +
`committed_release_version(root, head)["version"]`; `release_tag_policy` compares the named or
derived tag against it instead of restating `f"v{version}"`. `committed_release_version` already
reads VERSION, `package.json` or `pyproject.toml` and refuses conflicts; no second version owner is
introduced.

**D3. `--tag` becomes an assertion, not a source.** A request that names the derived name behaves
exactly as before; any other name is refused by the existing `release_tag_version_mismatch`. This
keeps the hook's next action, the hosted job, the journey and both guides working, and it makes the
hand-supplied value unable to change what is released. Removing the option is a separate decision
once no caller passes it; doing it now would break three callers and the documentation for no
behavioral gain.

**D4. A tag that already exists is held, not replayed.** With a tag always present, `applies` stops
being "a tag exists in the request" and becomes "the release ref still must move, or the derived tag
does not yet exist". A derived tag that exists, is trusted, peels to the released head and passes
the policy check is the effect the request already produced; the result is `unchanged`, nothing is
written, and `_held_attestation` reports the stored request's Attestation when it remains. A tag of
that name at another object, or one that fails trust, blocks as today.

A held tag alone is not a finished release: a writer stopped after its ref transaction and before
its effect Attestation leaves the tag in place and no record of it. So a stored request whose plan
has no Attestation still applies, and the existing recovery records the effect it made; the
Attestation the result reports and this condition are read once. `reserves_update` still decides
only the lock, before any ref is read, and the preview reads the same `applies` as the result.

**D5. Maintenance releases lose their separate tag rule.** Derivation runs before `_observe`, so a
base release always carries a tag; `release_maintenance_tag_required` and its branch become
unreachable and are deleted. The base path's lease, lane-birth and proof-generation checks stay
untouched.

**D6. One derivation, no second reader.** `data.tag`, the stored request path, the plan facts, the
effect updates and `create_signed_tag` all read the selection's tag. `release_selection_command`
keeps rendering `--tag` when the selection has one, so a next action hands the reader the derived
name as an assertion. `release_publication`, the pre-push hook and `release_ref_subject` keep
calling `release_tag_policy` on whatever tag exists.

## Risks / Trade-offs

- [A governed head with no committed version source can no longer release] → the paradigm already
  requires VERSION or a manifest version, and the failure is the existing
  `release_version_source_missing` or `_ambiguous` gap. The fleet's own Change repairs each carrier;
  a release that cannot name its version should not produce a tag.
- [An aligned mirror release that used to be a no-op now creates a tag] → intended, and stated in
  the spec's aligned-release scenario. The defect record says no product code reads the `state`
  word; external readers now see `released` only with a tag object.
- [A stored request created before this Change named `tag: ""`] → its digest no longer matches, so
  it is re-prepared as a new request; a tagged in-flight request keeps its digest and resumes
  unchanged. A partial effect from an older tagged request still reads as held because its tag,
  head and policy check are the same.
- [Every preview now reads the version] → one `ls-tree` and its blob reads on a path that already
  ran them for tagged releases and in the paradigm checks; not a hot path.
- [A repository whose version was never bumped meets its own existing tag] → blocks with
  `release_tag_already_exists` instead of silently releasing nothing, which is the D81 behavior; the
  repair is a version bump, and the gap names it.

## Migration Plan

The Change lands on `candidate/dev` and reaches users in the release after `0.2.0-beta.13`; each
governed repository's first derived release is its own Change, in the owner's order (ETHOS first).
Rollback reverts the Change: tagless requests return to `unchanged`, and tags created meanwhile stay
valid, because the older code still admits an existing trusted tag when it is named.

## Open Questions

- When `--tag` can be removed: answered by caller census after this lands; it changes no spec or
  task here.
- Whether any repository needs a naming template beyond `v*`: none does today; the extension joins
  at the paradigm release declaration and would change both the derivation and the check together.
