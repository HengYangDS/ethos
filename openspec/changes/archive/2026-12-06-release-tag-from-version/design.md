# Design

## Context

See `proposal.md` — Why. This section names only the movers a derivation must pass through, read at
the candidate head `a306b6b74` on 2026-12-06.

A release request reaches `promote_release` (`src/ethos/adapters/mutation/accepted/release.py`)
with `head`, `previous`, an optional `tag` and an optional `base`. The function builds
`ReleaseSelection`, whose `request()` is both the stored request's digest key and the
`release_request` value in the plan facts. `_observe` runs `release_tag_policy` when the selection
names a tag, requires a tag when `base` is set, and admits a preview only when a plan exists or the
release ref still must move.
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
`tag` from the committed version before it builds `ReleaseSelection`. The alternative — deriving in
`_observe` after the request digest is read — would give one release two request identities (the
stored digest would key on `""`, the plan on the name), and `_existing_plan` would either miss its
own request or find one whose facts disagree. Deriving earlier also means the effect, the plan facts
and `data.tag` all carry one value.

When `head` is empty the derivation is skipped and the existing `release_exact_coordinates_required`
gap decides; a request that cannot be admitted must not fail on a version lookup first. A head that
names no version returns at once, blocked with the version owner's own gap
(`release_version_source_missing`, `_ambiguous` or `_invalid`), before any request is stored. The
derivation runs once: a failure is never retried downstream, so no selection runs without its tag.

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

**D4. A release already made is held, not replayed.** With a tag always present, whether an effect
applies stops being "the request names a tag". `promote_release` reads four facts once, after the
release ref: whether the ref still must move, whether the existing tag is this release's admitted
tag of `head`, whether a linked worktree still trails `head`, and whether the stored request (if
any) has its effect Attestation. The tag check is the pre-push hook's own admission
(`immutable_tag_commit`: trusted annotated object, exact header name, no private address), so a tag
the hook would refuse to publish is never held. The release applies unless all four hold; the
preview, the `release_tag_already_exists` refusal and the result word read that one value.

Two consequences follow. A held release reports `unchanged`, writes nothing and reports the stored
request's Attestation. A stored request without an Attestation was stopped after its ref
transaction, so it applies again and the existing recovery records the effect it made. Without a
stored request, an existing tag is admissible only when the whole release is held: a tag at
another object, or a held tag while the release ref still must move, blocks in the preview and the
apply alike, because the request's effect creates the tag from nothing. `reserves_update` still
decides only the lock, before any ref is read.

**D5. Maintenance releases lose their separate tag rule.** Derivation runs before `_observe`, so a
base release always carries a tag, and the tag half of `release_maintenance_tag_required` becomes
unreachable. Its other half, that a base release refuses an identity transition, stays, under the
code that names it, `release_maintenance_identity_transition`. The base path's lease, lane-birth
and proof-generation checks stay untouched.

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
- [A repository without a declared `v*` tag pattern, or whose changelog does not name the version,
  could make a tagless independent ref move] → it now blocks with `release_tag_not_declared` or the
  changelog gap, like any tagged release. The paradigm already requires both of every releasing
  repository.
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
