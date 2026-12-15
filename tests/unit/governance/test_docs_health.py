"""Regression coverage for documentation command validation."""

import errno
from typing import TYPE_CHECKING

import pytest

from ethos.application.docs_registry import docs_registry_report
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.domain.status import audit_for_root
from ethos.repository.design.integrity import design_integrity_report
from ethos.repository.design.integrity import front_matter_ok
from ethos.repository.policy.references.closure import repository_semantic_closure
from ethos.repository.registry.docs.health import docs_health_report
from ethos.repository.registry.docs.health import ethos_command_tokens
from ethos.repository.registry.docs.health import shell_commands
from ethos.repository.registry.docs.registry import front_matter
from tests.support.documentation import documentation_fixture
from tests.support.documentation import nonblank_lines
from tests.support.documentation import padded_to
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_file
from tests.support.literal_cases import literal_case

if TYPE_CHECKING:
    from pathlib import Path


def write_active_doc(root: Path, command: str) -> None:
    """Write a canonical document and a command under the same metadata fixture."""
    path = root / "docs/reference/example.md"
    path.parent.mkdir(parents=True)
    fence = chr(96) * 3
    path.write_text(
        documentation_fixture("ethos:example", "reference", "canonical", "Example")
        + f"\n{fence}bash\n{command}\n{fence}\n"
    )


@pytest.mark.parametrize(
    ("command", "invalid"),
    literal_case(
        "governance.test_docs_health:parametrize:test_docs_health_resolves_commands_through_the_live_command_tree:0"
    ),
)
def test_docs_health_resolves_commands_through_the_live_command_tree(
    tmp_path: Path, command: str, invalid: str | None
) -> None:
    write_active_doc(tmp_path, command)

    report = docs_registry_report(tmp_path)

    assert report["invalid_command_examples"] == (
        []
        if invalid is None
        else [f"unknown_ethos_command_example:docs/reference/example.md:17:{invalid}"]
    )


def test_docs_health_leaves_plan_navigation_to_the_plan_owners(tmp_path: Path) -> None:
    """Plan discoverability comes from the registry links, not a hand-kept index check."""
    plans = tmp_path / "docs" / "plans"
    plans.mkdir(parents=True)
    (plans / "README.md").write_text(
        documentation_fixture("docs:plans", "index", "planned", "Plans"), encoding="utf-8"
    )
    (plans / "orphan.md").write_text(
        documentation_fixture("ethos:orphan-plan", "plan", "active", "Orphan Plan"),
        encoding="utf-8",
    )

    report = docs_registry_report(tmp_path)

    assert "unindexed_plans" not in report


def test_docs_health_admits_a_plan_the_directory_readme_routes_to(tmp_path: Path) -> None:
    """A plan is found through its directory's link and its declared role, not an index check."""
    plans = tmp_path / "docs" / "plans"
    plans.mkdir(parents=True)
    (plans / "README.md").write_text(
        documentation_fixture("docs:plans", "index", "canonical", "Plans")
        + "\nStart with [Orphan](orphan.md).\n",
        encoding="utf-8",
    )
    (plans / "orphan.md").write_text(
        documentation_fixture("ethos:orphan-plan", "plan", "active", "Orphan Plan"),
        encoding="utf-8",
    )

    report = docs_registry_report(tmp_path)

    assert report["verdict"] == "pass", report["required_gaps"]
    assert "unindexed_plans" not in report


def test_a_departing_value_keeps_the_content_checks_it_had(tmp_path: Path) -> None:
    """A page still on `active`, which the lifecycle alone no longer admits, keeps every check."""
    path = tmp_path / "docs/reference/example.md"
    path.parent.mkdir(parents=True)
    path.write_text(
        "---\nsubject: ethos:example\nrole: reference\nstate: active\nrelations: {}\n---\n\n"
        "no title, no guidance, and a Status that names nothing.\n"
    )

    report = docs_registry_report(tmp_path)

    assert report["verdict"] == "block"
    assert "docs_visible_title_missing:docs/reference/example.md" in report["required_gaps"]


@pytest.mark.parametrize("boundary", [False, True])
def test_docs_health_retains_only_meaningful_readme_boundaries(tmp_path, boundary) -> None:
    """An empty directory cannot use metadata to masquerade as navigation."""
    path = tmp_path / "docs/native/README.md"
    path.parent.mkdir(parents=True)
    text = documentation_fixture("docs:native", "index", "canonical", "Native")
    if boundary:
        text = text.replace("relations: {}", "relations:\n  canonical_for: native documentation")
    path.write_text(text)
    report = docs_registry_report(tmp_path)
    assert report["readme_disposition"] == ["docs_readme_without_children:docs/native/README.md"]


