"""The release age of supply updates: one value a repository, held by each resolver in use."""

import json
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.release_age import release_age_exemptions
from ethos.repository.paradigm.release_age import release_age_gaps
from ethos.repository.paradigm.repair import ON_REQUEST
from ethos.repository.paradigm.repair import carrier_text
from ethos.repository.paradigm.repair import paradigm_repair_plan
from tests.support.governed_repository import write_tree
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from ethos.repository.paradigm.gap import ParadigmGap

_MISE = ".config/mise/config.toml"
_NPM = ".config/mise/config.toml:env.npm_config_min_release_age"
_UV = ".config/mise/uv.toml"
_RENOVATE = ".config/checks/renovate/renovate.json5"
_FILL = ("release-age", ON_REQUEST["release-age"](Path("repo")))
_AGED = '[settings]\nminimum_release_age = "24h"\n\n'
_BOUND = '[env]\nnpm_config_min_release_age = "1"\n'
_CONFORMING = {
    _MISE: f'[settings]\nminimum_release_age = "24h"\n\n{_BOUND}',
    "pyproject.toml": '[tool.uv]\nexclude-newer = "24 hours"\n',
    "uv.lock": "",
    "package-lock.json": "{}\n",
    _RENOVATE: '{"minimumReleaseAge": "24 hours"}\n',
}

# Each carrier's text with an exemption its reader shows.
_EXEMPT = {
    _MISE: _CONFORMING[_MISE].replace("\n\n", '\nminimum_release_age_excludes = ["npm:x"]\n\n'),
    _RENOVATE: '{"minimumReleaseAge": "24 hours", "packageRules": [{"minimumReleaseAge": "0"}]}\n',
}


def _read(root: Path, files: dict[str, str]) -> list[ParadigmGap]:
    write_tree(root, files)
    return list(release_age_gaps(load_repository_paradigm(), root, frozenset(files)))


def _gaps(root: Path, files: dict[str, str]) -> list[str]:
    return [gap.carrier for gap in _read(root, files)]


def test_the_obligation_reports_and_refuses_nothing() -> None:
    """A release that first ships the obligation names its gaps and blocks no verdict."""
    assert not load_repository_paradigm().armed("release-age")


def test_a_repository_whose_resolvers_hold_its_age_conforms(tmp_path: Path) -> None:
    """Every resolver in use holds the declared age where that resolver reads its settings."""
    assert _gaps(tmp_path, _CONFORMING) == []


def test_a_repository_that_uses_no_resolver_owes_nothing(tmp_path: Path) -> None:
    """A setting is owed only by a resolver whose lock or policy the repository tracks."""
    assert _gaps(tmp_path, {"README.md": "# A repository\n"}) == []


@pytest.mark.parametrize(
    ("changed", "expected"),
    [
        pytest.param(
            {_MISE: "[env]\n", "pyproject.toml": "", _RENOVATE: "{}\n"},
            [
                "pyproject.toml:tool.uv.exclude-newer=24 hours",
                f"{_NPM}=1",
                f"{_RENOVATE}:minimumReleaseAge",
            ],
            id="no-declaration-has-the-default",
        ),
        pytest.param(
            {_MISE: f'[settings]\nminimum_release_age = "36h"\n\n{_BOUND}'},
            [
                "pyproject.toml:tool.uv.exclude-newer=36 hours",
                f"{_NPM}=2",
                f"{_RENOVATE}:minimumReleaseAge",
            ],
            id="its-own-value-decides",
        ),
        pytest.param(
            {_MISE: '[settings]\nminimum_release_age = "24h"\n'},
            [f"{_NPM}=1"],
            id="npm-has-no-age-in-the-environment",
        ),
        pytest.param(
            {"package-lock.json": None},
            [],
            id="npm-owes-nothing-without-its-lock",
        ),
        pytest.param(
            {_MISE: _AGED + '[env]\nNPM_CONFIG_USERCONFIG = "/etc/npmrc"\n'},
            [f"{_NPM}=1"],
            id="a-bound-npm-file-is-not-read-for-the-age",
        ),
        pytest.param(
            {_RENOVATE: '{\n  // weekly\n  "minimumReleaseAge": "24 hours"\n}\n'},
            [_RENOVATE],
            id="a-policy-that-is-not-strict-json-is-unread",
        ),
        pytest.param(
            {_MISE: f'[settings]\nminimum_release_age = "3d"\n\n{_BOUND}'},
            [f"{_MISE}:settings.minimum_release_age"],
            id="an-age-not-in-whole-hours-is-the-only-gap",
        ),
    ],
)
def test_each_resolver_is_held_to_the_repository_age(
    tmp_path: Path, changed: dict[str, str], expected: list[str]
) -> None:
    """A gap names the carrier and key, and the value where the repair can fill it."""
    files = {path: text for path, text in {**_CONFORMING, **changed}.items() if text is not None}
    assert _gaps(tmp_path, files) == expected


