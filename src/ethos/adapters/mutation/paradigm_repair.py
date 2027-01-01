"""Preview or apply deterministic paradigm repairs inside one Work Lane."""

import difflib
import re
import shlex
from typing import TYPE_CHECKING
from typing import NamedTuple

from ethos.adapters.gates.native.inputs import paradigm_received_paths
from ethos.adapters.mutation.branch_roles import rename_retained_topic
from ethos.adapters.mutation.carrier_edit import apply_carrier_edits
from ethos.adapters.repo.content.observation import observed_document_origins
from ethos.adapters.repo.git import tracked_paths
from ethos.adapters.repo.git_attributes import checkout_line_endings
from ethos.adapters.toolchain.mise import MISE_CONFIG
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import object_sequence
from ethos.normalization.coercion import string_mapping
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import carrier_text
from ethos.repository.paradigm.gap import without_mark
from ethos.repository.paradigm.repair import ON_REQUEST
from ethos.repository.paradigm.repair import paradigm_repair_plan
from ethos.repository.paradigm.repair import pin_move
from ethos.repository.paradigm.repair import repair_next_action
from ethos.repository.paradigm.report import repository_paradigm_report
from ethos.repository.paradigm.toolchain import PIN_OBLIGATION
from ethos.repository.paradigm.toolchain import pin_ahead
from ethos.repository.paradigm.toolchain import pin_gap
from ethos.repository.paradigm.toolchain import pin_unread
from ethos.repository.policy.projections import PROJECTION_DECLARATIONS

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.repository.paradigm.gap import Handler
    from ethos.repository.paradigm.repair import CarrierEdit
    from ethos.repository.paradigm.repair import RepairPlan

_APPLY = "ethos lane repair-paradigm --apply --json"
_PIN_APPLY = _APPLY.replace(" --apply", " --pin --apply")
# A retired peer web repository is identity; no diff line repeats it, context included.
_WITHHELD = re.compile(r"^([ +-]\s*forge_repository\s*=).*$")


def repair_paradigm(
    *,
    root: Path,
    apply: bool = False,
    release: str | None = None,
    fill: tuple[str, ...] = (),
) -> dict[str, object]:
    """Derive the repair plan, and apply it only after exact-path prewrite admission.

    `release` asks for an upgrade: the plan first declares that release as the ETHOS selection,
    and a tree that selects a newer release blocks the request. An empty one comes from a build
    that is no release, which only reports the selection.
    """
    repo = root.resolve()
    tracked = tracked_paths(repo)
    upgrade = _asked(_upgrade(repo, tracked, release, fill), fill, repo)
    if ended := _before_plan(repo, upgrade, apply=apply):
        return ended
    received = paradigm_received_paths(repo, tracked)
    # One observation serves both reports, so no repair rewrites a verified retained original.
    origins = observed_document_origins(repo)
    report = repository_paradigm_report(
        repo,
        tracked_paths=tracked,
        received_paths=received,
        line_endings=checkout_line_endings(repo, tracked),
        retained_origins=origins,
    )
    gaps = [
        ParadigmGap(str(gap.get("obligation")), str(gap.get("carrier")), str(gap.get("repair")))
        for gap in map(string_mapping, object_sequence(report["gaps"]))
    ]
    # The pin leads the plan, so its relock is the first follow-up.
    gaps[:0] = upgrade.gaps
    plan = paradigm_repair_plan(repo, gaps, upgrade.handlers, tracked=frozenset(tracked))
    planned: dict[str, object] = {
        "verdict": "pass",
        "state": "planned" if plan.edits else "conforming" if not gaps else "report_only",
        "applied": False,
        "edits": [_edit_view(edit) for edit in plan.edits],
        "repaired_gaps": [gap.required_gap for gap in plan.repaired],
        "report_only": [gap._asdict() for gap in plan.report_only],
        "actions": upgrade.actions(plan),
        "required_gaps": [],
        "next_action": upgrade.command if plan.edits else repair_next_action(plan),
        # ETHOS's own release age is shown; nothing holds a release by it yet.
        "ethos_release_age_seconds": report["ethos_release_age_seconds"],
    }
    effect = apply_carrier_edits(
        root=repo,
        edits=plan.edits,
        apply=apply,
        next_action=str(planned["next_action"]),
    )
    # The edit views are the preview; the native patch would repeat every removed value.
    result = {key: value for key, value in effect.items() if key != "patch"}
    result = {**planned, **result, "edits": planned["edits"]}
    if not effect["applied"]:
        if report_verdict(effect) == "pass":
            result["state"] = planned["state"]
            result["next_action"] = planned["next_action"]
        return result
    written = {edit.path for edit in plan.edits if edit.after is not None}
    removed = {edit.path for edit in plan.edits if edit.after is None}
    remaining_paths = tuple(sorted({*tracked, *written} - removed))
    remaining = repository_paradigm_report(
        repo,
        tracked_paths=remaining_paths,
        received_paths=received,
        line_endings=checkout_line_endings(repo, remaining_paths),
        retained_origins=origins,
    )
    return {
        **result,
        "state": "repaired",
        "applied": True,
        "remaining_gaps": remaining["required_gaps"],
        "next_action": repair_next_action(plan),
    }


class _Upgrade(NamedTuple):
    """What an upgrade adds: its refusal, or the plan's gap, handler, later steps and apply."""

    refusal: dict[str, object] | None = None
    gaps: tuple[ParadigmGap, ...] = ()
    handlers: tuple[tuple[str, Handler], ...] = ()
    later: tuple[str, ...] = ()
    command: str = _APPLY

    def actions(self, plan: RepairPlan) -> list[str]:
        """List the plan's follow-ups, then the steps that wait for the relock of a moved pin."""
        return [*plan.actions, *(self.later if set(self.gaps) & set(plan.repaired) else ())]


