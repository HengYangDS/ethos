"""Preview and apply paradigm repairs through the public lane command."""

import json
import subprocess
from pathlib import Path

import pytest

import ethos.adapters.mutation.carrier_edit as carrier_edit
import ethos.adapters.mutation.paradigm_repair as paradigm_repair
import ethos.application.lane.repair as lane_repair
from ethos.adapters.admission.current.authority import observe_current_authority
from ethos.adapters.repo.git import run_git
from ethos.adapters.toolchain.mise import MISE_CONFIG
from ethos.repository.paradigm.openspec import CONFIGURATION
from ethos.repository.release.identity import build_identity
from ethos.repository.release.pin import PIN_KEY
from ethos.repository.release.pin import bare_entry
from ethos.repository.release.pin import pin_line
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import write_tree
from tests.support.paradigm import CONFORMING

_WRAPPED = "<!--\n---\nsubject: sample:guide\n---\n-->\n\n# Guide\n"
_RELEASE = (
    '[[publication.peers]]\nid = "gitlab"\ngit_remote = "origin"\n\n'
    '[[publication.peers]]\nid = "github"\ngit_remote = "github"\n'
)
_OLD, _NEW, _AHEAD = "0.2.0-beta.10", "0.2.0-beta.11", "0.2.0-beta.12"
_PROJECTION = ".config/checks/architecture-projection/policy.toml"
_FILL_PREVIEW = "ethos lane repair-paradigm --fill release-age --json"
_MISE = CONFORMING[MISE_CONFIG]
# The table that a release published for adopters to paste, and the bare entry that replaces it.
_TABLE = (
    '[tools."http:ethos"]\nversion = "{}"\n\n[tools."http:ethos".platforms]\n'
    'linux-x64 = {{ url = "https://example.invalid/a", checksum = "sha256:aa" }}\n\n' + _MISE
)
_BARE = f'[tools]\n"{PIN_KEY}" = "{{}}"\n\n' + _MISE
_VERIFIED = "locked = true\nlocked_verify_provenance = true\n"
_MERGED = _MISE.replace("locked = true\n", _VERIFIED) + f"\n[tools]\n{pin_line(_NEW)}\n"
# The build that runs the command, the Mise configuration (None when the tree tracks none), its
# text after an apply (None when the apply leaves it), and the obligation that stays reported
# with words of its repair.
_PIN_TREES = {
    "older-form": (
        "release",
        _TABLE.format(_OLD),
        _MERGED,
        None,
    ),
    "older-bare-pin": (
        "release",
        _BARE.format(_OLD),
        _BARE.format(_NEW).replace("locked = true\n", _VERIFIED),
        None,
    ),
    "single-quoted-pin": (
        "release",
        _BARE.format(_OLD).replace('"', "'", 4),
        _BARE.format(_NEW).replace("locked = true\n", _VERIFIED),
        None,
    ),
    "no-pin": ("release", _MISE, _MERGED, None),
    "no-configuration": ("release", None, bare_entry(_NEW), None),
    "options-form": (
        "release",
        _BARE.format(_OLD).replace(f'"{_OLD}"', f"{{ version = '{_OLD}' }}"),
        None,
        ("runtime-pin", f"{_NEW}'s bare entry"),
    ),
    "two-forms": (
        "release",
        _TABLE.format(_OLD) + f"\n[tools]\n{pin_line(_OLD)}\n",
        None,
        ("runtime-pin", "one exact ETHOS pin"),
    ),
    "development-build": ("development", _BARE.format(_OLD), None, ("runtime-pin", "released")),
}


def _repository(tmp_path: Path, changes: dict[str, str | None]) -> Path:
    """Track the conforming tree with changes in a fresh Git index."""
    repo = tmp_path / "repo"
    files = {**CONFORMING, **{path: text for path, text in changes.items() if text is not None}}
    for path in (path for path, text in changes.items() if text is None):
        files.pop(path)
    write_tree(repo, files)
    subprocess.run(["git", "init", "-q", repo.as_posix()], check=True)
    subprocess.run(["git", "-C", repo.as_posix(), "add", "-A"], check=True)
    return repo


def _admission(verdict: str, calls: list[list[str]]) -> object:
    def guard(*, root: Path, paths: list[Path], **_options: object) -> dict[str, object]:
        calls.append(sorted(path.relative_to(root).as_posix() for path in paths))
        if verdict == "pass":
            branch = run_git(
                root, "symbolic-ref", "--short", "HEAD", observation=True
            ).stdout.strip()
            authority = observe_current_authority(
                root=root, branch=branch, actor="", required=False
            )
            return {
                "verdict": "pass",
                "required_gaps": [],
                "mutation_authority": authority.projection(),
            }
        return {
            "verdict": "block",
            "required_gaps": ["work_lane_required"],
            "next_action": "ethos lane start <name> --apply --json",
        }

    return guard


