"""Committed repository profile observation adapter."""

import tomllib
from typing import TYPE_CHECKING
from typing import NamedTuple

from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import read_objects
from ethos.adapters.repo.git_object import resolve_revisions
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.branch.roles import declared_role_names
from ethos.contracts.paradigm.declaration import binding_path
from ethos.repository.openspec.audit import accepted_spec_root_gaps
from ethos.repository.profile import INVALID_PROFILE_ERROR
from ethos.repository.profile import IndependentVerificationPolicy
from ethos.repository.profile import RepositoryProfile
from ethos.repository.profile import load_repository_profile
from ethos.repository.profile import repository_profile_from_text

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def load_committed_repository_profile(
    root: Path,
    tree_ref: str,
    *,
    environment: Mapping[str, str] | None = None,
) -> RepositoryProfile:
    """Load one profile from an exact committed Git tree."""
    result = run_git(
        root,
        "show",
        f"{tree_ref}:{binding_path('profile')}",
        check=False,
        env=environment,
    )
    if result.returncode == 0:
        return repository_profile_from_text(root, exists=True, text=result.stdout)
    commit = run_git(
        root,
        "rev-parse",
        "--verify",
        f"{tree_ref}^{{commit}}",
        check=False,
        env=environment,
    )
    if commit.returncode == 0:
        return repository_profile_from_text(root, exists=False, text="")
    message = "repository_tree_ref_invalid"
    raise ValueError(message)


def repository_identity(
    root: Path,
    *,
    tree_ref: str | None = None,
    environment: Mapping[str, str] | None = None,
) -> str:
    """Return the profile-bound repository identity without inventing a Commitment."""
    profile = (
        load_committed_repository_profile(root, tree_ref, environment=environment)
        if tree_ref is not None
        else load_repository_profile(root)
    )
    return _profile_identity(profile)


def repository_identities(
    root: Path,
    tree_refs: tuple[str, ...],
    *,
    environment: Mapping[str, str] | None = None,
    historical: bool | frozenset[str] = False,
    optional: frozenset[str] = frozenset(),
) -> dict[str, str]:
    """Read every selected relationship afresh; historical revisions skip today's schema."""
    selected = tuple(dict.fromkeys(tree_refs))
    if isinstance(historical, bool):
        past = frozenset(selected) if historical else frozenset()
    else:
        past = historical
    if len(selected) <= 2:
        return _sequential_identities(root, selected, past, optional, environment)
    return _batched_identities(root, selected, past, optional, environment)


def _sequential_identities(
    root: Path,
    selected: tuple[str, ...],
    past: frozenset[str],
    optional: frozenset[str],
    environment: Mapping[str, str] | None,
) -> dict[str, str]:
    identities: dict[str, str] = {}
    for revision in selected:
        reader = historical_repository_identity if revision in past else repository_identity
        try:
            identities[revision] = reader(root, tree_ref=revision, environment=environment)
        except ValueError:
            if revision not in optional:
                raise
    return identities


def _decode_identity(root: Path, payload: bytes, object_id: str, *, historical: bool) -> str:
    if historical:
        return _historical_identity(payload)
    return _profile_identity(
        repository_profile_from_text(root, exists=bool(object_id), text=payload.decode("utf-8"))
    )


def _batched_identities(
    root: Path,
    selected: tuple[str, ...],
    past: frozenset[str],
    optional: frozenset[str],
    environment: Mapping[str, str] | None,
) -> dict[str, str]:
    """Read many revisions in one object read; an optional one that does not decode is skipped."""
    try:
        observed = resolve_revisions(
            root,
            tuple(f"{revision}:{binding_path('profile')}" for revision in selected),
            environment=environment,
        )
        object_ids = tuple(dict.fromkeys(identity for identity in observed.values() if identity))
        payloads = dict(
            zip(object_ids, read_objects(root, object_ids, environment=environment), strict=True)
        )
    except ValueError:
        # An all-or-nothing read would drop an optional revision that failed alone.
        return _sequential_identities(root, selected, past, optional, environment)
    decoded: dict[tuple[str, bool], str | None] = {}
    refused: dict[tuple[str, bool], ValueError] = {}
    identities: dict[str, str] = {}
    for revision in selected:
        key = (observed[f"{revision}:{binding_path('profile')}"], revision in past)
        if key not in decoded:
            try:
                decoded[key] = _decode_identity(
                    root, payloads.get(key[0], b""), key[0], historical=key[1]
                )
            except ValueError as error:
                decoded[key], refused[key] = None, error
        value = decoded[key]
        if value is None:
            if revision not in optional:
                raise refused[key]
            continue
        identities[revision] = value
    return identities