def test_docs_health_requires_a_navigation_entrypoint_for_multiple_topics(tmp_path: Path) -> None:
    """A reader can enter a multi-topic directory without guessing file names."""
    topic = tmp_path / "docs/topic"
    topic.mkdir(parents=True)
    for name in ("first", "second"):
        (topic / f"{name}.md").write_text(
            documentation_fixture(f"ethos:{name}", "explanation", "canonical", name.title())
        )

    missing = docs_health_report(tmp_path)
    assert missing["readme_disposition"] == ["docs_readme_missing:docs/topic/README.md"]

    readme = topic / "README.md"
    readme.write_text(documentation_fixture("docs:topic", "index", "canonical", "Topic"))
    no_route = docs_health_report(tmp_path)
    assert no_route["readme_disposition"] == [
        "docs_readme_without_local_route:docs/topic/README.md"
    ]
    fence = chr(96) * 3
    readme.write_text(readme.read_text() + f"\n{fence}text\n[First](first.md)\n{fence}\n")
    assert docs_health_report(tmp_path)["readme_disposition"] == no_route["readme_disposition"]
    readme.write_text(readme.read_text() + "\nStart with [First](first.md).\n")
    assert docs_health_report(tmp_path)["readme_disposition"] == []


def test_docs_health_routes_nested_topics_from_a_portable_root(tmp_path: Path) -> None:
    """The same rule applies to an adopter-selected root, not only docs/."""
    profile = tmp_path / ".ethos/profile.toml"
    profile.parent.mkdir()
    profile.write_text("profile_id = 'sample'\n[roots]\ndocs = 'handbook'\n")
    handbook = tmp_path / "handbook"
    topic = handbook / "topics"
    topic.mkdir(parents=True)
    (handbook / "overview.md").write_text(
        documentation_fixture("adopter:overview", "explanation", "canonical", "Overview")
    )
    (topic / "one.md").write_text(
        documentation_fixture("adopter:one", "explanation", "active", "One")
    )
    (topic / "two.md").write_text(
        documentation_fixture("adopter:two", "explanation", "active", "Two")
    )

    assert docs_health_report(tmp_path)["readme_disposition"] == [
        "docs_readme_missing:handbook/README.md",
        "docs_readme_missing:handbook/topics/README.md",
    ]


@pytest.mark.parametrize("suffix", [".toml", ".json"])
@pytest.mark.parametrize("prefix", ["", "./", "../_meta/"])
def test_docs_health_routes_metadata_without_indexing_generated_diagrams(
    tmp_path: Path, prefix: str, suffix: str
) -> None:
    """Native documentation data needs an entrance; generated diagrams do not."""
    metadata = tmp_path / "docs/_meta"
    metadata.mkdir(parents=True)
    contents = "[meta]\nversion = 1\n" if suffix == ".toml" else "{}\n"
    for name in ("stable-paths", "taxonomy"):
        (metadata / f"{name}{suffix}").write_text(contents)
    diagrams = tmp_path / "docs/_generated"
    diagrams.mkdir()
    for name in ("a.mmd", "b.mmd"):
        (diagrams / name).write_text("graph LR\n")

    assert docs_health_report(tmp_path)["readme_disposition"] == [
        "docs_readme_missing:docs/_meta/README.md"
    ]

    (metadata / "README.md").write_text(
        documentation_fixture("docs:metadata", "index", "canonical", "Metadata")
        + f"\nRead [Taxonomy]({prefix}taxonomy{suffix}) "
        + f"and [Stable paths]({prefix}stable-paths{suffix}).\n"
    )
    assert docs_health_report(tmp_path)["readme_disposition"] == []


