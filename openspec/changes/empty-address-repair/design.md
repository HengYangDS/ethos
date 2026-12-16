# Design

## Context

See proposal.md for why. Facts read at `4125e088e`:

- The history reader parses `author Name <> <time>` into an identity whose email is `""`.
- The correction validator applies one rule to both `expected` and `replacement`: each of `name`
  and `email` is a string, equals its own stripped form, is non-empty, and holds none of `\r`,
  `\n`, NUL, `<` or `>`. An empty `expected` email is therefore refused as
  `history_repair_correction_invalid`.
- The replacement payload compares the recorded identity with `expected` as two mappings, then
  writes `replacement`.
- Git writes `Name <>` and exits 0 when the effective email is empty, from an empty `GIT_*_EMAIL`
  or an empty `user.email`; `git var GIT_COMMITTER_IDENT` reports `Name <>` with exit 0 in the same
  cases. With no email configured at all, Git derives a host address instead; that is the separate
  defect `defects/product-commit-derived-identity.md`.
- One function reads a prospective identity, `prospective_identity_gaps`. It runs `git var
GIT_<ROLE>_IDENT` only for a role the commit policy constrains, and refuses only a line it cannot
  parse; `Name <>` parses, so an empty address passes. It has two callers: the lifecycle commit
  creator, for every commit object the product makes, and the `commit-msg` hook's admission, for an
  ordinary `git commit`.
- The signed-tag creator reads its tagger from `git var GIT_COMMITTER_IDENT` when it creates a tag,
  and takes the original tagger line unchanged when it re-creates one; it parses the line and does
  not call the identity read.

## Goals / Non-Goals

Goals: a correction can name an empty recorded address, and only where the address is really
empty; no new object the product creates or admits carries an empty address.

Non-goals: the derived host address (its own defect); the rebuild path, which reads no correction;
any change to which commits a correction may select or to the re-signing of descendants; the
tagger line of a re-created tag, which keeps the original object's attribution by design.

## Decisions

1. **The two sides of a correction are validated apart.** One rule checks an identity's text, and
   it takes whether an empty email is allowed: `expected` allows it, `replacement` does not. The
   rule stays in one place. Rejected: allowing an empty `replacement` email for symmetry; the repair
   would then write the defect it removes.
2. **Matching stays exact.** The reader and the comparison do not change, so an empty `expected`
   email equals only an empty recorded email and cannot select a commit that has an address; a
   mismatch keeps `history_repair_expected_identity_mismatch`.
3. **The empty-address refusal lives in the one prospective-identity reader, for every role.**
   `prospective_identity_gaps` reads both roles for every commit, refuses an empty email with the
   role's `commit_<role>_identity_unavailable` code, and still compares with a declared identity
   only for a constrained role. Both callers inherit it: every lifecycle commit, and an ordinary
   `git commit` through the installed `commit-msg` hook, which is how an empty address most likely
   reaches a governed history. Rejected: setting `user.useConfigOnly=true` in the product's Git
   environment; it refuses an absent email but not an empty one, and it changes the derived-address
   defect's behaviour, which is out of scope. Rejected: a second check beside the creator only; the
   hook would still admit the case that motivates the Change.
4. **A fresh tagger is checked before signing.** The signed-tag creator refuses an empty email in
   the tagger it reads with `release_tag_tagger_identity_unavailable`, registered beside the other
   release-tag codes, before it writes the signing attempt. A re-created tag's original line is not
   checked (non-goal above).
5. **Codes.** `commit_author_identity_unavailable` and `commit_committer_identity_unavailable` are
   already admitted by the `commit_` family prefix of `src/ethos/contracts/codes/gaps.toml`; only
   the tagger code is new. A malformed correction, an empty replacement included, keeps
   `history_repair_correction_invalid`.

## Risks / Trade-offs

- [A repository whose environment yields an empty address now has its commits refused instead of
  written, by the product and by the hook] → this is the intent; the refusal names the role, and the
  repair is to set the repository's `user.email`. A commit made with `--no-verify` is still admitted
  locally, as for every other `commit-msg` rule.
- [The identity read now runs for unconstrained roles: two `git var` calls per commit] → each is a
  local process of a few milliseconds; the Change's tests measure no regression in the commit tests'
  duration.
