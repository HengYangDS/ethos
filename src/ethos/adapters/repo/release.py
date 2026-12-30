"""Observe exact accepted release subjects and their native version materials."""

import json
import shlex
import tomllib
from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.commit.admission import commit_policy_for_revision
from ethos.adapters.repo.commit.admission import commit_policy_report
from ethos.adapters.repo.commit.integration import validate_replayed_commits
from ethos.adapters.repo.commit.provenance import accepted_provenance
from ethos.adapters.repo.commit.provenance import lane_creation_boundary
from ethos.adapters.repo.commit.repaired import completed_signature_repair
from ethos.adapters.repo.commit.repaired import repaired_object_provenance
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_attestation import recover_plan
from ethos.adapters.repo.git_object import observe_git_object
from ethos.adapters.repo.git_object import zero_oid
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.branch.roles import strict_branch_role_policy_from_release_text
from ethos.contracts.outcome import present
from ethos.contracts.outcome import require
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.value import mutable_json
from ethos.repository.release.changelog import changelog_errors
from ethos.repository.release.changelog import semver_from_text
from ethos.repository.release.configuration import release_config_from_text
from ethos.repository.release.publication import publication_ref_role

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.branch.roles import BranchRolePolicy
    from ethos.contracts.plan import TransitionPlan


def release_branch_policy(root: Path) -> BranchRolePolicy:
    """Keep release roles anchored to current accepted policy, not candidate edits."""
    policy = load_branch_role_policy(root)
    committed = strict_branch_role_policy_from_release_text(
        committed_file_text(root, ref_head(root, policy.accepted_branch), binding_path("release"))
    )
    require(policy == committed, "release_branch_policy_changed")
    return policy


def release_selection_command(
    root: Path,
    *,
    head: str,
    previous: str,
    base: str = "",
    apply: bool = False,
    identity_transition: bool = False,
) -> str:
    """Render one exact release selection; a hook requests preview, never authority."""
    return shlex.join(
        (
            "ethos",
            "land",
            "--release",
            "--expect-head",
            head,
            "--release-head",
            previous,
            *(("--release-base", base) if base else ()),
            *(("--identity-transition",) if identity_transition else ()),
            *(("--apply", "--authorize") if apply else ()),
            "--root",
            str(root),
            "--json",
        )
    )


def _version_value(name: str, raw: str) -> str:
    """Decode native version fields, not lockfiles or arbitrary string occurrences."""
    if name == load_repository_paradigm().release.version_file:
        return semver_from_text(raw)
    payload = json.loads(raw) if name.endswith(".json") else tomllib.loads(raw)
    require(isinstance(payload, dict), "release_version_source_not_object")
    source = payload if name.endswith(".json") else payload.get("project", {})
    require(isinstance(source, dict), "release_version_source_not_object")
    if "version" not in source:
        return ""
    require("version" not in source.get("dynamic", ()), "release_version_source_dynamic")
    value = source["version"]
    require(isinstance(value, str), "release_version_source_not_text")
    return semver_from_text(value + "\n")


def committed_release_version(root: Path, revision: str) -> dict[str, str]:
    """Resolve committed version inputs and reject conflicting native owners."""
    listed = run_git(
        root,
        "ls-tree",
        "-z",
        revision,
        "--",
        load_repository_paradigm().release.version_file,
        "package.json",
        "pyproject.toml",
        text=False,
        check=False,
    )
    require(not listed.returncode, "release_version_source_unreadable")
    values = {}
    for entry in filter(None, listed.stdout.split(b"\0")):
        metadata, raw_path = entry.split(b"\t", 1)
        mode, kind, oid = metadata.split()
        name = raw_path.decode()
        gap = f"release_version_source_invalid:{name}"
        require(mode in {b"100644", b"100755"} and kind == b"blob", gap)
        raw = run_git(root, "cat-file", "blob", oid.decode()).stdout
        try:
            value = _version_value(name, raw)
        except (TypeError, ValueError) as error:
            raise ValueError(gap) from error
        if value:
            values[name] = value
    require(values, "release_version_source_missing")
    require(len(set(values.values())) == 1, "release_version_source_ambiguous")
    return {"version": next(iter(values.values())), "source": ",".join(sorted(values))}


