"""One transient release request's exact coordinates and their derived refs."""

from dataclasses import dataclass
from pathlib import Path

from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git_object import zero_oid
from ethos.adapters.repo.release import immutable_tag_commit
from ethos.adapters.repo.release import release_branch_policy
from ethos.adapters.repo.release import release_selection_command
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.semantic import canonical_json_digest


@dataclass(frozen=True)
class ReleaseSelection:
    """One transient release request, not another lifecycle or policy carrier."""

    root: Path
    head: str
    previous: str
    tag: str
    branch: str
    identity_transition: bool = False
    base: str = ""

    @property
    def ref(self) -> str:
        return f"refs/heads/{self.branch}"

    def request(self) -> dict[str, str | bool]:
        return {
            "head": self.head,
            "previous": self.previous,
            "tag": self.tag,
            "release_ref": self.ref,
            **({"identity_transition": True} if self.identity_transition else {}),
            **({"base": self.base} if self.base else {}),
        }

    @property
    def stored(self) -> Path:
        return (
            Path(git_common_dir(self.root))
            / "ethos/requests/release"
            / (canonical_json_digest(self.request()) + ".json")
        )

    @property
    def signing(self) -> Path:
        return self.stored.with_suffix(".signing")

    def command(self) -> str:
        return release_selection_command(
            self.root,
            head=self.head,
            previous=self.previous,
            base=self.base,
            tag=self.tag,
            apply=True,
            identity_transition=self.identity_transition,
        )

    @property
    def changes_ref(self) -> bool:
        """Name whether the release ref itself moves; base mode asserts it instead."""
        return not self.base and self.previous != self.head

    @property
    def reserves_update(self) -> bool:
        """Name whether this selection asks for any update: a ref move or a new tag."""
        return self.changes_ref or bool(self.tag)

    def holds_tag(self, existing: str) -> bool:
        """Name whether an existing tag object is this release's admitted tag of its head.

        The admission is the one the pre-push hook applies: a trusted annotated object whose
        header names this tag and whose message names no private address.
        """
        try:
            return (
                immutable_tag_commit(
                    self.root,
                    ref=f"refs/tags/{self.tag}",
                    old=zero_oid(self.root),
                    new=existing,
                    allow_identical=False,
                )
                == self.head
            )
        except ValueError:
            return False

    def effect(
        self, accepted_ref: str, tag_oid: str = "", *, include_tag: bool = True
    ) -> GitEffect:
        """Assert aligned branches; reserve updates for actual state changes."""
        policy = release_branch_policy(self.root)
        assertions = (
            {
                f"refs/heads/{branch}": ref_head(self.root, branch)
                for branch in (
                    policy.accepted_branch,
                    policy.candidate_branch,
                    policy.release_branch,
                    current_branch(self.root),
                )
            }
            if self.base
            else {accepted_ref: self.head}
        )
        updates = {}
        if self.changes_ref:
            updates[self.ref] = GitRefUpdate(expected=self.previous, desired=self.head)
        else:
            assertions[self.ref] = self.previous if self.base else self.head
        if self.tag and include_tag:
            updates[f"refs/tags/{self.tag}"] = GitRefUpdate(
                expected=zero_oid(self.root), desired=tag_oid
            )
        return GitEffect(updates=updates, assertions=assertions)