def test_preview_names_each_repair_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The preview shows each carrier's diff and the apply command, without admission."""
    repo = _repository(tmp_path, {".editorconfig": None, "docs/guide.md": _WRAPPED})
    calls: list[list[str]] = []
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", calls))
    data = run_ethos("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")["data"]
    assert data["state"] == "planned"
    assert data["applied"] is False
    assert {edit["path"]: edit["created"] for edit in data["edits"]} == {
        ".editorconfig": True,
        "docs/guide.md": False,
    }
    assert "+root = true" in data["edits"][0]["diff"]
    assert data["next_action"] == "ethos lane repair-paradigm --apply --json"
    assert calls == []
    assert not (repo / ".editorconfig").exists()
    assert (repo / "docs/guide.md").read_text(encoding="utf-8") == _WRAPPED


def test_a_plan_over_the_results_bound_still_states_its_size(tmp_path: Path) -> None:
    """The edits move to the detail file; the summary on the screen counts them."""
    page = "---\nsubject: sample:p\nrole: explanation\nstate: active\nrelations: {}\n---\n\n# P\n"
    pages = {
        f"docs/architecture/p{n}.md": page.replace("sample:p", f"sample:p{n}") for n in range(80)
    }
    repo = _repository(tmp_path, pages)
    argv = ("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")
    shown = json.loads(run_ethos_raw(*argv).stdout)
    assert "edits" in shown["bound"]["moved"]
    assert "edits" not in shown["data"]
    moved = json.loads(Path(shown["bound"]["detail"]["path"]).read_text(encoding="utf-8"))["data"]
    counts = {name: len(moved[name]) for name in ("edits", "repaired_gaps", "report_only")}
    assert counts.items() <= shown["summary"].items()
    assert counts["edits"] == len(pages)


def test_apply_writes_admitted_repairs_and_reports_what_remains(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Apply admits the exact carriers, writes them and names the follow-up rename."""
    repo = _repository(
        tmp_path,
        {
            ".editorconfig": None,
            "docs/guide.md": _WRAPPED,
            ".ethos/release.toml": _RELEASE,
            "VERSION": "1.0.0\n",
        },
    )
    calls: list[list[str]] = []
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", calls))
    data = run_ethos("lane", "repair-paradigm", "--apply", "--root", repo.as_posix(), "--json")[
        "data"
    ]
    assert calls == [[".editorconfig", ".ethos/release.toml", "docs/guide.md"]]
    assert data["state"] == "repaired"
    assert data["applied"] is True
    assert (repo / "docs/guide.md").read_text(encoding="utf-8").startswith("---\n")
    assert 'git_remote = "gitlab"' in (repo / ".ethos/release.toml").read_text(encoding="utf-8")
    assert not [
        gap
        for gap in data["remaining_gaps"]
        if gap.split(":")[0].endswith(("normalization", "front_matter", "peer_remote"))
    ]
    assert data["next_action"] == "git remote rename origin gitlab"


def test_refused_admission_writes_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Outside an admitting Work Lane, apply blocks with the admission gaps."""
    repo = _repository(tmp_path, {".gitattributes": None})
    calls: list[list[str]] = []
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("block", calls))
    result = run_ethos_blocked(
        "lane", "repair-paradigm", "--apply", "--root", repo.as_posix(), "--json"
    )
    assert result["verdict"] == "block"
    assert result["required_gaps"] == ["work_lane_required"]
    assert result["data"]["state"] == "blocked"
    assert calls == [[".gitattributes"]]
    assert not (repo / ".gitattributes").exists()


def test_a_conforming_repository_needs_no_repair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without gaps, apply does nothing and asks for no admission."""
    repo = _repository(tmp_path, {})
    calls: list[list[str]] = []
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", calls))
    data = run_ethos("lane", "repair-paradigm", "--apply", "--root", repo.as_posix(), "--json")[
        "data"
    ]
    assert data["state"] == "conforming"
    assert data["next_action"] == ""
    assert calls == []


def test_a_gap_that_needs_judgment_leads_the_next_action(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A report-only gap plans no edit and its canonical repair becomes the next action."""
    repo = _repository(tmp_path, {"src/sample/module.py": "value = 1\n" * 600})
    calls: list[list[str]] = []
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", calls))
    data = run_ethos("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")["data"]
    assert data["state"] == "report_only"
    assert data["edits"] == []
    assert [gap["obligation"] for gap in data["report_only"]] == ["code-size"]
    assert data["next_action"] == data["report_only"][0]["repair"]


