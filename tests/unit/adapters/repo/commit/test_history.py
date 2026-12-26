"""Exact history repair preserves source bytes and validates every rewritten edge."""

import pytest

import ethos.adapters.mutation.accepted.signature as repair
import ethos.adapters.repo.commit.history as history
import ethos.adapters.repo.commit.repaired as repaired
import ethos.adapters.repo.trust_anchor.verification as verification
from ethos.adapters.admission.publication import ref_update_admission_report
from ethos.adapters.mutation.publication.request import observe_remote_publication_effect
from ethos.adapters.repo.commit.creation import create_signed_payload
from ethos.adapters.repo.commit.history import history_repair_coordinates
from ethos.adapters.repo.commit.history import history_repair_scope
from ethos.adapters.repo.commit.history import prepare_history_repair
from ethos.adapters.repo.commit.history import replacement_payload
from ethos.adapters.repo.commit.history import validate_history_repair
from ethos.adapters.repo.commit.repaired import repaired_peer_ref_provenance
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import unsigned_commit_payload
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.fixture_signer import configure_fixture_signer
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.signature import resign
from tests.support.signature import signature_repository


def _history(tmp_path, *, email="wrong@example.invalid"):
    repo = init_git_repo(tmp_path / "repo")
    configure_fixture_signer(repo, own=tmp_path)
    before = git(repo, "rev-parse", "HEAD")
    (repo / "value").write_text("preserved\n")
    git(repo, "add", "value")
    tree = git(repo, "write-tree")
    selected = run_git(
        repo,
        "commit-tree",
        tree,
        "-p",
        before,
        "-m",
        "fix: wrong attribution",
        env={"GIT_AUTHOR_NAME": "Wrong", "GIT_AUTHOR_EMAIL": email},
    ).stdout.strip()
    old = git(repo, "commit-tree", tree, "-p", selected, "-m", "fix: descendant")
    corrections = {
        selected: {
            "author": {
                "expected": {"name": "Wrong", "email": email},
                "replacement": {"name": "ETHOS Test", "email": "test@example.invalid"},
            }
        }
    }
    return repo, old, selected, before, corrections


def test_history_scope_reads_only_explicit_correction_payloads(tmp_path, monkeypatch):
    """Fresh native parent edges select descendants without decoding unaffected history."""
    repo, old, selected, _before, corrections = _history(tmp_path)
    requested = []
    native_read = history.read_objects

    def observe(root, objects, **kwargs):
        requested.append(tuple(objects))
        return native_read(root, objects, **kwargs)

    monkeypatch.setattr(history, "read_objects", observe)
    before = git(repo, "show-ref")
    assert history_repair_scope(repo, old, corrections=corrections) == (selected, old)
    assert requested == [(selected,)]
    assert git(repo, "show-ref") == before


@pytest.mark.parametrize("ending", [b"\n", b"\r\n"])
def test_attribution_trailer_removal_preserves_every_other_message_byte(tmp_path, ending):
    """Only the exact authorized coauthor trailer may change, never surrounding prose."""
    repo, old, _selected, _before, _corrections = _history(tmp_path)
    raw = unsigned_commit_payload(run_git(repo, "cat-file", "commit", old, text=False).stdout)
    header = raw.partition(b"\n\n")[0]
    trailer = b"Co-authored-by: Example Agent <agent@example.invalid>"
    body = ending.join(
        (
            b"fix: preserve all prose",
            b"",
            b"The same identity in prose: Example Agent <agent@example.invalid>.",
            b"",
            trailer,
            b"Co-authored-by: Real Contributor <real@example.invalid>",
            b"Signed-off-by: Real Contributor <real@example.invalid>",
            b"",
        )
    )
    payload = header + b"\n\n" + body
    parents = tuple(
        line.split(b" ", 1)[1].decode()
        for line in header.splitlines()
        if line.startswith(b"parent ")
    )
    corrected = replacement_payload(
        repo,
        payload,
        parents=parents,
        correction={"remove_attribution_trailers": [trailer.decode()]},
    )
    assert corrected == header + b"\n\n" + body.replace(trailer + ending, b"", 1)


