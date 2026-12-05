"""The release table's `rehearsal` key is admitted and read; every other shape is a gap."""

from typing import TYPE_CHECKING

import pytest

from ethos.repository.paradigm.gap import ParadigmGap
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path

_BINDING = ".ethos/release.toml"
_CARRIER = f"{_BINDING}:release.rehearsal"
_CI_PEER_ID = "github"
_RELEASE_BASE = '[protected_refs]\ntags = ["v*"]\n\n'
_PEER_WITH_CI = (
    '[[publication.peers]]\nid = "github"\nprovider = "github"\ngit_remote = "github"\n'
    'forge_repository = "https://github.test/team/repo"\n'
    'capabilities = ["ci_cd"]\n\n'
)
_PEER_WITHOUT_CI = (
    '[[publication.peers]]\nid = "github"\nprovider = "github"\ngit_remote = "github"\n'
    'forge_repository = "https://github.test/team/repo"\n'
    'capabilities = ["publication"]\n\n'
)


def _gaps(root: Path, release_toml: str) -> list[ParadigmGap]:
    """Report the conforming tree with this release binding; keep only release-binding gaps."""
    report = paradigm_report(root, {**CONFORMING, _BINDING: release_toml})
    raw_gaps = report["gaps"]
    assert isinstance(raw_gaps, list)
    gaps = [
        ParadigmGap(str(gap["obligation"]), str(gap["carrier"]), str(gap["repair"]))
        for gap in raw_gaps
    ]
    return [gap for gap in gaps if gap.obligation == "release-binding"]


def test_rehearsal_key_with_a_declared_ci_peer_is_admitted(tmp_path: Path) -> None:
    """A `[release.rehearsal]` table whose peer is declared with ci_cd produces no gap."""
    release = (
        _RELEASE_BASE + _PEER_WITH_CI + f'[release]\n[release.rehearsal]\npeer = "{_CI_PEER_ID}"\n'
    )
    assert _gaps(tmp_path, release) == []


def test_rehearsal_key_with_peer_missing_ci_cd_is_a_gap(tmp_path: Path) -> None:
    """A peer without `ci_cd` cannot serve as a rehearsal provider; the key is refused."""
    release = (
        _RELEASE_BASE
        + _PEER_WITHOUT_CI
        + f'[release]\n[release.rehearsal]\npeer = "{_CI_PEER_ID}"\n'
    )
    gaps = _gaps(tmp_path, release)
    assert [gap.carrier for gap in gaps] == [_CARRIER]
    assert gaps[0].obligation == "release-binding"


def test_rehearsal_key_with_undeclared_peer_is_a_gap(tmp_path: Path) -> None:
    """A peer name that no publication peer declares is refused."""
    release = (
        _RELEASE_BASE + _PEER_WITH_CI + '[release]\n[release.rehearsal]\npeer = "unknown-peer"\n'
    )
    gaps = _gaps(tmp_path, release)
    assert [gap.carrier for gap in gaps] == [_CARRIER]


@pytest.mark.parametrize(
    "unreadable",
    [
        'publication = "none"\n\n' + _RELEASE_BASE,
        _RELEASE_BASE + '[publication]\npeers = "none"\n\n',
    ],
    ids=["publication-not-a-table", "peers-not-a-list"],
)
def test_rehearsal_peer_is_a_gap_where_no_publication_peer_is_readable(
    tmp_path: Path, unreadable: str
) -> None:
    """A binding whose publication peers cannot be read declares no CI peer for the key."""
    release = unreadable + f'[release]\n[release.rehearsal]\npeer = "{_CI_PEER_ID}"\n'
    refused = ParadigmGap(
        "release-binding",
        _CARRIER,
        f'set peer to a publication peer that declares ci_cd; "{_CI_PEER_ID}" does not',
    )
    assert refused in _gaps(tmp_path, release)


def test_second_unrecognized_key_in_release_table_is_still_a_gap(
    tmp_path: Path,
) -> None:
    """Adding `rehearsal` does not suppress gaps for genuinely unknown keys."""
    release = (
        _RELEASE_BASE
        + _PEER_WITH_CI
        + f'[release]\nunknown_key = true\n[release.rehearsal]\npeer = "{_CI_PEER_ID}"\n'
    )
    gaps = _gaps(tmp_path, release)
    assert any("unknown_key" in gap.carrier for gap in gaps)


def test_rehearsal_value_that_is_not_a_table_is_a_gap(tmp_path: Path) -> None:
    """A scalar `rehearsal` value is refused; only a table is valid."""
    release = _RELEASE_BASE + _PEER_WITH_CI + f'[release]\nrehearsal = "{_CI_PEER_ID}"\n'
    gaps = _gaps(tmp_path, release)
    assert [gap.carrier for gap in gaps] == [_CARRIER]


def test_missing_release_table_produces_no_rehearsal_gap(tmp_path: Path) -> None:
    """Without a `[release]` table the reader returns at once; no rehearsal gap is emitted."""
    release = _RELEASE_BASE + _PEER_WITH_CI
    gaps = _gaps(tmp_path, release)
    assert all("rehearsal" not in gap.carrier for gap in gaps)


def test_rehearsal_key_missing_peer_field_is_a_gap(tmp_path: Path) -> None:
    """A `[release.rehearsal]` table without a `peer` field is refused."""
    release = _RELEASE_BASE + _PEER_WITH_CI + "[release]\n[release.rehearsal]\n"
    gaps = _gaps(tmp_path, release)
    assert [gap.carrier for gap in gaps] == [_CARRIER]


def test_rehearsal_table_with_another_key_is_a_gap(tmp_path: Path) -> None:
    """A `[release.rehearsal]` table reads only `peer`; another key is refused and left."""
    release = (
        _RELEASE_BASE
        + _PEER_WITH_CI
        + f'[release]\n[release.rehearsal]\npeer = "{_CI_PEER_ID}"\njobs = ["x"]\n'
    )
    gaps = _gaps(tmp_path, release)
    assert [gap.carrier for gap in gaps] == [_CARRIER]