def test_docs_health_reports_missing_invalid_and_duplicate_metadata(tmp_path: Path) -> None:
    docs = tmp_path / "docs" / "reference"
    docs.mkdir(parents=True)
    (docs / "first.md").write_text(
        documentation_fixture("ethos:duplicate", "unknown", "unexpected", "First"), encoding="utf-8"
    )
    (docs / "second.md").write_text(
        documentation_fixture("ethos:duplicate", "reference", "canonical", "Second"),
        encoding="utf-8",
    )
    (docs / "missing.md").write_text("# Missing metadata\n", encoding="utf-8")

    report = docs_health_report(tmp_path)

    assert report["verdict"] == "block"
    assert report["missing_metadata"] == ["docs/reference/missing.md"]
    assert report["invalid_state"] == ["invalid_state:docs/reference/first.md:unexpected"]
    assert report["invalid_role"] == ["invalid_role:docs/reference/first.md:unknown"]
    assert report["duplicate_subjects"] == [
        "duplicate_subject:ethos:duplicate:docs/reference/first.md,docs/reference/second.md"
    ]


def test_docs_health_rejects_missing_document_after_registry_observation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A stale registry entry cannot turn a vanished document into a green gate."""
    entry = {
        "path": "docs/reference/removed.md",
        "subject": "ethos:removed",
        "role": "reference",
        "state": "canonical",
        "relations": {},
    }
    monkeypatch.setattr(
        "ethos.repository.registry.docs.health.build_docs_registry",
        lambda _root, **_kwargs: [entry],
    )

    report = docs_health_report(tmp_path)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == ["docs_source_unavailable:docs/reference/removed.md"]
    assert report["document_count"] == 0
    assert docs_registry_report(tmp_path)["required_gaps"] == report["required_gaps"]


def test_shell_command_reports_native_invocation_forms_and_malformed_quotes(tmp_path: Path) -> None:
    path = tmp_path / "commands.md"
    path.write_text(
        """```bash
# ignored
env ETHOS_ACTOR=agent:test ethos status \\
  --json
uv run --package ethos ethos plan --changed --json
python -m ethos.cli prove --json
printf 'not ethos'
ethos "unterminated
```
""",
        encoding="utf-8",
    )

    commands = shell_commands(path)

    assert commands == [
        (3, "env ETHOS_ACTOR=agent:test ethos status --json"),
        (5, "uv run --package ethos ethos plan --changed --json"),
        (6, "python -m ethos.cli prove --json"),
        (7, "printf 'not ethos'"),
        (8, 'ethos "unterminated'),
    ]
    assert [ethos_command_tokens(command) for _, command in commands] == [
        ["status", "--json"],
        ["plan", "--changed", "--json"],
        ["prove", "--json"],
        [],
        ['"unterminated'],
    ]


def _comment_wrapped_document(text: str) -> str:
    """Keep one YAML payload while hiding its carrier before the rendered H1."""
    metadata, delimiter, body = text.partition("\n---\n")
    assert delimiter
    return f"<!--\n{metadata}\n---\n-->{body}"


def test_docs_registry_reads_no_metadata_from_a_comment_wrapper(tmp_path: Path) -> None:
    """Plain front matter is the only carrier; a comment-wrapped declaration reads as missing."""
    write_active_doc(tmp_path, "ethos status --json")
    path = tmp_path / "docs/reference/example.md"
    path.write_text(_comment_wrapped_document(path.read_text()))

    report = docs_registry_report(tmp_path)

    assert report["verdict"] == "block"
    assert report["missing_metadata"] == ["docs/reference/example.md"]
    assert not front_matter_ok(path)
    assert front_matter(path) == {}


def test_docs_registry_accepts_adopter_native_reader_guidance(tmp_path: Path) -> None:
    """Portable quality does not require ETHOS-specific prose labels."""
    path = tmp_path / "docs/guide.md"
    path.parent.mkdir()
    content = (
        "---\nsubject: demo:guide\nrole: how-to\nstate: active\nrelations: {}\n---\n\n"
        "# Delivery guide\n\n## When to use\n\nUse this route for a governed delivery.\n"
    )
    path.write_text(content)

    report = docs_registry_report(tmp_path)

    assert report["verdict"] == "pass", report
    assert report["required_gaps"] == []


def test_docs_registry_rejects_visible_guidance_without_a_title(tmp_path: Path) -> None:
    """Three familiar labels cannot replace a document's reader-facing title."""
    write_active_doc(tmp_path, "ethos status --json")
    path = tmp_path / "docs/reference/example.md"
    path.write_text(path.read_text().replace("# Example\n\n", "", 1))

    report = docs_registry_report(tmp_path)

    assert report["verdict"] == "block"
    assert "docs_visible_title_missing:docs/reference/example.md" in report["required_gaps"]