def declared_release_tag(root: Path, ref: str) -> bool:
    """Select only the release tags declared by current committed policy."""
    policy = release_branch_policy(root)
    declaration = release_config_from_text(
        committed_file_text(root, ref_head(root, policy.accepted_branch), binding_path("release"))
    )
    tags = tuple(declaration.get("protected_refs", {}).get("tags", ()))
    return bool(publication_ref_role(policy, ref, tags)[2])


def _version_tag(version: str) -> str:
    """Name the release tag of one version: the declared `v*` form."""
    return f"v{version}"


def release_tag_name(root: Path, head: str) -> str:
    """Return the release tag that the committed version names for this head."""
    return _version_tag(committed_release_version(root, head)["version"])


def release_tag_policy(root: Path, head: str, name: str) -> dict[str, str]:
    """Bind a requested tag to exact committed declaration and native version."""
    require(declared_release_tag(root, f"refs/tags/{name}"), "release_tag_not_declared")
    version = committed_release_version(root, head)
    require(name == _version_tag(version["version"]), "release_tag_version_mismatch")
    changelog = load_repository_paradigm().release.changelog
    if errors := changelog_errors(
        committed_file_text(root, head, changelog), target=version["version"]
    ):
        raise ValueError(errors[0])
    return version


def accepted_release_source(
    root: Path,
    head: str,
    *,
    base: str = "",
    ref: str = "",
    old: str = "",
    new: str = "",
) -> dict[str, object]:
    """Validate exact accepted content without claiming historical signatures."""
    policy = release_branch_policy(root)
    accepted_ref = f"refs/heads/{policy.accepted_branch}"
    current = ref_head(root, accepted_ref)
    plan, mapped = _tag_provenance(root, ref, new)
    maintenance = (
        str(plan.facts.get("values", {}).get("release_request", {}).get("base") or "")
        if plan
        else ""
    )
    if ref.startswith("refs/tags/") and new:
        tag = observe_git_object(root, new, "annotated-tag")
        require(
            not tag["required_gaps"] and tag["peeled_commit"] == head,
            "release_tag_source_untrusted",
        )
        require(
            head == current or plan is not None or mapped is not None or base,
            "release_tag_source_untrusted",
        )
    if plan is not None and maintenance and mapped is None:
        require(plan.facts.get("head") == head, "release_maintenance_source_mismatch")
        require(not base or base == maintenance, "release_base_not_exact_ancestor")
        base = maintenance
    require(
        bool(base) or head == current or plan is not None or mapped is not None,
        "release_source_not_current_accepted",
    )
    if base:
        require(
            ref_head(root, base) == base and is_ancestor(root, base, head),
            "release_base_not_exact_ancestor",
        )
        require(
            not observe_git_object(root, base, "commit")["required_gaps"],
            "release_base_signature_untrusted",
        )
        commit_policy = commit_policy_for_revision(root, current)
        gaps = list(
            cast(
                "list[str]",
                commit_policy_report(root, commit_policy, base, verify_trust=False)[
                    "required_gaps"
                ],
            )
        )
        gaps += validate_replayed_commits(
            root,
            baseline_commit=base,
            proposed_commit=head,
            policy=commit_policy,
        )
        require(not gaps, *gaps)
    source = observe_git_object(root, head, "commit")
    require(not source["required_gaps"], "release_source_signature_untrusted")
    closeout = present(
        accepted_provenance(
            root,
            accepted_ref=accepted_ref,
            candidate_ref=f"refs/heads/{policy.candidate_branch}",
            head=base or head,
        ),
        "accepted_closeout_effect_not_attested",
    )
    accepted_effect = closeout.attestation.model_dump(mode="json")
    if plan is not None and maintenance:
        require(
            mutable_json(plan.prior_attestations["accepted_effect"]) == accepted_effect,
            "release_maintenance_accepted_evidence_changed",
        )
    return {
        "accepted_ref": accepted_ref,
        "head": head,
        **({"base": base} if base else {}),
        "accepted_effect": accepted_effect,
        "accepted_plan": closeout.plan.digest,
        "provenance": closeout.projection(),
        "source": source,
        **({"publication": {"ref": ref, "old": old, "new": new}} if ref else {}),
        **(
            {
                "release": {
                    "plan_digest": plan.digest,
                    "operation": "release.promote",
                    "base": base,
                    "proof_attestation_id": str(plan.prior_attestations["proof"]["id"]),
                }
            }
            if maintenance and plan is not None
            else {}
        ),
        **_qualification(plan, mapped),
        "recreated_tag": mapped is not None,
    }