def test_apply_removes_a_binding_left_with_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A workspace binding that held only a default mirror is previewed and applied as removed."""
    workspace = '[branch_roles]\nrelease_mirror = "independent"\n'
    repo = _repository(tmp_path, {".ethos/workspace.toml": workspace})
    calls: list[list[str]] = []
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", calls))
    preview = run_ethos("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")["data"]
    assert [(edit["path"], edit["created"], edit["removed"]) for edit in preview["edits"]] == [
        (".ethos/workspace.toml", False, True)
    ]
    assert "+++ /dev/null" in preview["edits"][0]["diff"]
    data = run_ethos("lane", "repair-paradigm", "--apply", "--root", repo.as_posix(), "--json")[
        "data"
    ]
    assert calls == [[".ethos/workspace.toml"]]
    assert data["state"] == "repaired"
    assert not (repo / ".ethos/workspace.toml").exists()
    assert data["remaining_gaps"] == []


def test_apply_preserves_a_preimage_changed_during_admission(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A passing admission cannot authorize overwriting intervening authoring bytes."""
    repo = _repository(tmp_path, {"docs/guide.md": _WRAPPED})
    guide = repo / "docs/guide.md"
    intervening = b"# Intervening author\n"

    def guard(**_options: object) -> dict[str, object]:
        guide.write_bytes(intervening)
        return _admission("pass", [])(**_options)

    monkeypatch.setattr(carrier_edit, "prewrite_guard", guard)
    result = paradigm_repair.repair_paradigm(root=repo, apply=True)

    assert result["verdict"] == "block", result
    assert guide.read_bytes() == intervening