def test_docs_registry_rejects_a_duplicate_metadata_key(tmp_path: Path) -> None:
    """A repeated YAML key cannot select one of two declared states."""
    write_active_doc(tmp_path, "ethos status --json")
    path = tmp_path / "docs/reference/example.md"
    path.write_text(path.read_text().replace("state: canonical", "state: active\nstate: canonical"))

    report = docs_registry_report(tmp_path)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == ["docs_metadata_invalid:docs/reference/example.md:syntax"]


@pytest.mark.parametrize("docs", ["docs/native", "handbook"])
def test_docs_health_uses_only_the_declared_portable_documentation_root(tmp_path, docs) -> None:
    """Native layout is retained; unrelated product carriers are never absorbed."""
    if docs == "handbook":
        profile = tmp_path / ".ethos/profile.toml"
        profile.parent.mkdir()
        profile.write_text("profile_id = 'sample'\n[roots]\ndocs = 'handbook'\n")
    guide = tmp_path / docs / "guide.md"
    guide.parent.mkdir(parents=True)
    content = documentation_fixture("adopter:guide", "how-to", "active", "Guide")
    guide.write_text(content)
    distribution = tmp_path / "distributions/python/README.md"
    distribution.parent.mkdir(parents=True)
    distribution.write_text("# Product-only carrier\n")
    report = docs_registry_report(tmp_path)
    assert report["verdict"] == "pass"
    assert report["required_gaps"] == []
    assert [entry["path"] for entry in report["registry"]] == [f"{docs}/guide.md"]


@pytest.mark.parametrize(
    ("path", "content", "gap"),
    [
        (
            ".ethos/profile.toml",
            "profile_id='sample'\n[roots]\ndocs='../outside'\n",
            "repository_profile_invalid:.ethos/profile.toml",
        ),
        ("docs/_meta/taxonomy.toml", "[states\n", "docs_taxonomy_invalid:docs/_meta/taxonomy.toml"),
    ],
)
def test_docs_health_fails_closed_for_invalid_native_configuration(tmp_path, path, content, gap):
    """Malformed native inputs never silently select default roots or taxonomy."""
    write_active_doc(tmp_path, "ethos status --json")
    write_file(tmp_path / path, content)
    report = docs_registry_report(tmp_path)
    assert report["verdict"] == "block"
    assert report["document_count"] == 0
    assert report["required_gaps"] == [gap]


@pytest.mark.parametrize(
    ("module", "consumer"),
    [
        ("ethos.repository.registry.docs.health", docs_health_report),
        ("ethos.repository.design.integrity", design_integrity_report),
        ("ethos.repository.policy.references.closure", repository_semantic_closure),
    ],
)
def test_docs_health_does_not_reclassify_unrelated_registry_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, module, consumer
) -> None:
    message = "unrelated native read failure"

    def fail(_root: Path, **_kwargs: object) -> list[dict[str, str]]:
        raise ValueError(message)

    (tmp_path / "docs").mkdir()
    monkeypatch.setattr(f"{module}.build_docs_registry", fail)
    with pytest.raises(ValueError, match=message):
        consumer(tmp_path)


@pytest.mark.parametrize("relative", [None, "docs/reference/data.toml", "outside.md"])
def test_docs_health_preserves_unrelated_operating_system_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, relative: str | None
) -> None:
    """Only unavailable selected Markdown may become a docs-source gap."""
    (tmp_path / "docs").mkdir()
    failure = (
        OSError("unattributed failure")
        if relative is None
        else FileNotFoundError(errno.ENOENT, "missing", str(tmp_path / relative))
    )

    def fail(_root: Path, **_kwargs: object) -> list[dict[str, str]]:
        raise failure

    monkeypatch.setattr("ethos.repository.registry.docs.health.build_docs_registry", fail)
    with pytest.raises(OSError, match=r"unattributed failure|missing") as observed:
        docs_registry_report(tmp_path)
    assert observed.value is failure


@pytest.mark.parametrize("content", ['schema = "wrong"\n', "schema = [\n", None])
def test_invalid_generated_owner_is_a_structured_gap_for_every_docs_consumer(
    tmp_path: Path, content: str | None
) -> None:
    """A broken producer declaration never becomes a traceback or authored-doc waiver."""
    write_active_doc(tmp_path, "ethos status --json")
    declaration = tmp_path / ".config/checks/ci-projection/policy.toml"
    declaration.parent.mkdir(parents=True)
    if content is None:
        declaration.mkdir()
    else:
        declaration.write_text(content)

    for consumer in (docs_registry_report, design_integrity_report, repository_semantic_closure):
        report = consumer(tmp_path)
        assert any("projection_declaration_" in gap for gap in report["required_gaps"]), consumer