@pytest.mark.parametrize(
    "trailer",
    [
        "Co-authored-by: Missing <missing@example.invalid>",
        "Signed-off-by: Real <real@example.invalid>",
        "not a trailer",
        "Co-authored-by: Bad\nInjected",
    ],
)
def test_attribution_trailer_removal_rejects_unselected_message_edits(tmp_path, trailer):
    """Missing attribution or unrelated message fields cannot become repair authority."""
    repo, old, _selected, _before, _corrections = _history(tmp_path)
    payload = unsigned_commit_payload(run_git(repo, "cat-file", "commit", old, text=False).stdout)
    parents = tuple(
        line.split(b" ", 1)[1].decode()
        for line in payload.partition(b"\n\n")[0].splitlines()
        if line.startswith(b"parent ")
    )
    with pytest.raises(ValueError, match="history_repair_"):
        replacement_payload(
            repo, payload, parents=parents, correction={"remove_attribution_trailers": [trailer]}
        )


def test_public_history_repair_removes_only_authorized_false_coauthor(tmp_path):
    """History repair preserves a real contributor while correcting false attribution."""
    repo, _initial, _candidate = signature_repository(tmp_path, coupled=True)
    message = (
        "fix: correct attribution\n\n"
        "Keep this explanation unchanged.\n\n"
        "Co-authored-by: Example Agent <agent@example.invalid>\n"
        "Co-authored-by: Real Contributor <real@example.invalid>\n"
    )
    head = git(
        repo, "commit-tree", git(repo, "rev-parse", "HEAD^{tree}"), "-p", "HEAD", "-m", message
    )
    for branch in ("dev", "candidate/dev", "main"):
        git(repo, "update-ref", f"refs/heads/{branch}", head)
    backup = tmp_path / "original.bundle"
    git(repo, "bundle", "create", str(backup), "refs/heads/dev")
    result = repair.repair_signature(
        root=repo,
        expect_head=head,
        corrections={
            head: {
                "remove_attribution_trailers": [
                    "Co-authored-by: Example Agent <agent@example.invalid>"
                ]
            }
        },
        reason="Correct owner-confirmed false coauthor, preserve true contributor",
        backup=backup,
        apply=True,
        authorized=True,
    )
    assert result["verdict"] == "pass", result
    repaired_head = result["head"]
    assert isinstance(repaired_head, str)
    corrected = git(repo, "show", "-s", "--format=%B", repaired_head)
    assert (
        corrected
        == message.replace("Co-authored-by: Example Agent <agent@example.invalid>\n", "").strip()
    )
    assert git(repo, "rev-parse", f"{head}^{{tree}}") == git(repo, "rev-parse", "HEAD^{tree}")
    assert "Co-authored-by: Example Agent" in git(repo, "show", "-s", "--format=%B", head)