@pytest.mark.parametrize(
    ("carrier", "text"),
    [
        (_MISE, "[settings\n"),
        ("pyproject.toml", "[tool.uv\n"),
        ("pyproject.toml", None),
    ],
    ids=["mise-not-toml", "manifest-not-toml", "manifest-gone"],
)
def test_a_carrier_that_cannot_be_read_is_named_unread_and_is_never_filled(
    tmp_path: Path, carrier: str, text: str | None
) -> None:
    """A tracked carrier that cannot be read does not say that it holds no age."""
    rule = '{"minimumReleaseAge": "24 hours", "packageRules": [{"minimumReleaseAge": "0 hours"}]}'
    files = {**_CONFORMING, _RENOVATE: rule} if text is None else {**_CONFORMING, carrier: text}
    write_tree(tmp_path, {**files, _RENOVATE: rule})
    if text is None:
        (tmp_path / carrier).unlink()
    paradigm = load_repository_paradigm()

    gaps = list(release_age_gaps(paradigm, tmp_path, frozenset(files)))

    assert [(gap.carrier, gap.repair) for gap in gaps] == [
        (carrier, f"restore a readable {carrier}, so its release age is read")
    ]
    plan = paradigm_repair_plan(tmp_path, gaps, [_FILL])
    assert (plan.edits, plan.report_only) == ((), tuple(gaps))
    shown = release_age_exemptions(paradigm, tmp_path, frozenset(files))
    assert shown == ({} if carrier == _MISE else {"renovate": ["packageRules[0]=0 hours"]})


def test_uv_is_read_from_the_settings_file_that_the_environment_binds(tmp_path: Path) -> None:
    """With `UV_CONFIG_FILE` bound, the manifest's table is not where uv reads its age."""
    bound = f'{_CONFORMING[_MISE]}UV_CONFIG_FILE = "{{{{config_root}}}}/{_UV}"\n'
    files = {**_CONFORMING, _MISE: bound, _UV: 'exclude-newer = "72 hours"\n'}
    assert _gaps(tmp_path, files) == [f"{_UV}:exclude-newer=24 hours"]
    # The manifest is passed over, and a binding spelled with `./` names the same tracked file.
    held = {
        **files,
        _MISE: bound.replace("}}/", "}}/./"),
        _UV: 'exclude-newer = "24 hours"\n',
        "pyproject.toml": '[tool.uv]\nexclude-newer = "72 hours"\n',
    }
    assert _gaps(tmp_path / "held", held) == []