def retag_head_identity(
    root: Path, head: str, *, environment: Mapping[str, str] | None = None
) -> str:
    """The asking head's identity; any identity but the accepted line's current one refuses."""
    accepted = accepted_line_head(root, head, environment=environment)
    current = (
        repository_identity(root, tree_ref=accepted, environment=environment) if accepted else ""
    )
    try:
        identity = repository_identity(root, tree_ref=head, environment=environment)
    except ValueError:
        # A head that predates adoption carries no profile and is the line's own.
        if not accepted or not predates_adoption(
            root, head, accepted_head=accepted, environment=environment
        ):
            raise
        identity = current
    if identity != current:
        message = "git_effect_repository_identity_mismatch"
        raise ValueError(message)
    return identity


def retag_identity(
    root: Path,
    tags: tuple[str, ...],
    head: str,
    *,
    recorded: bool,
    environment: Mapping[str, str] | None = None,
) -> str:
    """The tag objects' one identity and the asking head's, which must be the current one."""
    read = object_identities(root, tags, head=head, environment=environment)
    identity = (
        object_identities(root, (head,), head=head, environment=environment)[head]
        if recorded
        else retag_head_identity(root, head, environment=environment)
    )
    if len(set(read.values())) != 1:
        message = "git_effect_repository_identity_mismatch"
        raise ValueError(message)
    return identity


def _profile_identity(profile: RepositoryProfile) -> str:
    if profile.state != "valid" or profile.declaration is None:
        raise ValueError(INVALID_PROFILE_ERROR)
    return f"repository:{profile.declaration.profile_id}"


def historical_identity_refusal() -> str:
    """The refusal of a past tree whose stable identity cannot be read."""
    return f"repository_historical_identity_invalid:{binding_path('profile')}"


def accepted_line_head(
    root: Path, head: str | None = None, *, environment: Mapping[str, str] | None = None
) -> str:
    """Resolve the accepted line's head, or '' when the repository names none."""
    return accepted_line(root, head, environment=environment)[1]


def accepted_line(
    root: Path, head: str | None = None, *, environment: Mapping[str, str] | None = None
) -> tuple[str, str]:
    """Resolve the accepted line's ref and head, or two empty strings when none is named.

    The standard accepted ref answers when it exists. Before the accepted role is renamed it
    does not, and the table committed at `head` (the asking root's HEAD when none is given)
    names the legacy accepted ref. Neither a HEAD nor a caller's revision stands in for the
    line, HEAD is read only when the standard ref is missing, and a head that is given and
    empty names no line.
    """
    accepted = BranchRolePolicy().accepted_branch
    if standard := ref_head(root, f"refs/heads/{accepted}", environment=environment):
        return f"refs/heads/{accepted}", standard
    if head is None:
        head = ref_head(root, "HEAD", environment=environment)
    if not head:
        return "", ""
    table = run_git(
        root, "show", f"{head}:{binding_path('workspace')}", check=False, env=environment
    )
    if table.returncode:
        return "", ""
    try:
        legacy = declared_role_names(table.stdout).get("accepted_branch", "")
    except TypeError, ValueError:
        return "", ""
    if not legacy or legacy == accepted:
        return "", ""
    line = ref_head(root, f"refs/heads/{legacy}", environment=environment)
    return (f"refs/heads/{legacy}", line) if line else ("", "")


def adoption_classification(
    root: Path, revision: str, *, accepted_head: str, environment: Mapping[str, str] | None = None
) -> str:
    """Classify a revision whose profile cannot be read, from committed history alone.

    "adopted": no commit of its history carries the profile path and the accepted head descends
    from it. "dropped": its history carried the profile, or is too shallow to show that it never
    did. "unshared": neither.
    """
    if not revision or revision in {"0" * 40, "0" * 64} or not accepted_head:
        return "unshared"
    # Every parent of a merge is walked: a merge that kept no profile must not hide a side that
    # carried one.
    carried = run_git(
        root,
        "log",
        "-1",
        "--full-history",
        "--format=%H",
        revision,
        "--",
        binding_path("profile"),
        check=False,
        env=environment,
    )
    shallow = run_git(root, "rev-parse", "--is-shallow-repository", check=False, env=environment)
    if carried.returncode or carried.stdout.strip() or shallow.stdout.strip() != "false":
        return "dropped"
    descended = run_git(
        root, "merge-base", "--is-ancestor", revision, accepted_head, check=False, env=environment
    )
    return "adopted" if descended.returncode == 0 else "unshared"


def predates_adoption(
    root: Path, revision: str, *, accepted_head: str, environment: Mapping[str, str] | None = None
) -> bool:
    """Whether a revision belongs to the adopted line without ever carrying a profile."""
    return (
        adoption_classification(
            root, revision, accepted_head=accepted_head, environment=environment
        )
        == "adopted"
    )