@pytest.mark.parametrize("case", ["valid", "subject", "unsigned"])
def test_repaired_history_descendants_keep_forward_commit_admission(tmp_path, case):
    """Verified old history cannot excuse an invalid later commit or re-scan history."""
    repo, old, _candidate = signature_repository(tmp_path, coupled=True)
    bundle = tmp_path / "original.bundle"
    git(repo, "bundle", "create", str(bundle), "refs/heads/dev")
    result = repair.repair_signature(
        root=repo,
        expect_head=old,
        corrections={old: {"resign": True}},
        reason="Correct original signature",
        backup=bundle,
        apply=True,
        authorized=True,
    )
    assert result["verdict"] == "pass", result
    replacement = result["head"]
    assert isinstance(replacement, str)
    tree = git(repo, "rev-parse", f"{replacement}^{{tree}}")
    new = git(
        repo,
        "commit-tree",
        *(("-S",) if case != "unsigned" else ()),
        tree,
        "-p",
        replacement,
        "-m",
        "invalid subject" if case == "subject" else "fix: normal forward contribution",
    )
    refs = git(repo, "show-ref")
    observed = ref_update_admission_report(
        repo, target_ref="refs/heads/dev", proposed_head=new, remote_head=old, remote_name="origin"
    )
    admission = observed["commit_policy_admission"]
    assert isinstance(admission, dict)
    assert admission["update_kind"] == "repair"
    assert admission["repair_replacement"] == replacement
    assert admission["integration_baseline"] == replacement
    assert admission["revisions"] == [new]
    assert observed["verdict"] == ("pass" if case == "valid" else "block"), observed
    if case != "valid":
        assert {item["commit"] for item in admission["violations"]} == {new}
    if case == "valid":
        assert repaired_peer_ref_provenance(repo, ref="refs/heads/main", old=old, new=new)
        assert repaired_peer_ref_provenance(repo, ref="refs/heads/other", old=old, new=new) is None
        assert repaired_peer_ref_provenance(repo, ref="refs/tags/v1", old=old, new=new) is None
        assert (
            repaired_peer_ref_provenance(repo, ref="refs/heads/main", old=old + "0", new=new)
            is None
        )
        unrelated = git(repo, "commit-tree", "-S", tree, "-p", old, "-m", "fix: unrelated")
        assert (
            repaired_peer_ref_provenance(repo, ref="refs/heads/main", old=old, new=unrelated)
            is None
        )
    assert git(repo, "show-ref") == refs
    cli = (run_ethos if case == "valid" else run_ethos_blocked)(
        "hook",
        "commit-range",
        "--target-ref",
        "refs/heads/dev",
        "--proposed-head",
        new,
        "--remote-head",
        old,
        "--remote",
        "origin",
        "--json",
        cwd=repo,
    )
    assert cli["verdict"] == observed["verdict"]
    if case == "valid":
        assert cli["verdict"] == "pass", cli
        remotes = {}
        for peer in ("first", "second"):
            remote = tmp_path / f"{peer}.git"
            git(tmp_path, "init", "--bare", str(remote))
            git(repo, "push", str(remote), f"{old}:refs/heads/dev")
            remotes[peer] = str(remote)
        effect, observations, gaps = observe_remote_publication_effect(
            root=repo,
            source_ref=new,
            target_refs=("refs/heads/dev",),
            remotes=remotes,
            ref_admissions={
                "refs/heads/dev": {"ref_kind": "branch", "remote_mutation_allowed": True}
            },
        )
        assert not gaps, gaps
        assert effect is not None
        assert effect.source.object_oid == new
        assert len(effect.targets) == len(observations) == 2
        assert {
            (update.expected, update.desired)
            for target in effect.targets
            for update in target.updates
        } == {(old, new)}
        assert {git(tmp_path / f"{peer}.git", "rev-parse", "dev") for peer in remotes} == {old}
        assert git(repo, "show-ref") == refs


@pytest.mark.parametrize("case", ["missing_effect", "ambiguous", "tampered", "revoked_trust"])
def test_repair_descendant_provenance_revalidates_evidence_and_trust(tmp_path, monkeypatch, case):
    """Prior success is not reusable authority after its selected evidence changes."""
    repo, old, _candidate = signature_repository(tmp_path, coupled=True)
    result = resign(repo, old, apply=True, authorized=True)
    assert result["verdict"] == "pass", result
    replacement = result["head"]
    assert isinstance(replacement, str)
    tree = git(repo, "rev-parse", f"{replacement}^{{tree}}")
    new = git(repo, "commit-tree", "-S", tree, "-p", replacement, "-m", "fix: descendant")
    assert repaired_peer_ref_provenance(repo, ref="refs/heads/dev", old=old, new=new)
    selected, records = repaired.read_attestation_set(repo)
    if case == "missing_effect":
        records = tuple(record for record in records if record.predicate != "effect:git-ref-update")
    elif case == "ambiguous":
        record = next(record for record in records if record.predicate == repaired.RESULT)
        records = (*records, record)
    elif case == "tampered":
        records = tuple(
            record.model_copy(update={"plan_digest": "0" * 64})
            if record.predicate == repaired.RESULT
            else record
            for record in records
        )
    else:
        anchor = tmp_path / "trust/allowed-signers"
        anchor.write_text("")
    monkeypatch.setattr(repaired, "read_attestation_set", lambda _root: (selected, records))
    if case == "missing_effect":
        assert repaired_peer_ref_provenance(repo, ref="refs/heads/dev", old=old, new=new) is None
    else:
        gap = {
            "ambiguous": "signature_repair_evidence_ambiguous",
            "tampered": "signature_repair_plan_mismatch",
            "revoked_trust": "history_repair_signature_untrusted",
        }[case]
        with pytest.raises(ValueError, match=gap):
            repaired_peer_ref_provenance(repo, ref="refs/heads/dev", old=old, new=new)