@pytest.mark.parametrize(
    ("before", "after", "verdict"),
    [
        ("role: reference", 'role: "reference"', "pass"),
        ("state: canonical", "state: 'canonical'", "pass"),
        ("state: canonical", "state: archived\\nstate: canonical", "block"),
        ("relations: {}\\n---", "relations: {}", "block"),
        ("relations: {}", "relations: [broken", "block"),
        ("subject: ethos:example", "subject: [ethos:example]", "block"),
        ("relations: {}", "relations: not-a-mapping", "block"),
        (
            "subject: ethos:example\\nrole: reference\\nstate: canonical\\nrelations: {}",
            "[invalid]",
            "block",
        ),
        ("relations: {}", "relations:\\n  current_owner: missing.md", "block"),
        ("relations: {}", "relations:\\n  canonical_for: a descriptive scope", "pass"),
        ("Status: canonical.", "Status: superseded.", "block"),
        ("Status: canonical.", "Status: see front matter.", "pass"),
        ("Status: canonical.", "Status:", "block"),
        ("relations: {}", "relations:\\n  current_owner: a\\n  current_owner: b", "block"),
        (
            "relations: {}",
            "default: &default {canonical_for: scope}\\nrelations:\\n  <<: *default",
            "pass",
        ),
        ("relations: {}", "relations: {}\\nextra: !!python/object:builtins.object {}", "block"),
    ],
)
def test_metadata_public_report_preserves_validity_and_rejects_ambiguity(
    tmp_path: Path, before: str, after: str, verdict: str
) -> None:
    """Syntax, identity, relation resolution and visible state share one report."""
    write_active_doc(tmp_path, "ethos status --json")
    path = tmp_path / "docs/reference/example.md"
    before, after = before.replace("\\n", "\n"), after.replace("\\n", "\n")
    path.write_text(path.read_text().replace(before, after))
    report = docs_registry_report(tmp_path)
    assert report["verdict"] == verdict
    assert bool(report["required_gaps"]) == (verdict == "block")
    if any(gap.startswith("docs_metadata_invalid:") for gap in report["required_gaps"]):
        for consumer in (design_integrity_report, repository_semantic_closure):
            assert any(
                "docs_metadata_invalid:" in gap for gap in consumer(tmp_path)["required_gaps"]
            )
        if report["required_gaps"][0].endswith(":syntax"):
            assert not front_matter_ok(path)


def test_metadata_retains_structures_and_excludes_literal_guidance(tmp_path: Path) -> None:
    """Unknown input fields remain data; fenced labels do not guide a reader."""
    path = tmp_path / "docs/reference/example.md"
    write_active_doc(tmp_path, "ethos status --json")
    text = path.read_text().replace(
        "relations: {}", "relations:\n  current_owner: owner.md\nextra:\n  nested: [retained]"
    )
    (path.parent / "owner.md").write_text(
        documentation_fixture("ethos:owner", "reference", "canonical", "Owner")
    )
    (path.parent / "README.md").write_text(
        documentation_fixture("docs:reference", "index", "canonical", "Reference")
        + "\nStart with [Example](example.md).\n"
    )
    path.write_text(text)
    metadata = front_matter(path)
    assert metadata["relations"] == {"current_owner": "owner.md"}
    assert metadata["extra"] == {"nested": ["retained"]}
    assert docs_registry_report(tmp_path)["verdict"] == "pass"
    start, body = text.split("# Example", 1)
    fence = chr(96) * 4
    path.write_text(start + "# Example\n\n" + fence + "\n" + body + "\n" + fence + "\n")
    report = docs_registry_report(tmp_path)
    assert report["verdict"] == "block"
    assert report["missing_visible_sections"] == [
        "docs_visible_guidance_missing:docs/reference/example.md"
    ]