def test_the_repair_fills_what_it_can_and_leaves_the_policy_to_its_author(tmp_path: Path) -> None:
    """The fill of uv names the relock; npm gains its age in the environment; Renovate stays."""
    files = {
        **_CONFORMING,
        _MISE: _AGED + '[env]\nnpm_config_min_release_age = "3"\n',
        "pyproject.toml": '[project]\nname = "sample"\n',
        _RENOVATE: "{}\n",
    }
    write_tree(tmp_path, files)
    paradigm = load_repository_paradigm()
    gaps = list(release_age_gaps(paradigm, tmp_path, frozenset(files)))
    # Without the request every invocation of today plans what it planned: the gaps are named,
    # and a gap the fill writes names the request.
    unasked = paradigm_repair_plan(tmp_path, gaps)
    assert (unasked.edits, unasked.actions, unasked.report_only) == ((), (), tuple(gaps))
    assert gaps[0].repair == "ethos lane repair-paradigm --fill release-age --json"
    plan = paradigm_repair_plan(tmp_path, gaps, [_FILL])
    repaired = {edit.path: edit.after or "" for edit in plan.edits}
    assert repaired == {
        "pyproject.toml": '[project]\nname = "sample"\n\n[tool.uv]\nexclude-newer = "24 hours"\n',
        _MISE: files[_MISE].replace('"3"', '"1"'),
    }
    assert plan.actions == ("mise --cd repo exec -- uv lock",)
    assert [gap.carrier for gap in plan.report_only] == [f"{_RENOVATE}:minimumReleaseAge"]
    write_tree(tmp_path, repaired)
    assert [gap.carrier for gap in release_age_gaps(paradigm, tmp_path, frozenset(files))] == [
        f"{_RENOVATE}:minimumReleaseAge"
    ]


def test_a_repository_without_an_exemption_shows_none(tmp_path: Path) -> None:
    """The base holds no entry of its own: a repository that writes none has none."""
    write_tree(tmp_path, _CONFORMING)
    paradigm = load_repository_paradigm()
    assert release_age_exemptions(paradigm, tmp_path, frozenset(_CONFORMING)) == {}


def test_each_resolver_native_exemption_list_is_read_where_it_is_written(tmp_path: Path) -> None:
    """An exemption is the resolver's own list in the repository; it is shown and is no gap."""
    excluded = 'minimum_release_age_excludes = ["npm:*", "aqua:example/tool"]\n'
    npm = 'npm_config_min_release_age_exclude = "@ours/*\\n\\none"\n'
    files = {
        **_CONFORMING,
        _MISE: f'[settings]\nminimum_release_age = "24h"\n{excluded}\n{_BOUND}{npm}',
        "pyproject.toml": (
            '[tool.uv]\nexclude-newer = "24 hours"\n\n'
            '[tool.uv.exclude-newer-package]\nours = false\nheld = "2026-11-01T00:00:00Z"\n'
        ),
        _RENOVATE: json.dumps(
            {
                "minimumReleaseAge": "24 hours",
                "vulnerabilityAlerts": {"minimumReleaseAge": "0 hours"},
                "packageRules": [
                    {"matchPackageNames": ["ours"], "minimumReleaseAge": "0 hours"},
                    {"matchPackageNames": ["other"], "automerge": False},
                ],
            }
        ),
    }
    write_tree(tmp_path, files)
    paradigm = load_repository_paradigm()

    assert release_age_exemptions(paradigm, tmp_path, frozenset(files)) == {
        "mise": ["npm:*", "aqua:example/tool"],
        "uv": ["held=2026-11-01T00:00:00Z", "ours=false"],
        "npm": ["@ours/*", "one"],
        "renovate": ["vulnerabilityAlerts=0 hours", "packageRules[0]=0 hours"],
    }
    assert list(release_age_gaps(paradigm, tmp_path, frozenset(files))) == []


def test_uv_exemptions_are_read_from_the_settings_file_that_the_environment_binds(
    tmp_path: Path,
) -> None:
    """With `UV_CONFIG_FILE` bound, the list is the bound file's, as the age is."""
    bound = f'{_CONFORMING[_MISE]}UV_CONFIG_FILE = "{{{{config_root}}}}/{_UV}"\n'
    settings = 'exclude-newer = "24 hours"\n\n[exclude-newer-package]\nours = false\n'
    manifest = "[tool.uv.exclude-newer-package]\nunread = false\n"
    files = {**_CONFORMING, _MISE: bound, _UV: settings, "pyproject.toml": manifest}
    write_tree(tmp_path, files)

    read = release_age_exemptions(load_repository_paradigm(), tmp_path, frozenset(files))

    assert read == {"uv": ["ours=false"]}