def historical_repository_identity(
    root: Path,
    *,
    tree_ref: str,
    environment: Mapping[str, str] | None = None,
) -> str:
    """Read stable identity from an exact past tree without applying today's profile schema."""
    result = run_git(
        root,
        "show",
        f"{tree_ref}:{binding_path('profile')}",
        check=False,
        env=environment,
        text=False,
    )
    if result.returncode:
        raise ValueError(historical_identity_refusal())
    return _historical_identity(result.stdout)


def object_identities(
    root: Path,
    revisions: tuple[str, ...],
    *,
    head: str = "",
    environment: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Read each revision's own historical identity; one that predates adoption borrows the line's.

    A tree that carries no profile is no identity of its own, and a revision on the adopted line
    from before that line was adopted carries the identity of the line's accepted head.
    """
    _, accepted = accepted_line(root, head, environment=environment)
    identities = repository_identities(
        root, revisions, environment=environment, historical=True, optional=frozenset(revisions)
    )
    missing = frozenset(revisions) - identities.keys()
    lent = frozenset(
        revision
        for revision in missing
        if accepted
        and predates_adoption(root, revision, accepted_head=accepted, environment=environment)
    )
    if lent != missing:
        raise ValueError(historical_identity_refusal())
    # One read serves every lent revision: the line's identity does not change within a batch.
    line = (
        historical_repository_identity(root, tree_ref=accepted, environment=environment)
        if lent
        else ""
    )
    for revision in lent:
        identities[revision] = line
    return identities


def profile_blocks_operation(root: Path, *, closeout: bool = False) -> bool:
    """Today's schema governs a checkout, except the accepted pre-state a closeout advances."""
    if load_repository_profile(root).state != "invalid":
        return False
    if not closeout:
        return True
    edited = run_git(root, "diff", "--quiet", "HEAD", "--", binding_path("profile"), check=False)
    try:
        historical_repository_identity(root, tree_ref="HEAD")
    except ValueError:
        return True
    return edited.returncode != 0


def historical_verification_policy(
    root: Path, action: str, *, tree_ref: str
) -> IndependentVerificationPolicy:
    """Read one past tree's declared verification mode; an unreadable declaration requires it."""
    result = run_git(root, "show", f"{tree_ref}:{binding_path('profile')}", check=False, text=False)
    try:
        policy = tomllib.loads(result.stdout.decode("utf-8")).get("independent_verification", {})
    except UnicodeDecodeError, tomllib.TOMLDecodeError:
        policy = None
    actions = policy.get("actions", {}) if isinstance(policy, dict) else {}
    owner = actions.get(action, policy) if isinstance(actions, dict) else None
    mode = owner.get("mode", "disabled") if isinstance(owner, dict) else None
    known = mode in {"disabled", "optional", "required"}
    return IndependentVerificationPolicy.model_validate({"mode": mode if known else "required"})


def _historical_identity(payload: bytes) -> str:
    message = historical_identity_refusal()
    try:
        values = tomllib.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise ValueError(message) from error
    profile_id = values.get("profile_id")
    if not isinstance(profile_id, str) or not profile_id:
        raise ValueError(message)
    return f"repository:{profile_id}"


class ProfilePostimage(NamedTuple):
    """One strict profile observation, identity and narrowly bound repair eligibility."""

    gap: str
    profile_id: str
    metadata_repair: bool


def profile_postimage(root: Path, postimages: Mapping[str, str | None]) -> ProfilePostimage:
    """Validate the strict profile and recognize only additive metadata binding repair."""
    text = postimages.get(binding_path("profile"))
    if text is None:
        return ProfilePostimage(gap="", profile_id="", metadata_repair=False)
    proposed = repository_profile_from_text(root, exists=True, text=text).declaration
    if proposed is None:
        return ProfilePostimage(gap=INVALID_PROFILE_ERROR, profile_id="", metadata_repair=False)
    current = load_repository_profile(root).declaration
    repair = False
    if (
        len(postimages) == 1
        and current is not None
        and current.openspec is not None
        and proposed.openspec is not None
    ):
        fields = ("capability_metadata", "specs_root_metadata")
        previous = {field: getattr(current.openspec, field) for field in fields}
        incoming = {field: getattr(proposed.openspec, field) for field in fields}
        restored = proposed.model_copy(
            update={"openspec": proposed.openspec.model_copy(update=previous)}
        )
        repair = (
            previous != incoming
            and all(item in incoming[field] for field in fields for item in previous[field])
            and restored == current
            and set(accepted_spec_root_gaps(root / "openspec/specs", policy=proposed.openspec))
            < set(accepted_spec_root_gaps(root / "openspec/specs", policy=current.openspec))
        )
    return ProfilePostimage("", proposed.profile_id, repair)