def test_history_repair_preserves_every_unchanged_field_and_parent(tmp_path):
    repo, old, selected, before, corrections = _history(tmp_path)
    original_refs = git(repo, "show-ref")
    result = prepare_history_repair(repo, old, corrections=corrections)
    assert result["replacement"] != old
    assert set(result["mapping"]) == {selected, old}
    assert before not in result["mapping"]
    validate_history_repair(repo, old, result["replacement"], corrections=corrections)
    assert git(repo, "show-ref") == original_refs
    assert git(repo, "rev-parse", f"{old}^{{tree}}") == git(
        repo, "rev-parse", f"{result['replacement']}^{{tree}}"
    )
    for replacement in result["mapping"].values():
        git(repo, "verify-commit", replacement)


def test_history_repair_replaces_an_empty_recorded_address(tmp_path):
    repo, old, selected, _before, corrections = _history(tmp_path, email="")
    assert git(repo, "log", "-1", "--format=%an <%ae>", selected) == "Wrong <>"
    result = prepare_history_repair(repo, old, corrections=corrections)
    validate_history_repair(repo, old, result["replacement"], corrections=corrections)
    repaired = result["mapping"][selected]
    assert (
        git(repo, "log", "-1", "--format=%an <%ae>", repaired)
        == "ETHOS Test <test@example.invalid>"
    )


def test_an_empty_expected_address_selects_only_an_empty_recorded_one(tmp_path):
    repo, old, selected, _before, corrections = _history(tmp_path)
    corrections[selected]["author"]["expected"]["email"] = ""
    with pytest.raises(ValueError, match="history_repair_expected_identity_mismatch"):
        prepare_history_repair(repo, old, corrections=corrections)


@pytest.mark.parametrize("field", ["name", "email"])
def test_a_replacement_never_writes_an_empty_identity(tmp_path, field):
    repo, old, selected, _before, corrections = _history(tmp_path, email="")
    corrections[selected]["author"]["replacement"][field] = ""
    with pytest.raises(ValueError, match="history_repair_correction_invalid"):
        history_repair_scope(repo, old, corrections=corrections)


@pytest.mark.parametrize(
    "case", ["wrong_expected", "unreachable", "changed_tree", "changed_message"]
)
def test_history_repair_rejects_unselected_or_changed_semantics(tmp_path, case):
    repo, old, selected, _before, corrections = _history(tmp_path)
    if case == "wrong_expected":
        corrections[selected]["author"]["expected"]["name"] = "Not the original"
    if case == "unreachable":
        corrections = {"0" * 40: corrections[selected]}
    if case in {"wrong_expected", "unreachable"}:
        with pytest.raises(ValueError, match="history_repair_"):
            prepare_history_repair(repo, old, corrections=corrections)
        return
    result = prepare_history_repair(repo, old, corrections=corrections)
    tree = git(repo, "rev-parse", f"{old}^{{tree}}")
    if case == "changed_tree":
        (repo / "value").write_text("not-preserved\n")
        git(repo, "add", "value")
        tree = git(repo, "write-tree")
    invalid = git(
        repo,
        "commit-tree",
        "-S",
        tree,
        "-p",
        result["mapping"][selected],
        "-m",
        "fix: changed message" if case == "changed_message" else "fix: descendant",
    )
    with pytest.raises(ValueError, match="history_repair_"):
        validate_history_repair(repo, old, invalid, corrections=corrections)


@pytest.mark.parametrize("damaged", [False, True])
def test_backup_must_restore_objects_without_borrowing_original_repository(tmp_path, damaged):
    repo, old, _selected, _before, corrections = _history(tmp_path)
    git(repo, "update-ref", "refs/heads/dev", old)
    backup = tmp_path / "original.bundle"
    git(repo, "bundle", "create", str(backup), "refs/heads/dev")
    if damaged:
        backup.write_bytes(backup.read_bytes()[:-10])
        # Header/prerequisite validation alone accepts a damaged pack.
        assert run_git(repo, "bundle", "verify", str(backup), check=False).returncode == 0
        with pytest.raises(ValueError, match="history_repair_backup_not_recoverable"):
            history_repair_coordinates(
                repo, old, corrections=corrections, reason="repair", backup=backup
            )
    else:
        observed = history_repair_coordinates(
            repo, old, corrections=corrections, reason="repair", backup=backup
        )
        assert observed["affected_count"] == 2
    assert not list((repo / ".git").glob("ethos-history-restore-*"))