def test_the_report_names_the_gap_shows_the_exemptions_and_keeps_its_verdict(
    tmp_path: Path,
) -> None:
    """A release that first ships the obligation changes no verdict of a tree that passed."""
    manifest = CONFORMING["pyproject.toml"].replace("24 hours", "72 hours")
    excluded = "\n[tool.uv.exclude-newer-package]\nours = false\n"
    passing = paradigm_report(tmp_path / "passing", CONFORMING)
    report = paradigm_report(
        tmp_path / "held", {**CONFORMING, "pyproject.toml": excluded + manifest}
    )

    assert (passing["reported_gaps"], passing["release_age_exemptions"]) == ([], {})
    gap = "repository_paradigm_release_age:pyproject.toml:tool.uv.exclude-newer=24 hours"
    assert (report["verdict"], report["required_gaps"]) == ("pass", [])
    assert report["reported_gaps"] == [gap]
    assert report["release_age_exemptions"] == {"uv": ["ours=false"]}
    assert report["next_action"] == passing["next_action"] == ""


def test_a_declared_wait_for_ethos_is_shown_and_holds_nothing(tmp_path: Path) -> None:
    """ETHOS's own release waits 0 seconds unless declared; a declared wait is named, not held."""
    rules = {".ethos/rules.toml": "[paradigm.supply]\nethos_release_age_seconds = 3600\n"}
    passing = paradigm_report(tmp_path / "passing", CONFORMING)
    report = paradigm_report(tmp_path / "waits", {**CONFORMING, **rules})

    carrier = ".ethos/rules.toml:paradigm.supply.ethos_release_age_seconds"
    assert (passing["ethos_release_age_seconds"], report["ethos_release_age_seconds"]) == (0, 3600)
    assert (report["verdict"], report["required_gaps"], report["next_action"]) == ("pass", [], "")
    assert report["reported_gaps"] == [f"repository_paradigm_release_age:{carrier}"]


def test_a_value_in_another_form_is_named_and_is_never_overwritten(tmp_path: Path) -> None:
    """The fill writes an absent line or one in its own form; any other value is its author's."""
    files = {
        **_CONFORMING,
        _MISE: _AGED + '[env]\nnpm_config_min_release_age = "soon"\n',
        "pyproject.toml": '[tool.uv]\nexclude-newer = "2026-11-01T00:00:00Z"\n',
    }
    write_tree(tmp_path, files)
    paradigm = load_repository_paradigm()
    gaps = list(release_age_gaps(paradigm, tmp_path, frozenset(files)))
    assert [gap.carrier for gap in gaps] == ["pyproject.toml:tool.uv.exclude-newer", _NPM]
    plan = paradigm_repair_plan(tmp_path, gaps, [_FILL])
    assert (plan.edits, plan.actions, plan.report_only) == ((), (), tuple(gaps))


@pytest.mark.parametrize(
    "bound",
    [
        *(
            "/etc/uv.toml",
            "{{config_root}}/../uv.toml",
            "{{config_root}}/a/../uv.toml",
            "~/uv.toml",
        ),
        *("{{config_root}}/{{env.HOME}}/uv.toml", "{{config_root}}/uv:toml"),
        *("{{config_root}}/.git/uv.toml", "{{config_root}}/sub/.GIT/uv.toml"),
        *("{{config_root}}/.", "{{config_root}}/settings/", "{{config_root}}/.git./uv.toml"),
        *("{{config_root}}/git~1/uv.toml", "{{config_root}}/$UV_DIR/uv.toml"),
    ],
)
def test_a_binding_that_names_no_repository_file_is_named_and_is_never_overwritten(
    tmp_path: Path, bound: str
) -> None:
    """A binding in another form is one gap: the file it names is not read and not replaced."""
    mise = f'{_CONFORMING[_MISE]}UV_CONFIG_FILE = "{bound}"\n'
    files = {**_CONFORMING, _MISE: mise}
    write_tree(tmp_path, files)
    paradigm = load_repository_paradigm()
    gaps = list(release_age_gaps(paradigm, tmp_path, frozenset(files)))
    assert [gap.carrier for gap in gaps] == [f"{_MISE}:env.UV_CONFIG_FILE"]
    assert paradigm_repair_plan(tmp_path, gaps, [_FILL]).edits == ()