def _upgrade(
    repo: Path, tracked: tuple[str, ...], release: str | None, fill: tuple[str, ...]
) -> _Upgrade:
    """Refuse a move to an older release, or compose the pin move with the steps it leaves.

    Mise writes the lock, so the relock is the move's follow-up and names the repository.
    Generated files are admitted only as the patch that `ethos lane project` previews, so a
    repository that declares projections gets that step after the relock.
    """
    if release is None:
        return _Upgrade()
    # The plan edits the working file whether or not the index tracks it yet, so read that file
    # as the plan does. A file that cannot be read is no absent selection: its move stays reported.
    try:
        selection = without_mark(carrier_text(repo, MISE_CONFIG))
    except OSError, UnicodeError:
        return _Upgrade(gaps=(pin_unread(MISE_CONFIG),), command=_PIN_APPLY)
    if ahead := pin_ahead(selection, release):
        return _Upgrade(_refused(repo, ahead, fill))
    gap = pin_gap(MISE_CONFIG, selection, release)
    relock = shlex.join(("mise", "--cd", str(repo), "lock"))
    project = shlex.join(("ethos", "lane", "project", "--root", str(repo), "--json"))
    move = (PIN_OBLIGATION, lambda _paradigm, _gap, text: pin_move(text or "", release, relock))
    return _Upgrade(
        None,
        (gap,) if gap else (),
        # A build that is no release names no target, so nothing handles its gap.
        (move,) if release else (),
        (project,) if PROJECTION_DECLARATIONS.keys() & set(tracked) else (),
        _PIN_APPLY,
    )


def _asked(upgrade: _Upgrade, fill: tuple[str, ...], repo: Path) -> _Upgrade:
    """Add the repairs that the request names by `--fill`; an obligation offering none refuses.

    A reporting obligation's repair is planned only when the request names it. The request is
    repeated whole, so its apply and a rename before it carry the fills.
    """
    if unknown := sorted(set(fill) - ON_REQUEST.keys()):
        return upgrade._replace(refusal=_unknown_fill(unknown, upgrade.refusal or {}))
    named = dict.fromkeys(fill)
    flags = "".join(f" --fill {obligation}" for obligation in named)
    return upgrade._replace(
        handlers=(*upgrade.handlers, *((name, ON_REQUEST[name](repo)) for name in named)),
        command=upgrade.command.replace(" --apply", f"{flags} --apply"),
    )


def _unknown_fill(unknown: list[str], earlier: dict[str, object]) -> dict[str, object]:
    """Block a request that names an obligation offering no repair on request, and plan nothing.

    A refusal the request already met, such as a pin that selects a newer release, keeps its gaps
    first; the next action names the fill to correct, the request's own error.
    """
    offered = ", ".join(sorted(ON_REQUEST))
    named = [f"repair_fill_unknown:{name}" for name in unknown]
    return {
        "verdict": "block",
        "state": "blocked",
        "applied": False,
        "required_gaps": [*object_sequence(earlier.get("required_gaps")), *named],
        "next_action": f"name an obligation that offers a repair on request: {offered}",
    }


def _refused(repo: Path, ahead: str, fill: tuple[str, ...]) -> dict[str, object]:
    """Block a pin move asked of a tree that selects a newer release, and plan nothing.

    A pass that planned nothing would read as a done bump. The next action runs the same request,
    its fills included, with the release that the tree selects, as the repository's own jobs run
    ETHOS.
    """
    fills = (arg for name in dict.fromkeys(fill) for arg in ("--fill", name))
    request = ("ethos", "lane", "repair-paradigm", "--pin", *fills, "--root", str(repo), "--json")
    return {
        "verdict": "block",
        "state": "blocked",
        "applied": False,
        "required_gaps": [f"runtime_pin_ahead:{ahead}"],
        "next_action": shlex.join(("mise", "--cd", str(repo), "exec", "--locked", "--", *request)),
    }


def _before_plan(repo: Path, upgrade: _Upgrade, *, apply: bool) -> dict[str, object] | None:
    """Return the report that ends the command before a plan: a refused upgrade, else a rename.

    A rename plans nothing else, so an upgrade asked with it continues to the same request: its
    apply until the rename is done, and its preview after it. A rename that stopped part way
    keeps the request too: the same apply finishes an interrupted one. A recovery that is
    itself refused reports the same state, so it is named that apply again, as a refused
    rename is.
    """
    if upgrade.refusal:
        return upgrade.refusal
    renamed = rename_retained_topic(repo, apply=apply)
    if renamed is None or upgrade.command == _APPLY:
        return renamed
    done = renamed["verdict"] == "pass" and renamed["applied"] is True
    request = upgrade.command.replace(" --apply", "") if done else upgrade.command
    return {**renamed, "next_action": request}


def _edit_view(edit: CarrierEdit) -> dict[str, object]:
    """Show one carrier edit as a unified diff against its current text."""
    diff = difflib.unified_diff(
        (edit.before or "").splitlines(keepends=True),
        (edit.after or "").splitlines(keepends=True),
        fromfile=f"a/{edit.path}" if edit.before is not None else "/dev/null",
        tofile=f"b/{edit.path}" if edit.after is not None else "/dev/null",
    )
    return {
        "path": edit.path,
        "created": edit.before is None,
        "removed": edit.after is None,
        "diff": "".join(_WITHHELD.sub(r"\1 <withheld>", line) for line in diff),
    }