def test_a_byte_order_mark_on_a_page_keeps_the_repair_and_the_mark(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A marked page passes the edit's byte preimage check and is written back with its mark."""
    repo = _repository(tmp_path, {"docs/guide.md": "\ufeff" + _WRAPPED})
    calls: list[list[str]] = []
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", calls))
    preview = run_ethos("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")["data"]
    assert preview["verdict"] == "pass", preview
    assert preview["state"] == "planned"
    assert [edit["path"] for edit in preview["edits"]] == ["docs/guide.md"]
    data = run_ethos("lane", "repair-paradigm", "--apply", "--root", repo.as_posix(), "--json")[
        "data"
    ]
    assert calls == [["docs/guide.md"]]
    assert data["state"] == "repaired"
    expected = b"\xef\xbb\xbf" + b"---\nsubject: sample:guide\n---\n\n# Guide\n"
    assert (repo / "docs/guide.md").read_bytes() == expected


def test_a_retired_forge_repository_goes_without_echoing_its_value(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Neither the preview nor the applied result repeats the removed web address."""
    web = "https://forge.test:8443/team/repo"
    release = (
        f'[[publication.peers]]\nid = "gitlab"\ngit_remote = "gitlab"\nforge_repository = "{web}"\n'
    )
    repo = _repository(tmp_path, {".ethos/release.toml": release})
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", []))
    preview = run_ethos("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")
    applied = run_ethos("lane", "repair-paradigm", "--apply", "--root", repo.as_posix(), "--json")
    for result in (preview, applied):
        assert web not in json.dumps(result)
        assert "patch" not in result["data"]
    assert "-forge_repository = <withheld>" in preview["data"]["edits"][0]["diff"]
    carrier = ".ethos/release.toml:publication.peers.gitlab.forge_repository"
    assert applied["data"]["repaired_gaps"] == [
        f"repository_paradigm_publication_declaration:{carrier}"
    ]
    assert "forge_repository" not in (repo / ".ethos/release.toml").read_text(encoding="utf-8")
    again = run_ethos("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")["data"]
    assert (again["state"], again["edits"]) == ("conforming", [])


def _upgrade(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    changes: dict[str, str | None],
    *,
    release: bool,
) -> tuple[Path, list[list[str]], tuple[str, ...]]:
    """Track a tree, run the command as one build of the new version and admit every path."""
    repo = _repository(tmp_path, changes)
    build = build_identity(
        product=_NEW, source_commit="a" * 40, source_tree="b" * 40, release=release
    )
    calls: list[list[str]] = []
    monkeypatch.setattr(lane_repair, "invoking_build_identity", lambda: build)
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", calls))
    return repo, calls, ("lane", "repair-paradigm", "--pin", "--root", repo.as_posix(), "--json")


@pytest.mark.parametrize(
    ("build", "before", "after", "reported"), _PIN_TREES.values(), ids=_PIN_TREES
)
def test_an_upgrade_declares_the_bare_entry_or_reports_the_selection(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    build: str,
    before: str | None,
    after: str | None,
    reported: tuple[str, str] | None,
) -> None:
    """An older selection or none becomes the release's bare entry; any other stays as it is."""
    repo, _calls, arguments = _upgrade(
        tmp_path, monkeypatch, {MISE_CONFIG: before}, release=build == "release"
    )
    data = run_ethos(*arguments, "--apply")["data"]
    assert (repo / MISE_CONFIG).read_text(encoding="utf-8") == (after or before)
    obligation, repair = reported or ("", f"mise --cd {repo} lock")
    gaps = [gap["obligation"] for gap in data["report_only"] if gap["carrier"] == MISE_CONFIG]
    assert gaps == ([obligation] if reported else [])
    assert repair in data["next_action"]
    again = run_ethos(*arguments)["data"]
    assert (again["edits"], again["actions"]) == ([], [])


def test_an_upgrade_is_one_admitted_patch_and_names_the_steps_it_leaves(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The pin moves beside a common-rule repair; the relock and the projection stay named."""
    changes = {MISE_CONFIG: _TABLE.format(_OLD), CONFIGURATION: "schema: spec-driven\nrules:\n"}
    repo, calls, arguments = _upgrade(tmp_path, monkeypatch, changes, release=True)
    steps = [f"mise --cd {repo} lock", f"ethos lane project --root {repo} --json"]
    preview = run_ethos(*arguments)["data"]
    assert [edit["path"] for edit in preview["edits"]] == [MISE_CONFIG, CONFIGURATION]
    assert f"+{pin_line(_NEW)}" in preview["edits"][0]["diff"]
    assert (preview["next_action"], preview["actions"]) == (
        "ethos lane repair-paradigm --pin --apply --json",
        steps,
    )
    assert (calls, (repo / MISE_CONFIG).read_text(encoding="utf-8")) == ([], changes[MISE_CONFIG])
    applied = run_ethos(*arguments, "--apply")["data"]
    assert calls == [[MISE_CONFIG, CONFIGURATION]]
    assert applied["repaired_gaps"][0] == f"repository_paradigm_runtime_pin:{MISE_CONFIG}"
    assert (applied["state"], applied["next_action"], applied["actions"]) == (
        "repaired",
        steps[0],
        steps,
    )
    again = run_ethos(*arguments)["data"]
    assert (again["state"], again["edits"], again["actions"]) == ("conforming", [], [])
    undeclared = {MISE_CONFIG: _BARE.format(_OLD), _PROJECTION: None}
    plain, _calls, arguments = _upgrade(tmp_path / "plain", monkeypatch, undeclared, release=True)
    assert run_ethos(*arguments)["data"]["actions"] == [f"mise --cd {plain} lock"]


@pytest.mark.parametrize(
    "before", [_BARE.format(_AHEAD), _TABLE.format(_AHEAD)], ids=["bare-pin", "older-form"]
)
def test_an_upgrade_blocks_on_a_selection_of_a_newer_release(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, before: str
) -> None:
    """A pin moves up only: the request blocks by name, plans nothing and names its rerun."""
    changes = {MISE_CONFIG: before, ".editorconfig": None}
    repo, calls, arguments = _upgrade(tmp_path, monkeypatch, changes, release=True)
    rerun = f"mise --cd {repo} exec --locked -- {' '.join(('ethos', *arguments))}"
    for result in (run_ethos(*arguments), run_ethos_blocked(*arguments, "--apply")):
        assert (result["verdict"], result["required_gaps"], result["next_action"]) == (
            "block",
            [f"runtime_pin_ahead:{_AHEAD}"],
            rerun,
        )
    # An unknown fill asked with it keeps the pin's refusal before its own.
    both = run_ethos(*arguments, "--fill", "code-size")["required_gaps"]
    assert both == [f"runtime_pin_ahead:{_AHEAD}", "repair_fill_unknown:code-size"]
    # A known fill asked with it is part of the request that its rerun repeats.
    filled = run_ethos(*arguments, "--fill", "release-age")["next_action"]
    assert filled == rerun.replace(" --pin ", " --pin --fill release-age ")
    assert (calls, (repo / MISE_CONFIG).read_text(encoding="utf-8")) == ([], before)
    plain = run_ethos("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")["data"]
    assert (plain["state"], [edit["path"] for edit in plain["edits"]]) == (
        "planned",
        [".editorconfig"],
    )


def test_a_pin_and_a_fill_are_one_edit_and_relock_in_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The Mise file takes the pin and npm's age in one edit; Mise relocks before uv."""
    mise = _BARE.format(_OLD).replace('npm_config_min_release_age = "1"\n', "")
    manifest = CONFORMING["pyproject.toml"].replace('exclude-newer = "24 hours"\n', "")
    changes = {MISE_CONFIG: mise, "pyproject.toml": manifest, "package-lock.json": "{}\n"}
    repo, _calls, arguments = _upgrade(tmp_path, monkeypatch, changes, release=True)
    data = run_ethos(*arguments, "--fill", "release-age")["data"]
    diffs = {edit["path"]: edit["diff"] for edit in data["edits"]}
    assert sorted(diffs) == sorted([MISE_CONFIG, "pyproject.toml"])
    assert f"+{pin_line(_NEW)}" in diffs[MISE_CONFIG]
    assert '+npm_config_min_release_age = "1"' in diffs[MISE_CONFIG]
    relocks = [f"mise --cd {repo} lock", f"mise --cd {repo} exec -- uv lock"]
    assert data["actions"][:2] == relocks
    assert (
        data["next_action"] == "ethos lane repair-paradigm --pin --fill release-age --apply --json"
    )


def test_an_upgrade_reports_a_configuration_it_cannot_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A file that cannot be read is no absent selection: the move stays reported and says why."""
    repo, calls, arguments = _upgrade(
        tmp_path, monkeypatch, {MISE_CONFIG: _BARE.format(_OLD)}, release=True
    )
    unreadable = b"\xff\xfe no text\n"
    (repo / MISE_CONFIG).write_bytes(unreadable)
    for data in (run_ethos(*arguments)["data"], run_ethos(*arguments, "--apply")["data"]):
        pin = [gap["repair"] for gap in data["report_only"] if gap["obligation"] == "runtime-pin"]
        why = f"make {MISE_CONFIG} a readable UTF-8 file that no link leads to"
        assert pin == [f"{why}, then repeat the request"]
        assert data["actions"] == []
    assert (calls, (repo / MISE_CONFIG).read_bytes()) == ([], unreadable)


def test_a_fill_is_planned_only_when_the_request_names_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A reporting obligation's repair joins the plan by `--fill`, and the apply repeats it."""
    manifest = CONFORMING["pyproject.toml"].replace('exclude-newer = "24 hours"\n', "")
    wait = "[paradigm.supply]\nethos_release_age_seconds = 3600\n"
    repo = _repository(tmp_path, {"pyproject.toml": manifest, ".ethos/rules.toml": wait})
    monkeypatch.setattr(carrier_edit, "prewrite_guard", _admission("pass", []))
    plain = run_ethos("lane", "repair-paradigm", "--root", repo.as_posix(), "--json")["data"]
    asked = run_ethos(
        "lane", "repair-paradigm", "--fill", "release-age", "--root", repo.as_posix(), "--json"
    )["data"]
    # Unasked, the gap stays reported and names its fill; the declared wait is shown beside it.
    assert (plain["edits"], plain["ethos_release_age_seconds"]) == ([], 3600)
    reported = [gap["repair"].split(":")[0] for gap in plain["report_only"]]
    assert reported == [_FILL_PREVIEW, "keep or remove ethos_release_age_seconds"]
    assert plain["next_action"] == _FILL_PREVIEW
    assert [edit["path"] for edit in asked["edits"]] == ["pyproject.toml"]
    assert asked["actions"] == [f"mise --cd {repo} exec -- uv lock"]
    assert asked["next_action"] == "ethos lane repair-paradigm --fill release-age --apply --json"


def test_a_fill_that_no_obligation_offers_is_refused(tmp_path: Path) -> None:
    """An obligation without a repair on request blocks the request before any plan."""
    repo = _repository(tmp_path, {})
    arguments = ("lane", "repair-paradigm", "--fill", "code-size", "--root", str(repo), "--json")
    # The preview reports the block; the apply also exits non-zero, as every refused apply does.
    for result in (run_ethos(*arguments), run_ethos_blocked(*arguments, "--apply")):
        assert (result["verdict"], result["required_gaps"]) == (
            "block",
            ["repair_fill_unknown:code-size"],
        )