def test_a_root_uv_settings_file_is_not_read(tmp_path: Path) -> None:
    """The paradigm admits no root `uv.toml`, so uv's place stays the manifest, tracked or not."""
    files = {**_CONFORMING, "uv.toml": 'exclude-newer = "72 hours"\n'}
    assert _gaps(tmp_path, files) == []
    tracked = frozenset(path for path in files if path != "uv.toml")
    assert list(release_age_gaps(load_repository_paradigm(), tmp_path, tracked)) == []


def test_npm_outside_mise_is_named_and_no_mise_file_is_created(tmp_path: Path) -> None:
    """Without the Mise file npm runs outside Mise; creating one would hand Mise the toolchain."""
    files = {**_CONFORMING}
    files.pop(_MISE)
    gaps = _read(tmp_path, files)
    assert [(gap.carrier, gap.repair.split(";")[0]) for gap in gaps] == [
        (_NPM, "npm runs outside Mise here")
    ]
    assert paradigm_repair_plan(tmp_path, gaps, [_FILL]).edits == ()


@pytest.mark.parametrize(
    ("carrier", "text"),
    [
        (_MISE, 'env = { FOO = "x" }\n' + _AGED),
        ("pyproject.toml", '[tool]\nuv = { exclude-newer = "36 hours" }\n'),
        ("pyproject.toml", '[tool]\nuv.exclude-newer = "36 hours"\n'),
        (_MISE, "\ufeff" + _AGED + "[env]\n"),
        ("pyproject.toml", '[tool.uv]\nnote = """\nexclude-newer = "1 hours"\n"""\n'),
        ("pyproject.toml", None),
        ("pyproject.toml", '[tool.uv]\r\nexclude-newer = "72 hours"\r\n'),
        (_MISE, f'{_CONFORMING[_MISE]}UV_CONFIG_FILE = "{{{{config_root}}}}/{_UV}"\n'),
        ("pyproject.toml", '[project]\nname = "x"  '),
    ],
    ids=["env", "inline", "dotted", "bom", "string", "no-manifest", "crlf", "absent", "unended"],
)
def test_unwritable_text_is_left_to_a_hand_edit(
    tmp_path: Path, carrier: str, text: str | None
) -> None:
    """A table in another form, a byte-order mark, CRLF, no final newline, or no file."""
    files = {k: v for k, v in {**_CONFORMING, carrier: text}.items() if v is not None}
    gaps = _read(tmp_path, files)
    assert [gap.repair.startswith("set ") for gap in gaps] == [True]
    assert paradigm_repair_plan(tmp_path, gaps, [_FILL]).edits == ()


def test_a_tracked_policy_gone_from_the_tree_is_named_unread(tmp_path: Path) -> None:
    """A tracked Renovate policy the working tree lacks is unread, not absent."""
    write_tree(tmp_path, {path: text for path, text in _CONFORMING.items() if path != _RENOVATE})
    gaps = release_age_gaps(load_repository_paradigm(), tmp_path, frozenset(_CONFORMING))
    assert [(gap.carrier, gap.repair) for gap in gaps] == [
        (_RENOVATE, f"restore a readable {_RENOVATE}, so its release age is read")
    ]


def test_a_repository_that_declares_zero_hours_owes_no_line(tmp_path: Path) -> None:
    """A repository that chose no age is not asked for lines that say so."""
    files = {
        _MISE: '[settings]\nminimum_release_age = "0h"\n',
        "pyproject.toml": '[project]\nname = "sample"\n',
        "uv.lock": "",
        "package-lock.json": "{}\n",
        _RENOVATE: "{}\n",
    }
    assert _gaps(tmp_path, files) == []


