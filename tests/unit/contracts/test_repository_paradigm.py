"""Repository paradigm contract loading and declaration boundaries."""

import tomllib
from importlib import resources

import pytest
from pydantic import ValidationError
from pygments.lexers import get_lexer_by_name

from ethos.contracts.paradigm.declaration import BindingRole
from ethos.contracts.paradigm.declaration import RepositoryParadigm
from ethos.contracts.paradigm.declaration import StepRetention
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.paradigm.declaration import load_repository_paradigm

# A change to `[pipelines]`, or to one table under it, that the declaration refuses.
_PIPELINE_MUTATIONS: dict[str, tuple[str, dict[str, object]]] = {
    "pipelines-unknown-key": ("", {"waiver": "always"}),
    "retention-unknown-key": ("retention", {"waiver": "always"}),
    "retention-no-classes": ("retention", {"classes": []}),
    "proof-unknown-key": ("proof", {"waiver": "always"}),
    "proof-no-required": ("proof", {"required": []}),
    "proof-blank-invocation": ("proof", {"invocations": ["ethos prove", " "]}),
    "proof-spaced-invocation": ("proof", {"invocations": ["ethos  prove"]}),
    "proof-expanded-invocation": ("proof", {"invocations": ["$ETHOS prove"]}),
    "proof-redirected-invocation": ("proof", {"invocations": ["ethos > prove"]}),
    "proof-flagged-invocation": ("proof", {"invocations": ["ethos prove --full"]}),
    "proof-flag-unmarked": ("proof", {"accepted": ["--host", "json"]}),
    "proof-flag-valued": ("proof", {"required": ["--execute", "--full=true"]}),
}


def _packaged() -> dict[str, object]:
    source = resources.files("ethos.contracts.paradigm").joinpath("paradigm.toml")
    return tomllib.loads(source.read_text(encoding="utf-8"))


def test_packaged_paradigm_names_canonical_carriers() -> None:
    """The packaged contract resolves discovered root names to their canonical carrier."""
    paradigm = load_repository_paradigm()
    assert paradigm.id == "repository-paradigm"
    assert paradigm.canonical_carrier("pytest.ini") == ".config/checks/pytest/pytest.toml"
    assert paradigm.canonical_carrier("mise.toml") == ".config/mise/config.toml"
    assert paradigm.canonical_carrier("unrelated.txt") == ""
    assert paradigm.native_carrier("codespell.toml") == ".config/checks/codespell/codespell.toml"
    assert paradigm.native_carrier("policy.toml") == ""
    owners = paradigm.owner_directories()
    assert owners[".config/checks/gitleaks"] == (
        frozenset({"gitleaks.toml", "gitleaksignore"}),
        False,
    )
    assert owners[".config/checks/vale"][1] is True
    assert ".config/mise" not in owners
    assert {module.id for module in paradigm.module} == {"python", "node", "go"}
    assert paradigm.parameter_defaults("size") == {
        "code_effective_lines": 500,
        "document_nonblank_lines": 500,
        "index_nonblank_lines": 100,
    }
    assert {row.bound for row in paradigm.parameter if row.group == "size"} == {500, 1000}
    assert paradigm.parameter_defaults("timeout")["gate_seconds"] == 600
    assert paradigm.immutable_roots == ("openspec/changes/archive/",)
    assert paradigm.retained_roots == ("docs/archive/", "evidence/")
    assert paradigm.captured_roots == (*paradigm.immutable_roots, *paradigm.retained_roots)
    assert paradigm.documents.decision_record_name.startswith("^dr-")
    docs = paradigm.documents
    assert docs.role_homes == (
        "governance",
        "architecture",
        "reference",
        "guides",
        "decisions",
        "research",
        "plans",
    )
    assert docs.required == (
        "docs/README.md",
        "docs/reference/README.md",
        "docs/architecture/distribution.md",
        "docs/architecture/kernel-model.md",
        "docs/architecture/transition-plan.md",
        "docs/architecture/adoption-profiles.md",
        "docs/architecture/agent-projections.md",
        "docs/architecture/gate-runner.md",
        "docs/architecture/local-state.md",
        "docs/architecture/mcp-server.md",
        "docs/architecture/fleet-and-adopters.md",
        "docs/architecture/runner-and-mutation.md",
        "docs/architecture/schema-validation.md",
        "docs/architecture/provenance-and-attestation.md",
        "docs/architecture/learning-relations.md",
        "docs/governance/product-design-contract.md",
        "docs/governance/adoption-contract.md",
        "docs/governance/recovery-contract.md",
        "docs/governance/docs-registry.md",
        "docs/plans/terminal-governance-product-design.md",
    )
    assert docs.metadata_fields == ("subject", "role", "state", "relations")
    assert docs.decision_fields == ("decision_id", "decision_status", "date")
    assert docs.states == ("canonical", "archived")
    assert docs.departing_states == ("active", "planned", "experimental", "superseded")
    assert [(row.state, row.becomes) for row in docs.departing] == [
        ("active", "canonical"),
        ("planned", "canonical"),
        ("experimental", "canonical"),
        ("superseded", "archived"),
    ]
    assert {row.role for row in docs.reader} == {
        "product-meaning",
        "rules",
        "agent-method",
        "resources",
        "documentation",
        "writing",
        "adoption",
        "recovery",
        "release",
        "commands",
    }
    assert docs.roles == (
        "index",
        "explanation",
        "reference",
        "decision",
        "policy",
        "evidence",
        "history",
        "template",
        "plan",
        "research",
        "findings",
        "progress",
        "how-to",
        "tutorial",
    )
    assert docs.reserved_states == ("current", "future")
    owner = docs.design_owner
    assert owner.path == "docs/governance/product-design-contract.md"
    assert owner.required_anchors == (
        "semantic-kernel",
        "model-promotion",
        "invalid-state-taxonomy",
        "git-native-repository-substrate",
        "isomorphic-adopter-governance",
        "feedback-intent-preservation",
        "projection-homomorphism",
        "screen-surface",
        "cli-surface",
    )
    assert owner.projections == (
        "README.md",
        "docs/architecture/kernel-model.md",
        "docs/reference/glossary.md",
        "docs/reference/command-plane.md",
    )
    assert owner.projection_anchor == "semantic-kernel"
    assert owner.front_matter_exempt == "README.md"
    grammar = paradigm.commit.subject_pattern(("cli",))
    assert grammar.startswith("^(build|chore|ci|docs|feat|fix|perf|refactor|revert|style|test)")
    assert grammar.endswith(r"(\((cli)\))?!?: .+")
    assert paradigm.openspec.artifact_schema == "spec-driven"
    assert all(paradigm.openspec.rules.model_dump().values())
    retention = paradigm.pipelines.retention
    assert retention.record == ".config/ci/retained-steps.toml"
    assert retention.classes == ("official-installer", "operating-system-glue")
    assert retention.platforms == ("darwin", "linux")
    assert retention.leaving_platforms == ("windows",)
    proof = paradigm.pipelines.proof
    assert (proof.required, proof.accepted) == (("--execute", "--full"), ("--host", "--json"))