@pytest.mark.parametrize("role", ["reference", "tutorial", "evidence", "history", "ledger"])
def test_native_document_roles_keep_observations_and_rationale_non_authorizing(tmp_path, role):
    """Reader roles do not invent another decision grammar or progress ledger."""
    path = tmp_path / "docs/native/topic.md"
    path.parent.mkdir(parents=True)
    text = documentation_fixture("example:topic", role, "active", "Topic")
    if role in {"evidence", "history"}:
        text = text.split("# Topic", 1)[0] + "# Topic\n"
    path.write_text(
        text + "\n## Record\n\n| Field | Value |\n| --- | --- |\n"
        "| Decision ID | deliberately malformed |\n"
    )
    report = docs_registry_report(tmp_path)
    assert report["verdict"] == ("block" if role == "ledger" else "pass")
    assert report["invalid_role"] == (
        ["invalid_role:docs/native/topic.md:ledger"] if role == "ledger" else []
    )
    assert report["missing_visible_sections"] == []
    assert "decision_record_gaps" not in report


@pytest.mark.parametrize("closed", [False, True])
def test_native_shell_fences_flush_continuations_and_ignore_unrelated_commands(tmp_path, closed):
    """Closing and end-of-file boundaries preserve the same logical command."""
    fence = chr(96) * 3
    path = tmp_path / "commands.md"
    command = "ethos status" if closed else "uv run python -V"
    path.write_text(f"{fence}sh\n{command} " + "\\" + "\n" + (fence if closed else "  --verbose"))
    assert shell_commands(path) == [(2, command if closed else command + " --verbose")]
    assert ethos_command_tokens("uv run python -V") == []


@pytest.mark.parametrize("kind", ["file", "symlink", "directory"])
def test_json_navigation_uses_actual_safe_linked_child(tmp_path, kind):
    docs = tmp_path / "docs"
    docs.mkdir()
    child = docs / "report.json"
    if kind == "file":
        child.write_text('{"verdict": "pass"}\n')
    elif kind == "directory":
        child.mkdir()
    else:
        outside = tmp_path / "outside.json"
        outside.write_text("{}\n")
        child.symlink_to(outside)
    (docs / "README.md").write_text(
        documentation_fixture("sample:docs", "index", "canonical", "Docs")
        + "\nRead [Report](report.json).\n"
    )
    report = docs_health_report(tmp_path)
    expected = [] if kind == "file" else ["docs_readme_without_children:docs/README.md"]
    assert report["readme_disposition"] == expected


def test_a_readme_outside_docs_that_is_its_directory_s_only_file_is_a_dead_carrier(
    tmp_path: Path,
) -> None:
    """Every tracked README, not only those under docs/, must enter a directory with content."""
    for relative, text in (
        ("system/projections/README.md", "# Projections\n"),
        ("system/schemas/README.md", "# Schemas\n\n[Contract](contract.json)\n"),
        ("system/schemas/contract.json", "{}\n"),
    ):
        write_file(tmp_path / relative, text)
    tracked = ("system/projections/README.md", "system/schemas/README.md")

    report = docs_health_report(tmp_path, tracked_documents=tracked)

    assert report["readme_disposition"] == [
        "docs_readme_without_children:system/projections/README.md"
    ]


@pytest.mark.parametrize(
    ("attributes", "page", "bounded"),
    [
        (".gitattributes", "docs/vendored.md", False),
        (".git/info/attributes", "docs/vendored.md", True),
        (".gitattributes", "notes/vendored.md", True),
    ],
    ids=["committed-mark", "local-mark", "outside-docs"],
)
def test_only_a_committed_mark_lifts_the_ceiling_from_a_docs_page(
    tmp_path: Path, attributes: str, page: str, *, bounded: bool
) -> None:
    """The mark the authored selection reads lifts the ceiling, from a registered page only."""
    root = init_git_repo(tmp_path / "repo")
    write_file(root / attributes, f"{page} linguist-vendored\n")
    ceiling = load_repository_paradigm().parameter_defaults("size")["document_nonblank_lines"]
    text = documentation_fixture("sample:vendored", "reference", "canonical", "Vendored")
    write_file(root / page, padded_to(text, ceiling + 1))
    commit_fixture(root, "vendored page")
    # The page is over the ceiling, measured from the file, so the exempt case proves the mark.
    assert nonblank_lines((root / page).read_text(encoding="utf-8")) == ceiling + 1
    gaps = [f"docs_length_exceeded:{page}:{ceiling + 1}>{ceiling}"] if bounded else []
    status = audit_for_root(root, openspec={"verdict": "pass", "required_gaps": []})

    assert docs_registry_report(root)["required_gaps"] == gaps
    assert status["docs"]["required_gaps"] == gaps