def test_a_carrier_present_but_untracked_is_named_and_never_read(tmp_path: Path) -> None:
    """A file the tree holds and the index does not is not absent: nothing reads its text."""
    for carrier in (_MISE, _UV):
        files = {
            **_CONFORMING,
            _MISE: f'{_CONFORMING[_MISE]}UV_CONFIG_FILE = "{{{{config_root}}}}/{_UV}"\n',
            _UV: 'exclude-newer = "24 hours"\n',
        }
        tracked = [path for path in files if path != carrier]
        write_tree(tmp_path / carrier.replace("/", "_"), files)
        root = tmp_path / carrier.replace("/", "_")
        paradigm = load_repository_paradigm()
        gaps = list(release_age_gaps(paradigm, root, frozenset(tracked)))
        assert [(gap.carrier, gap.repair) for gap in gaps] == [
            (carrier, f"track {carrier}, so its release age is read")
        ]
        assert paradigm_repair_plan(root, gaps, [_FILL]).edits == ()
    # A directory where the settings file is bound is no file to track.
    write_tree(tmp_path, {path: text for path, text in files.items() if path != _UV})
    (tmp_path / _UV).mkdir()
    gaps = list(release_age_gaps(load_repository_paradigm(), tmp_path, frozenset(files) - {_UV}))
    assert [gap.repair for gap in gaps] == [f"restore a readable {_UV}, so its release age is read"]


@pytest.mark.parametrize(
    ("held", "fillable"),
    [("1.5", False), ("1", True), ("7", True)],
    ids=["not-whole-days", "already-right", "a-longer-age"],
)
def test_npm_age_is_text_of_whole_days_in_the_environment(
    tmp_path: Path, held: str, *, fillable: bool
) -> None:
    """Only `"<days>"` conforms; whole days are filled, any other text is its author's."""
    mise = f'{_AGED}[env]\nnpm_config_min_release_age = "{held}"\n'
    files = {**_CONFORMING, _MISE: mise}
    gaps = _read(tmp_path, files)
    if held == "1":
        assert gaps == []
        return
    assert [gap.carrier for gap in gaps] == [f"{_NPM}=1" if fillable else _NPM]


def test_a_binding_in_another_form_leaves_its_resolvers_list_unread(tmp_path: Path) -> None:
    """The list is read where the age is compared; a foreign binding is no place to read it."""
    mise = f'{_CONFORMING[_MISE]}UV_CONFIG_FILE = "/etc/uv.toml"\n'
    files = {
        **_CONFORMING,
        _MISE: mise,
        "pyproject.toml": (
            '[tool.uv]\nexclude-newer = "24 hours"\n\n'
            "[tool.uv.exclude-newer-package]\nleft-pad = false\n"
        ),
    }
    write_tree(tmp_path, files)
    paradigm = load_repository_paradigm()
    assert release_age_exemptions(paradigm, tmp_path, frozenset(files)) == {}


def test_an_env_written_in_another_form_is_one_gap(tmp_path: Path) -> None:
    """`env` as an array of tables is a form the product does not read, and it compares nothing."""
    mise = '[settings]\nminimum_release_age = "24h"\n\n[[env]]\nnpm_config_min_release_age = "1"\n'
    files = {**_CONFORMING, _MISE: mise}
    write_tree(tmp_path, files)
    assert _gaps(tmp_path, files) == [f"{_MISE}:env"]


@pytest.mark.parametrize("declared", ["0h", "0s"])
def test_a_repository_that_declares_no_age_owes_no_line(tmp_path: Path, declared: str) -> None:
    """`0h`, and `0s` that Mise documents, mean no age: no resolver's line is asked for."""
    files = {
        _MISE: f'[settings]\nminimum_release_age = "{declared}"\n',
        "pyproject.toml": "",
        "uv.lock": "",
    }
    assert _gaps(tmp_path, files) == []


_COMMENTED = '[tool.uv]\nexclude-newer = "72 hours"  # agreed  \n'


def test_the_fill_writes_its_line_and_nothing_around_it(tmp_path: Path) -> None:
    """A replaced line keeps its comment, and nothing around it changes."""
    gaps = _read(tmp_path, {**_CONFORMING, "pyproject.toml": _COMMENTED})
    edits = paradigm_repair_plan(tmp_path, gaps, [_FILL]).edits
    after = _COMMENTED.replace("72", "24").replace("  \n", "\n")
    assert [(e.path, e.before, e.after) for e in edits] == [("pyproject.toml", _COMMENTED, after)]