def test_a_retained_platform_is_never_also_a_leaving_one() -> None:
    """A platform that a retention record may still name is not reported as one that leaves."""
    declared = {
        "record": ".config/ci/retained-steps.toml",
        "classes": ["official-installer"],
        "platforms": ["darwin", "linux"],
    }
    assert StepRetention.model_validate(declared | {"leaving_platforms": ["windows"]})
    retained = "a leaving platform must not be a retained platform"
    with pytest.raises(ValidationError, match=retained):
        StepRetention.model_validate(declared | {"leaving_platforms": ["linux"]})


@pytest.mark.parametrize("role", ["profile", "release", "rules", "templates", "workspace"])
def test_every_binding_carrier_is_built_from_the_declaration(role: BindingRole) -> None:
    """One accessor joins the binding root and a role's file, as the paradigm declares them."""
    assert binding_path(role) == f".ethos/{role}.toml"
    assert (
        binding_path(role).removeprefix(".ethos/")
        in load_repository_paradigm().binding.files.values()
    )


@pytest.mark.parametrize(
    "mutation",
    [
        "unknown-key",
        "duplicate-root-name",
        "duplicate-module",
        "unadmitted-document",
        "agent-entry-unrequired",
        "scope",
        "duplicate-table",
        "tool-unknown-key",
        "size-not-positive",
        "bound-not-above-default",
        "duplicate-parameter",
        "openspec-unknown-artifact",
        "openspec-other-schema",
        "openspec-empty-rules",
        *_PIPELINE_MUTATIONS,
    ],
)
def test_paradigm_declaration_fails_closed(mutation: str) -> None:
    """Unknown keys, ambiguous identities and inconsistent documents never load."""
    payload = _packaged()
    tools = payload["tool"]
    modules = payload["module"]
    root = payload["root"]
    assert isinstance(tools, list)
    assert isinstance(modules, list)
    assert isinstance(root, dict)
    if mutation == "unknown-key":
        payload["exceptions"] = ["pytest.ini"]
    elif mutation == "duplicate-root-name":
        tools.append({"id": "copy", "carrier": ".config/copy", "root_names": ["pytest.ini"]})
    elif mutation == "duplicate-module":
        modules.append(dict(modules[0]))
    elif mutation == "unadmitted-document":
        root["required_documents"] = ["CLAUDE.md"]
    elif mutation == "agent-entry-unrequired":
        root["agent_entry_document"] = "CLAUDE.md"
    elif mutation == "scope":
        modules[0] = {**modules[0], "lock_scope": "optional"}
    elif mutation == "duplicate-table":
        tools.append(
            {"id": "copy", "carrier": ".config/checks/copy/copy.toml", "manifest_tables": ["ruff"]}
        )
    elif mutation in {"size-not-positive", "bound-not-above-default", "duplicate-parameter"}:
        rows = payload["parameter"]
        assert isinstance(rows, list)
        change = {"size-not-positive": {"default": 0}, "bound-not-above-default": {"bound": 500}}
        rows[0] = {**rows[0], **change.get(mutation, {"key": rows[1]["key"]})}
    elif mutation in _PIPELINE_MUTATIONS:
        pipelines = payload["pipelines"]
        assert isinstance(pipelines, dict)
        table, change = _PIPELINE_MUTATIONS[mutation]
        entry = pipelines[table] if table else pipelines
        assert isinstance(entry, dict)
        entry.update(change)
    elif mutation.startswith("openspec-"):
        openspec = payload["openspec"]
        assert isinstance(openspec, dict)
        payload["openspec"] = {
            "openspec-unknown-artifact": {
                **openspec,
                "rules": {**openspec["rules"], "review": ["Review it."]},
            },
            "openspec-other-schema": {**openspec, "artifact_schema": "custom"},
            "openspec-empty-rules": {**openspec, "rules": {**openspec["rules"], "tasks": []}},
        }[mutation]
    else:
        tools[0] = {**tools[0], "exceptions": ["mise.toml"]}
    with pytest.raises(ValidationError):
        RepositoryParadigm.model_validate(payload)


