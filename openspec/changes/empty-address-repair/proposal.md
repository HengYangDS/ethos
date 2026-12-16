# Proposal

## Why

`ethos lane repair-signature --corrections` cannot name a commit whose recorded address is empty.
Git writes `Name <>` when a commit's email resolves to the empty string, and the repair reads that
header as an identity with an empty email; but a correction must give a non-empty name and email
on both sides, so the one correction that matches such a commit is refused before any object is
read. A governed repository holds such a commit today and cannot meet its forge's required verified
signatures through the product, and its next release waits for this repair. The same commit shows
a second gap: nothing in the product refuses to create an object whose own address is empty, so the
product's own commit and tag makers could write one.

## What Changes

- A correction's `expected` identity may name an empty email. It must still equal the commit's
  recorded identity exactly, so an empty `expected` email matches only a commit whose address is
  empty; its name stays non-empty.
- A correction's `replacement` keeps every current rule: a non-empty name and email with no `<`,
  `>`, control or surrounding-space characters. The repair can remove an empty address and never
  write one.
- Every lifecycle commit object the product creates, and every ordinary `git commit` that the
  installed `commit-msg` hook admits, refuses an empty author or committer email before Git creates
  the object, under the role's existing identity-unavailable code, whether or not the repository's
  `[commit_policy]` constrains attribution.
- A release tag refuses an empty tagger email before it is signed, under a new tagger code.
- No **BREAKING** change: a correction that was valid stays valid, and objects the product made
  before stay readable; only a new object with an empty address is refused.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: "Accepted signature repair command" gains a scenario for an empty expected
  email and an empty replacement; "Lifecycle commit objects carry the paradigm's SSH signature"
  and "Git commit-message admission validates the final subject" each gain a scenario for an empty
  effective address.
- `repository-governance`: "Release tags preserve native product version authority" gains a
  scenario for an empty tagger address.

## Impact

- Code: the correction validator in `src/ethos/adapters/repo/commit/`, the prospective identity
  read that every lifecycle commit and the `commit-msg` hook already pass through, and the signed
  tag creator; one gap code registered in `src/ethos/contracts/codes/gaps.toml`.
- Tests: the history-repair, commit-admission, commit-creation and signed-tag test modules.
- Hosts: a checkout whose Git yields an empty address is refused at `git commit` through the
  installed hook; the repair is to set `user.email`.
- Consumers: a repository with an empty recorded address can repair it with
  `lane repair-signature --corrections` once a release carries this Change.
- Out of scope: the host address that Git derives when no email is configured at all
  (`defects/product-commit-derived-identity.md`); the history rebuild path (`--rebuild`), which
  reads no correction; re-creating an existing release tag, which keeps its original tagger line.