@pytest.mark.parametrize(
    ("link", "to"),
    [("linked", "real"), ("linked", "absent"), ("linked/uv.toml", "real/uv.toml")],
    ids=["through-a-link", "dangling", "tracked-link"],
)
def test_a_linked_carrier_is_never_edited(tmp_path: Path, link: str, to: str) -> None:
    """Git tracks nothing through a link and the carrier edit edits no link: the author moves it."""
    bound = f'{_CONFORMING[_MISE]}UV_CONFIG_FILE = "{{{{config_root}}}}/linked/uv.toml"\n'
    files = {**_CONFORMING, _MISE: bound, **({link: ""} if link.endswith(".toml") else {})}
    write_tree(tmp_path, {**_CONFORMING, _MISE: bound, "real/uv.toml": ""})
    (tmp_path / link).parent.mkdir(exist_ok=True)
    (tmp_path / link).symlink_to(tmp_path / to)
    gaps = list(release_age_gaps(load_repository_paradigm(), tmp_path, frozenset(files)))
    assert [gap.repair.startswith("replace the link") for gap in gaps] == [True]
    assert paradigm_repair_plan(tmp_path, gaps, [_FILL]).edits == ()


@pytest.mark.parametrize("carrier", [_MISE, _RENOVATE])
def test_a_tracked_link_is_read_as_a_link_never_through(tmp_path: Path, carrier: str) -> None:
    """Git tracks the link, not the text it leads to, which another clone need not hold."""
    write_tree(tmp_path, {**_CONFORMING, "real.txt": _EXEMPT[carrier]})
    (tmp_path / carrier).unlink()
    (tmp_path / carrier).symlink_to(tmp_path / "real.txt")
    paradigm, tracked = load_repository_paradigm(), frozenset(_CONFORMING)
    gaps = list(release_age_gaps(paradigm, tmp_path, tracked))
    assert [(g.carrier, g.repair.startswith("replace the link")) for g in gaps] == [(carrier, True)]
    assert release_age_exemptions(paradigm, tmp_path, tracked) == {}
    with pytest.raises(OSError, match=carrier):
        carrier_text(tmp_path, carrier)


def test_every_nested_renovate_age_is_shown_by_its_path(tmp_path: Path) -> None:
    """An age in a manager block or a rule is visible by its path, not only the two named scopes."""
    policy = (
        '{"minimumReleaseAge": "24 hours",\n'
        ' "packageRules": [{"matchUpdateTypes": ["minor"], "minimumReleaseAge": "3 days"}],\n'
        ' "vulnerabilityAlerts": {"minimumReleaseAge": "0 hours"}}\n'
    )
    files = {**_CONFORMING, _RENOVATE: policy}
    write_tree(tmp_path, files)
    assert release_age_exemptions(load_repository_paradigm(), tmp_path, frozenset(files)) == {
        "renovate": ["packageRules[0]=3 days", "vulnerabilityAlerts=0 hours"]
    }


def test_an_untracked_manifest_is_named_and_never_read(tmp_path: Path) -> None:
    """With no binding uv reads the manifest; untracked, it is named."""
    files = {**_CONFORMING, "pyproject.toml": '[tool.uv]\nexclude-newer = "72 hours"\n'}
    write_tree(tmp_path, files)
    tracked = frozenset(path for path in files if path != "pyproject.toml")
    gaps = list(release_age_gaps(load_repository_paradigm(), tmp_path, tracked))
    assert [(gap.carrier, gap.repair) for gap in gaps] == [
        ("pyproject.toml", "track pyproject.toml, so its release age is read")
    ]
    assert paradigm_repair_plan(tmp_path, gaps, [_FILL]).edits == ()


def test_an_untracked_renovate_policy_is_no_policy(tmp_path: Path) -> None:
    """Renovate reads its committed policy, so an untracked one is neither compared nor shown."""
    policy = '{"packageRules": [{"minimumReleaseAge": "3 days"}]}\n'
    files = {**_CONFORMING, _RENOVATE: policy}
    write_tree(tmp_path, files)
    tracked = frozenset(path for path in files if path != _RENOVATE)
    paradigm = load_repository_paradigm()
    assert list(release_age_gaps(paradigm, tmp_path, tracked)) == []
    assert release_age_exemptions(paradigm, tmp_path, tracked) == {}