@pytest.mark.parametrize("mutation", ["duplicate-suffix", "lexer-mismatch", "uncompiled-form"])
def test_language_registry_fails_closed(mutation: str) -> None:
    """A suffix in two languages, an unused lexer, or a screen form that does not compile fails."""
    payload = _packaged()
    languages = payload["language"]
    assert isinstance(languages, list)
    if mutation == "duplicate-suffix":
        languages.append({**languages[1], "id": "copy"})
    elif mutation == "uncompiled-form":
        languages[0] = {**languages[0], "screen_stdout": ["("]}
    else:
        languages[0] = {**languages[0], "lexer": "go"}
    with pytest.raises(ValidationError):
        RepositoryParadigm.model_validate(payload)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("metadata_fields", ["subject", "role", "relations"]),
        ("reserved_states", ["archived"]),
        ("decision_fields", ["decision_id", "date"]),
        # The form reads the record's day, so a declaration without it would ask every record
        # for a date its own key order calls a stray key.
        ("decision_fields", ["decision_id", "decision_status"]),
        ("decision_fields", ["decision_id", "decision_status", "subject"]),
        # A repeat would name one field twice in the expected order that every record is read
        # against, so every record holding it reads as out of order and no page can satisfy it.
        ("decision_fields", ["decision_id", "decision_status", "date", "date"]),
    ],
)
def test_documents_declaration_keeps_its_interpreted_vocabulary(key: str, value: list[str]) -> None:
    """Dropping a field the readers read by name, or reserving a declared state, never loads."""
    payload = _packaged()
    documents = payload["documents"]
    assert isinstance(documents, dict)
    payload["documents"] = {**documents, key: value}
    with pytest.raises(ValidationError):
        RepositoryParadigm.model_validate(payload)


@pytest.mark.parametrize(
    "departing",
    [
        [{"state": "canonical", "becomes": "archived"}],
        [{"state": "current", "becomes": "canonical"}],
        [{"state": "active", "becomes": "retired"}],
        [{"state": "active", "becomes": "canonical"}, {"state": "active", "becomes": "archived"}],
    ],
    ids=["declared", "reserved", "unled-target", "named-twice"],
)
def test_a_departing_state_is_neither_declared_nor_reserved(
    departing: list[dict[str, str]],
) -> None:
    """A leaving state is named once, out of the other sets, and leads to a declared one."""
    payload = _packaged()
    documents = payload["documents"]
    assert isinstance(documents, dict)
    payload["documents"] = {**documents, "departing": departing}
    with pytest.raises(ValidationError):
        RepositoryParadigm.model_validate(payload)