def accepted_delivery_report(
    root: Path,
    *,
    head: str,
    proposed: str,
    target: str,
    remote_head: str,
    remote: str,
    source: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Describe accepted-content reuse without pretending the remote is accepted.

    No contribution range is introduced at this boundary. Current source trust,
    accepted effect and policy remain independently checked.
    """
    try:
        accepted = (
            source
            if source is not None
            else accepted_release_source(root, head, ref=target, old=remote_head, new=proposed)
        )
        require(
            accepted.get("head") == head
            and accepted.get("publication") == {"ref": target, "old": remote_head, "new": proposed},
            "release_source_binding_mismatch",
        )
        policy = commit_policy_for_revision(root, head)
    except (OSError, TypeError, ValueError) as error:
        return {"verdict": "block", "required_gaps": [str(error)]}
    return {
        "verdict": "pass",
        "state": "accepted_content",
        "update_kind": "accepted",
        "target_ref": target,
        "remote_name": remote,
        "remote_head": remote_head,
        "proposed_head": proposed,
        "proposed_commit": head,
        "baseline_commit": head,
        "baseline_ref": accepted["accepted_ref"],
        "baseline_source": "accepted_effect",
        "accepted_plan": accepted["accepted_plan"],
        "accepted_provenance": accepted["provenance"],
        "policy": policy.projection(),
        "revisions": [],
        "checked_commit_count": 0,
        "violations": [],
        "required_gaps": [],
        "signature_verification": "accepted_source_only",
        "history_signature_claimed": False,
    }


def release_ref_subject(
    root: Path,
    *,
    ref: str,
    old: str,
    new: str,
    allow_identical: bool = False,
    base: str = "",
) -> str:
    """Require native release identity; callers separately admit proof and intent."""
    policy = release_branch_policy(root)
    accepted_head = ref_head(root, policy.accepted_branch)
    head = accepted_head
    if ref.startswith("refs/tags/"):
        selected = immutable_tag_commit(
            root, ref=ref, old=old, new=new, allow_identical=allow_identical
        )
        if selected != head and not allow_identical and not base:
            base = lane_creation_boundary(root, selected)
            require(base, "release_tag_source_untrusted")
        head = selected
        release_tag_policy(root, head, ref.removeprefix("refs/tags/"))
    else:
        require(new == head, "release_source_not_current_accepted")
        require(
            old == zero_oid(root) or is_ancestor(root, old, new),
            "release_not_fast_forward",
        )
    accepted_release_source(
        root,
        head,
        base=base,
        ref=ref if allow_identical else "",
        new=new if allow_identical else "",
    )
    require(
        ref_head(root, policy.accepted_branch) == accepted_head,
        "release_source_not_current_accepted",
    )
    return head


def release_provenance(
    root: Path, *, ref: str, oid: str, accepted_as: str = "", released: str = ""
) -> TransitionPlan | None:
    """Read the original completed tag-only effect, never a new acceptance registry.

    `accepted_as` is the replacement a verified repair mapped the released commit to; the
    accepted-history check then applies to it, since the original commit left that history.
    `released` is that commit where a verified rebuild names it, so its tag need not be here: the
    verified pairs bind the peel, and only an empty `released` reads the original tag again.
    """
    plan = recover_plan(
        root,
        operation="release.promote",
        desired=oid,
        ref_name=ref,
        current_postconditions=False,
    )
    if plan is None:
        return None
    effect = git_effect_from_plan(plan)
    update = effect.updates.get(ref)
    require(
        ref.startswith("refs/tags/")
        and update is not None
        and (update.expected, update.desired) == (zero_oid(root), oid),
        "release_tag_source_untrusted",
    )
    if plan.facts.get("values", {}).get("release_request", {}).get("base"):
        require(set(effect.updates) == {ref}, "release_maintenance_effect_invalid")
    else:
        policy = release_branch_policy(root)
        if not released:
            source = observe_git_object(root, oid, "annotated-tag")
            require(not source["required_gaps"], "release_tag_source_untrusted")
            released = str(source["peeled_commit"])
        require(
            effect.assertions.get(f"refs/heads/{policy.accepted_branch}") == released
            and plan.facts.get("head") == released
            and is_ancestor(root, accepted_as or released, ref_head(root, policy.accepted_branch)),
            "release_tag_source_untrusted",
        )
    return plan


def _tag_provenance(
    root: Path, ref: str, new: str
) -> tuple[TransitionPlan | None, tuple[TransitionPlan | None, str, dict[str, object]] | None]:
    """A tag's release record, else the re-tag or rebuild that binds the re-created tag."""
    if not (ref.startswith("refs/tags/") and new):
        return None, None
    plan = release_provenance(root, ref=ref, oid=new)
    mapped = mapped_release_provenance(root, ref=ref, oid=new) if plan is None else None
    return (plan, mapped) if mapped is None else (mapped[0], mapped)


def _qualification(
    plan: TransitionPlan | None,
    mapped: tuple[TransitionPlan | None, str, dict[str, object]] | None,
) -> dict[str, object]:
    """The tag's qualification: its original record's proof, or its rebuild's result."""
    if plan is not None:
        return {"qualification": release_qualification(plan)}
    if mapped is not None:
        return {"qualification": mapped[2]}
    return {}


def mapped_release_provenance(
    root: Path, *, ref: str, oid: str
) -> tuple[TransitionPlan | None, str, dict[str, object]] | None:
    """Follow a re-created tag to its original's qualification, by its receipt or its rebuild.

    Returns the original release plan when the original has a record, and otherwise the
    qualification of the applied rebuild that re-created the tag, with the original tag object.
    The receipt or the rebuild's pairs bind the exact re-created object, and the original tag's own
    record decides its qualification (DR-0018).
    """
    policy = release_branch_policy(root)
    _selected, members = read_attestation_set(root)
    receipts = [
        item
        for item in members
        if item.predicate == "release:mapped-retag" and item.subject == f"git:annotated-tag:{oid}"
    ]
    require(len(receipts) <= 1, "release_retag_receipt_ambiguous")
    if not receipts:
        return _rebuilt_release(root, ref, oid)
    body = receipts[0].payload.body
    original = str(body.get("original_tag") or "")
    source = observe_git_object(root, oid, "annotated-tag")
    mapped = str(body.get("mapped_target") or "")
    require(
        body.get("tag") == ref.removeprefix("refs/tags/")
        and not source["required_gaps"]
        and source["peeled_commit"] == mapped,
        "release_retag_receipt_mismatch",
    )
    released = str(observe_git_object(root, original, "annotated-tag")["peeled_commit"])
    repair = repaired_object_provenance(
        root, old=released, new=ref_head(root, policy.accepted_branch)
    )
    repaired = repair.get("mapping") if repair is not None else None
    require(
        isinstance(repaired, dict)
        and repaired.get(released) == mapped
        and repair is not None
        and repair.get("attestation_id") == body.get("mapping_attestation_id"),
        "release_retag_mapping_unverified",
    )
    plan = release_provenance(root, ref=ref, oid=original, accepted_as=mapped)
    return present(plan, "release_qualification_missing"), original, {}


def _rebuilt_release(
    root: Path, ref: str, oid: str
) -> tuple[TransitionPlan | None, str, dict[str, object]] | None:
    """Follow a tag that a rebuild moved to its original's qualification, through its pairs."""
    made = completed_signature_repair(root, new=oid)
    if made is None:
        return None
    source = observe_git_object(root, oid, "annotated-tag")
    mapped, original = str(source["peeled_commit"]), str(made["old"])
    originals = {image: old for old, image in cast("dict[str, str]", made["mapping"]).items()}
    require(not source["required_gaps"] and mapped in originals, "release_tag_source_untrusted")
    plan = release_provenance(
        root, ref=ref, oid=original, accepted_as=mapped, released=originals[mapped]
    )
    if plan is None:
        # The head the rebuild put in place, not today's tip: the tag's proof must not drift when
        # the accepted line moves after the rebuild.
        accepted = str(made["accepted_head"])
        require(
            accepted and is_ancestor(root, mapped, accepted), "release_source_not_current_accepted"
        )
        return None, original, rebuilt_tag_qualification(made, mapped, accepted)
    return plan, original, {}


def rebuilt_tag_qualification(
    made: Mapping[str, object], mapped: str, accepted_head: str
) -> dict[str, object]:
    """The qualification of a rebuilt tag whose original has no release record: its result."""
    return {
        "recreated_tag": True,
        "rebuild": {
            "attestation_id": str(made["attestation_id"]),
            "plan_digest": str(made["plan_digest"]),
            "original": str(made["old"]),
            "mapped": mapped,
            "accepted_head": accepted_head,
        },
    }


def release_qualification(plan: TransitionPlan) -> dict[str, object]:
    """Return the proof a release record bound, as embedded, and the commit that proof proved."""
    proof = plan.prior_attestations.get("proof")
    recorded = cast("dict[str, object]", mutable_json(proof)) if isinstance(proof, Mapping) else {}
    recorded["proven_commit"] = str(plan.facts.get("head") or "")
    return {"proof_attestation_id": str(recorded.get("id") or ""), "proof": recorded}


def release_publication_head(root: Path, *, ref: str = "", new: str = "") -> str:
    """Select the exact attested release source; arbitrary historical tags grant nothing."""
    policy = release_branch_policy(root)
    current = ref_head(root, policy.accepted_branch)
    if not ref.startswith("refs/tags/") or not new:
        return current
    source = observe_git_object(root, new, "annotated-tag")
    selected = str(source["peeled_commit"])
    if selected == current:
        return current
    plan = release_provenance(root, ref=ref, oid=new)
    if plan is None and mapped_release_provenance(root, ref=ref, oid=new) is not None:
        return selected
    return selected if plan is not None else current


def immutable_tag_commit(root: Path, *, ref: str, old: str, new: str, allow_identical: bool) -> str:
    """Validate signature, native header, message and immutable identity for any admitted tag."""
    source = observe_git_object(root, new, "annotated-tag")
    require(not source["required_gaps"], "release_tag_source_untrusted")
    header, _separator, message = run_git(root, "cat-file", "tag", new).stdout.partition("\n\n")
    names = [line.removeprefix("tag ") for line in header.splitlines() if line.startswith("tag ")]
    require(names == [ref.removeprefix("refs/tags/")], "release_tag_name_mismatch")
    named = load_repository_paradigm().names_private_address(message)
    require(not named, "release_tag_message_private_address")
    require(
        old == zero_oid(root) or (allow_identical and old == new),
        "release_tag_immutable",
    )
    return str(source["peeled_commit"])


def release_checkout_gaps(root: Path, head: str, *, base: str = "") -> list[str]:
    """Require the exact clean accepted checkout before local release effects."""
    policy = release_branch_policy(root)
    branch = current_branch(root)
    selected = (
        policy.role_for_branch(branch) == "work_lane" if base else branch == policy.accepted_branch
    )
    if not selected or current_tracked_head(root) != head:
        return ["release_accepted_root_required"]
    status = run_git(root, "status", "--porcelain", check=False)
    return ["release_worktree_dirty"] if status.returncode or status.stdout.strip() else []