def test_an_untracked_carrier_shows_no_exemption(tmp_path: Path) -> None:
    """An entry written in a carrier the index does not hold is not shown, whichever it is."""
    mise = (
        '[settings]\nminimum_release_age = "24h"\nminimum_release_age_excludes = ["npm:ours"]\n\n'
        f'{_BOUND}npm_config_min_release_age_exclude = "ours"\n'
        f'UV_CONFIG_FILE = "{{{{config_root}}}}/{_UV}"\n'
    )
    files = {
        **_CONFORMING,
        _MISE: mise,
        _UV: 'exclude-newer = "24 hours"\n\n[exclude-newer-package]\nours = false\n',
        "pyproject.toml": (
            '[tool.uv]\nexclude-newer = "24 hours"\n\n'
            "[tool.uv.exclude-newer-package]\nours = false\n"
        ),
    }
    write_tree(tmp_path, files)
    paradigm = load_repository_paradigm()

    def shown_without(untracked: str) -> set[str]:
        tracked = frozenset(path for path in files if path != untracked)
        return set(release_age_exemptions(paradigm, tmp_path, tracked))

    assert set(release_age_exemptions(paradigm, tmp_path, frozenset(files))) == {
        "mise",
        "uv",
        "npm",
    }
    assert shown_without(_MISE) == set()
    assert shown_without(_UV) == {"mise", "npm"}


def test_a_list_is_read_only_for_a_resolver_in_use(tmp_path: Path) -> None:
    """A repository that tracks no root lock shows no uv or npm exemption: it compares neither."""
    manifest = (
        '[tool.uv]\nexclude-newer = "24 hours"\n\n[tool.uv.exclude-newer-package]\nours = false\n'
    )
    files = {
        _MISE: f'{_AGED}{_BOUND}npm_config_min_release_age_exclude = "ours"\n',
        "pyproject.toml": manifest,
    }
    write_tree(tmp_path, files)
    assert release_age_exemptions(load_repository_paradigm(), tmp_path, frozenset(files)) == {}


@pytest.mark.parametrize(
    "name", ["NPM_CONFIG_MIN_RELEASE_AGE", "Npm_Config_Min_Release_Age_Exclude"]
)
def test_a_second_spelling_of_an_npm_key_is_named_and_never_filled(
    tmp_path: Path, name: str
) -> None:
    """The spelling set last is the one npm reads, so the lower-case key is the one place."""
    files = {**_CONFORMING, _MISE: f'{_CONFORMING[_MISE]}{name} = "7"\n'}
    gaps = _read(tmp_path, files)
    assert [gap.carrier for gap in gaps] == [f"{_MISE}:env.{name}"]
    assert paradigm_repair_plan(tmp_path, gaps, [_FILL]).edits == ()


@pytest.mark.parametrize(
    "held", ["1", "false", '{ value = "1" }'], ids=["number", "boolean", "table"]
)
def test_an_npm_age_that_is_no_text_is_a_value_in_another_form(tmp_path: Path, held: str) -> None:
    """A number is not the text npm compares, a boolean unsets the name: none is replaced."""
    files = {**_CONFORMING, _MISE: f"{_AGED}[env]\nnpm_config_min_release_age = {held}\n"}
    gaps = _read(tmp_path, files)
    assert [gap.carrier for gap in gaps] == [_NPM]
    assert paradigm_repair_plan(tmp_path, gaps, [_FILL]).edits == ()


@pytest.mark.parametrize("declared", ["0h", "3d"], ids=["no-age", "unread-age"])
def test_no_list_is_shown_where_no_age_is_compared(tmp_path: Path, declared: str) -> None:
    """At zero, or with an age in another form, no resolver is compared and no list is shown."""
    mise = (
        f'[settings]\nminimum_release_age = "{declared}"\n'
        'minimum_release_age_excludes = ["npm:ours"]\n\n'
        '[env]\nnpm_config_min_release_age_exclude = "ours"\n'
    )
    files = {**_CONFORMING, _MISE: mise}
    write_tree(tmp_path, files)
    assert release_age_exemptions(load_repository_paradigm(), tmp_path, frozenset(files)) == {}