_DECLARED = load_repository_paradigm().documents
_ROLE_HOMES = _DECLARED.role_homes


def test_the_packaged_paradigm_places_each_role_once() -> None:
    """Each declared role has one role home or is attached to the pages it serves."""
    docs = _DECLARED
    placed = {
        home: [role for role in docs.roles if docs.role_home.get(role) == home]
        for home in docs.role_homes
    }
    assert placed == {
        "governance": ["policy"],
        "architecture": ["explanation"],
        "reference": ["reference"],
        "guides": ["how-to", "tutorial"],
        "decisions": ["decision"],
        "research": ["evidence", "research", "findings"],
        "plans": ["plan", "progress"],
    }
    assert docs.attached_roles == ("index", "template", "history")


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("attached_roles", ["index", "template"]),
        ("attached_roles", ["index", "template", "history", "policy"]),
        ("attached_roles", ["index", "template", "history", "index"]),
        ("attached_roles", ["index", "template", "history", "appendix"]),
        ("role_home", {}),
        ("role_home", None),
        ("role_homes", [*_ROLE_HOMES[:-1]]),
        ("role_homes", [*_ROLE_HOMES, "archive"]),
        ("roles", [role for role in _DECLARED.roles if role != "tutorial"]),
    ],
    ids=[
        "unplaced",
        "placed-twice",
        "attached-twice",
        "attached-undeclared",
        "empty-table",
        "absent-table",
        "home-outside",
        "home-without-role",
        "home-of-undeclared-role",
    ],
)
def test_each_declared_role_has_one_place(key: str, value: object) -> None:
    """A misplaced role, a missing table, or a home outside the seven or with no role fails.

    `None` removes the key, so an absent table is refused like an empty one.
    """
    payload = _packaged()
    documents = payload["documents"]
    assert isinstance(documents, dict)
    changed = {**documents, key: value}
    if value is None:
        del changed[key]
    payload["documents"] = changed
    with pytest.raises(ValidationError, match="paradigm_role_place_invalid"):
        RepositoryParadigm.model_validate(payload)


@pytest.mark.parametrize(
    "reader",
    [
        [
            {"role": "rules", "path": "rules/README.md"},
            {"role": "rules", "path": "rules/agents.md"},
        ],
        [{"role": "", "path": "rules/README.md"}],
        [{"role": "rules", "path": ""}],
    ],
    ids=["duplicate-role", "empty-role", "empty-path"],
)
def test_each_reader_role_names_one_page(reader: list[dict[str, str]]) -> None:
    """A reader role or path is never empty, and one role reads one page."""
    payload = _packaged()
    documents = payload["documents"]
    assert isinstance(documents, dict)
    payload["documents"] = {**documents, "reader": reader}
    with pytest.raises(ValidationError):
        RepositoryParadigm.model_validate(payload)


@pytest.mark.parametrize(
    "commit",
    [{"types": ["fix", "fix"]}, {"types": []}, {"scope": "[a-z"}, {"breaking_marker": "!!"}],
    ids=["duplicate-type", "no-types", "uncompilable-scope", "marker-length"],
)
def test_commit_grammar_fails_closed(commit: dict[str, object]) -> None:
    """Duplicate or missing types, an uncompilable scope or a long marker never load."""
    payload = _packaged()
    payload["commit"] = {**payload["commit"], **commit}
    with pytest.raises(ValidationError):
        RepositoryParadigm.model_validate(payload)


def test_the_language_registry_owns_every_language_fact() -> None:
    """Each code language names a lexer the locked Pygments provides, or the Python measure."""
    paradigm = load_repository_paradigm()
    measures = {language.id: language.lexer or language.measure for language in paradigm.language}
    assert measures == {
        "python": "python-syntax",
        "go": "go",
        "rust": "rust",
        "javascript": "javascript",
        "jsx": "jsx",
        "typescript": "typescript",
        "tsx": "tsx",
        "css": "css",
        "scss": "scss",
        "html": "html",
        "shell": "bash",
        "powershell": "powershell",
        "batch": "batch",
        "sql": "sql",
    }
    assert all(
        get_lexer_by_name(language.lexer) for language in paradigm.language if language.lexer
    )
    assert set(paradigm.module_suffixes) == {".py", ".pyi", ".go", ".rs"}
    assert set(paradigm.script_suffixes) == {
        ".sh",
        ".bash",
        ".zsh",
        ".ps1",
        ".psm1",
        ".bat",
        ".cmd",
    }
    assert paradigm.language_of("src/lib.rs").id == "rust"
    assert paradigm.language_of("data/table.yaml") is None