def test_resigning_with_the_same_trusted_key_is_rejected_before_object_creation(tmp_path):
    repo, old, _selected, _before, corrections = _history(tmp_path)
    signed = prepare_history_repair(repo, old, corrections=corrections)["replacement"]
    before = git(repo, "count-objects", "-v"), git(repo, "show-ref")
    with pytest.raises(ValueError, match="history_repair_no_effect"):
        history_repair_scope(repo, signed, corrections={signed: {"resign": True}})
    assert (git(repo, "count-objects", "-v"), git(repo, "show-ref")) == before


def test_history_validation_rejects_trust_change_after_native_batch(tmp_path, monkeypatch):
    """History verification must not bypass the current native trust owner in its batch loop."""
    repo, old, _selected, _before, corrections = _history(tmp_path)
    prepared = prepare_history_repair(repo, old, corrections=corrections)
    before = git(repo, "show-ref")
    native = verification.run_git
    verified = []

    def revoke_after_batch(root, *args, **kwargs):
        result = native(root, *args, **kwargs)
        if "verify-commit" in args:
            assert result.returncode == 0, result.stderr
            verified.append(True)
            (tmp_path / "trust/allowed-signers").write_bytes(b"")
        return result

    monkeypatch.setattr(verification, "run_git", revoke_after_batch)
    with pytest.raises(ValueError, match="history_repair_signature_untrusted"):
        validate_history_repair(repo, old, prepared["replacement"], corrections=corrections)
    assert verified
    assert git(repo, "show-ref") == before


@pytest.mark.parametrize("selected_first", [False, True])
def test_history_repair_preserves_merge_parent_order_and_rejects_permutation(
    tmp_path, selected_first
):
    """A valid repair preserves each merge edge and every non-selected payload byte."""
    repo, descendant, selected, before, corrections = _history(tmp_path)
    tree = git(repo, "rev-parse", f"{descendant}^{{tree}}")
    side = git(repo, "commit-tree", tree, "-p", before, "-m", "fix: independent side")
    parents = (descendant, side) if selected_first else (side, descendant)
    old = git(repo, "commit-tree", tree, "-p", parents[0], "-p", parents[1], "-m", "fix: merge")
    originals = {
        oid: run_git(repo, "cat-file", "commit", oid, text=False).stdout
        for oid in (before, selected, descendant, side, old)
    }
    refs = git(repo, "show-ref")
    prepared = prepare_history_repair(repo, old, corrections=corrections)
    mapping = prepared["mapping"]
    assert set(mapping) == {selected, descendant, old}
    for previous, current in mapping.items():
        expected = originals[previous]
        for source, target in mapping.items():
            expected = expected.replace(
                f"parent {source}\n".encode(), f"parent {target}\n".encode()
            )
        if previous == selected:
            expected = expected.replace(
                b"author Wrong <wrong@example.invalid> ",
                b"author ETHOS Test <test@example.invalid> ",
                1,
            )
        actual = run_git(repo, "cat-file", "commit", current, text=False).stdout
        assert unsigned_commit_payload(actual) == expected
        git(repo, "verify-commit", current)
    mapped = tuple(mapping.get(parent, parent) for parent in parents)
    assert git(repo, "show", "-s", "--format=%P", prepared["replacement"]).split() == list(mapped)
    merge = unsigned_commit_payload(
        run_git(repo, "cat-file", "commit", prepared["replacement"], text=False).stdout
    )
    invalid = create_signed_payload(
        repo,
        merge.replace(
            f"parent {mapped[0]}\nparent {mapped[1]}\n".encode(),
            f"parent {mapped[1]}\nparent {mapped[0]}\n".encode(),
            1,
        ),
    )
    with pytest.raises(ValueError, match="history_repair_"):
        validate_history_repair(repo, old, invalid, corrections=corrections)
    assert git(repo, "show-ref") == refs
    assert {
        oid: run_git(repo, "cat-file", "commit", oid, text=False).stdout for oid in originals
    } == originals
