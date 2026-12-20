"""Load immutable repository profiles with strict roots and policy boundaries."""

import re
import tomllib
from collections.abc import Mapping
from pathlib import Path
from pathlib import PurePosixPath
from types import MappingProxyType
from typing import Annotated
from typing import Literal

from pydantic import AfterValidator
from pydantic import BaseModel
from pydantic import BeforeValidator
from pydantic import ConfigDict
from pydantic import Field
from pydantic import PlainSerializer
from pydantic import ValidationError
from pydantic import model_validator

from ethos.contracts.gates import Gate
from ethos.contracts.gates import GateProofSets
from ethos.contracts.gates import GateRegistryDeclaration
from ethos.contracts.openspec.models import OpenSpecPolicy
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.toml_layout import render_toml

DEFAULT_ROOTS = {
    "rules": "rules",
    "docs": "docs",
    "agent_skills": ".agents/skills",
}

PATH_VALUE_ERROR = "repository path must be relative POSIX without dot segments"
INVALID_PROFILE_ERROR = f"repository_profile_invalid:{binding_path('profile')}"


def _repository_path(value: str) -> str:
    path = PurePosixPath(value)
    if value in {"", "."} or value.startswith(("/", "./")) or "\\" in value or "\x00" in value:
        raise ValueError(PATH_VALUE_ERROR)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise ValueError(PATH_VALUE_ERROR)
    return value


NonEmpty = Annotated[str, Field(min_length=1)]
RepositoryPath = Annotated[str, AfterValidator(_repository_path)]
NonEmptyTuple = Annotated[
    tuple[NonEmpty, ...],
    BeforeValidator(lambda value: tuple(value) if isinstance(value, list) else value),
]
RepositoryPathTuple = Annotated[
    tuple[RepositoryPath, ...],
    BeforeValidator(lambda value: tuple(value) if isinstance(value, list) else value),
]


def _directory(value: str) -> str:
    if not value.endswith("/"):
        raise ValueError(PATH_VALUE_ERROR)
    return value


# A record root ends with `/`, as the paradigm's immutable roots do, so it holds whole segments.
RecordRoots = Annotated[
    tuple[Annotated[RepositoryPath, AfterValidator(_directory)], ...],
    BeforeValidator(lambda value: tuple(value) if isinstance(value, list) else value),
]
CodeCorrectnessMap = Annotated[
    Mapping[str, NonEmpty],
    AfterValidator(lambda value: MappingProxyType(dict(value))),
    PlainSerializer(dict, return_type=dict[str, object]),
]
GateTuple = Annotated[
    tuple[Gate, ...],
    BeforeValidator(lambda value: tuple(value) if isinstance(value, list) else value),
]


class _ProfileModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class RepositoryRoots(_ProfileModel):
    rules: RepositoryPath = DEFAULT_ROOTS["rules"]
    docs: RepositoryPath = DEFAULT_ROOTS["docs"]
    agent_skills: RepositoryPath = DEFAULT_ROOTS["agent_skills"]


SourceMember = Annotated[
    tuple[NonEmpty, RepositoryPath],
    BeforeValidator(lambda value: tuple(value) if isinstance(value, list) else value),
]
SourceMembers = Annotated[
    Mapping[RepositoryPath, SourceMember],
    BeforeValidator(lambda value: dict(value) if isinstance(value, Mapping) else value),
    AfterValidator(lambda value: MappingProxyType(dict(value))),
    PlainSerializer(dict, return_type=dict[str, object]),
]


_RECEIVED_ARCHIVE = re.compile(r"(?P<archive>[^#]+\.zip)#sha256:(?P<digest>[0-9a-f]{64})")


def received_archive(reference: str) -> tuple[str, str] | None:
    """Name the committed ZIP and pinned SHA-256 of a received-archive reference, if it is one."""
    match = _RECEIVED_ARCHIVE.fullmatch(reference)
    return (match["archive"], match["digest"]) if match else None


def _native_reference(kind: str, reference: str) -> bool:
    """Return whether a source reference has one supported native meaning for its kind."""
    archive = received_archive(reference) if kind == "upstream" else None
    owner, separator, package = reference.partition("#packages/")
    owner = archive[0] if archive else owner
    _repository_path(owner)
    if PurePosixPath(owner).as_posix() != owner:
        message = "source reference must use an exact repository path"
        raise ValueError(message)
    if kind == "generated":
        return not separator and "#" not in owner
    if archive is not None:
        return True
    if not (separator and owner.endswith(".json") and package.startswith("node_modules/")):
        return False
    _repository_path(package)
    return PurePosixPath(package).as_posix() == package and "#" not in package


class SourceContract(_ProfileModel):
    """Bind artifacts to a native producer, a locked upstream member or a received archive entry.

    This is an obligation declaration, not proof that the output is authentic.
    """

    kind: Literal["generated", "upstream"]
    input_refs: NonEmptyTuple
    members: SourceMembers
    integrity_gate: NonEmpty

    @model_validator(mode="after")
    def require_bounded_native_relations(self) -> SourceContract:
        """Preserve exact repository members and one meaning for each reference."""
        used = {reference for reference, _member in self.members.values()}
        if not self.members or used != set(self.input_refs) or len(used) != len(self.input_refs):
            message = "source contract must use each distinct input reference"
            raise ValueError(message)
        for reference in self.input_refs:
            if not _native_reference(self.kind, reference):
                message = "source reference has no supported native meaning"
                raise ValueError(message)
        for artifact, (reference, member) in self.members.items():
            valid = PurePosixPath(artifact).as_posix() == artifact
            if self.kind == "generated":
                valid &= member == artifact
            elif received_archive(reference) is None:
                valid &= member.startswith("package/")
            if not valid or PurePosixPath(member).as_posix() != member:
                message = "source member must preserve its exact native identity"
                raise ValueError(message)
        return self


SourceContracts = Annotated[
    tuple[SourceContract, ...],
    BeforeValidator(lambda value: tuple(value) if isinstance(value, list) else value),
]


class ProofPolicy(_ProfileModel):
    gate_registry: RepositoryPath | None = None
    code_correctness_gates: NonEmptyTuple = ()
    gates: GateTuple = ()
    code_correctness_map: CodeCorrectnessMap = Field(default_factory=dict)
    source_contracts: SourceContracts = ()

    @property
    def source_kinds(self) -> dict[str, Literal["generated", "upstream"]]:
        """Compile artifact classification from the one explicit source obligation."""
        return {
            path: contract.kind for contract in self.source_contracts for path in contract.members
        }

    @model_validator(mode="after")
    def require_one_gate_owner(self) -> ProofPolicy:
        """Reject a local registry and profile-native gates as parallel owners."""
        artifacts = [path for contract in self.source_contracts for path in contract.members]
        if len(artifacts) != len(set(artifacts)):
            message = "source artifact has parallel owners"
            raise ValueError(message)
        native = bool(self.code_correctness_gates or self.gates or self.code_correctness_map)
        if self.gate_registry and native:
            msg = "proof policy has parallel gate owners"
            raise ValueError(msg)
        if native:
            declaration = GateRegistryDeclaration(
                id="profile-native",
                proof_sets=GateProofSets(
                    default=self.code_correctness_gates,
                    full=self.code_correctness_gates,
                ),
                gates=self.gates,
            )
            closure = {gate.id for gate in declaration.proof_gates()}
            if not self.code_correctness_gates:
                msg = "profile-native proof policy must declare default roots"
                raise ValueError(msg)
            if self.code_correctness_map and (
                set(self.code_correctness_map) != {"behavior", "static-analysis"}
                or not set(self.code_correctness_map.values()) <= closure
            ):
                msg = "proof code axes must map required gates"
                raise ValueError(msg)
        return self


class VerificationAction(_ProfileModel):
    mode: Literal["disabled", "optional", "required"] = "disabled"


class VerificationActions(_ProfileModel):
    publish: VerificationAction | None = None


class IndependentVerificationPolicy(_ProfileModel):
    mode: Literal["disabled", "optional", "required"] = "disabled"
    actions: VerificationActions = Field(default_factory=VerificationActions)


class PeerIdentityPolicy(_ProfileModel):
    """Whether pushes refuse a protected peer's identity; adopters turn it on once clean."""

    mode: Literal["disabled", "required"] = "disabled"


class ScreenPolicy(_ProfileModel):
    """The modules that may write standard output or standard error; absent means none.

    An entry is an exact tracked path, or a directory root ending in `/` that covers the files
    below it. The paradigm reports writes outside this set as `screen-output` or
    `structured-logging`.
    """

    modules: RepositoryPathTuple = ()


class AdoptionBoundaryPolicy(_ProfileModel):
    binding_manifest: RepositoryPath = binding_path("profile")
    execution_config_root: RepositoryPath = ".config"
    forbidden_external_product_roots: RepositoryPathTuple = ()


class IdentifierSource(_ProfileModel):
    """Declare manifest keys whose values repeat identifiers that an upstream contract fixes.

    `manifests` is a glob over tracked paths. A key is a dotted path: `*` is every key of one
    table, and an array of tables or of strings is read by element. `values` reads a value
    whole, as dot-separated parts, or as a relative path whose segments and file stem each count.
    """

    manifests: RepositoryPath
    keys: NonEmptyTuple = Field(min_length=1)
    values: Literal["whole", "dotted", "path"] = "whole"


IdentifierSources = Annotated[
    tuple[IdentifierSource, ...],
    BeforeValidator(lambda value: tuple(value) if isinstance(value, list) else value),
]


class RepositoryProfileDeclaration(_ProfileModel):
    """The one typed repository binding shared by every profile reader."""

    profile_id: NonEmpty
    openspec: OpenSpecPolicy | None = None
    normative_sources: RepositoryPathTuple = ()
    record_roots: RecordRoots = ()
    identifier_sources: IdentifierSources = ()
    roots: RepositoryRoots = Field(default_factory=RepositoryRoots)
    proof: ProofPolicy = Field(default_factory=ProofPolicy)
    independent_verification: IndependentVerificationPolicy = Field(
        default_factory=IndependentVerificationPolicy
    )
    adoption_boundary: AdoptionBoundaryPolicy = Field(default_factory=AdoptionBoundaryPolicy)
    peer_identity: PeerIdentityPolicy = Field(default_factory=PeerIdentityPolicy)
    screen: ScreenPolicy = Field(default_factory=ScreenPolicy)


class RepositoryProfile(_ProfileModel):
    root: Path
    exists: bool
    source: str = ""
    declaration: RepositoryProfileDeclaration | None = None
    # Each validation problem as `<kind>:<key path>`; never a value the profile holds.
    problems: tuple[str, ...] = ()

    @property
    def state(self) -> Literal["missing", "valid", "invalid"]:
        return "valid" if self.declaration else "invalid" if self.exists else "missing"


def render_repository_profile(declaration: RepositoryProfileDeclaration) -> str:
    """Serialize the minimal bootstrap in the shipped TOML layout."""
    return render_toml(declaration.model_dump(mode="json", exclude_defaults=True))


def repository_profile_from_text(root: Path, *, exists: bool, text: str) -> RepositoryProfile:
    """Parse one already-observed repository profile material."""
    repo = root.resolve()
    declaration, problems = None, ()
    if exists:
        try:
            declaration = RepositoryProfileDeclaration.model_validate(tomllib.loads(text))
        except tomllib.TOMLDecodeError:
            problems = ("toml_invalid",)
        except ValidationError as error:
            problems = tuple(
                dict.fromkeys(
                    f"{item['type']}:{'.'.join(map(str, item['loc']))}"
                    for item in error.errors(
                        include_url=False, include_input=False, include_context=False
                    )
                )
            )
    return RepositoryProfile(
        root=repo,
        exists=exists,
        source=binding_path("profile") if exists else "",
        declaration=declaration,
        problems=problems,
    )


def load_repository_profile(root: Path) -> RepositoryProfile:
    """Load and parse the worktree repository profile."""
    repo = root.resolve()
    path = repo / binding_path("profile")
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(repo)
        exists, text = True, resolved.read_text(encoding="utf-8") if resolved.is_file() else ""
    except FileNotFoundError:
        exists, text = path.is_symlink(), ""
    except OSError, RuntimeError, UnicodeDecodeError, ValueError:
        exists, text = path.exists() or path.is_symlink(), ""
    return repository_profile_from_text(repo, exists=exists, text=text)


def effective_record_roots(profile: RepositoryProfile) -> tuple[str, ...]:
    """Return the one record set: the paradigm's immutable roots and one profile's record roots.

    Declaring a root adds no immutability. Redaction, the marker verifier, the source budget and
    the format repair read this set and no other. The profile may be the working tree's or one
    read at a commit, so a verifier of a range reads the roots that each revision declares.
    """
    if profile.state == "invalid":
        message = "repository_profile_invalid"
        raise ValueError(message)
    declared = profile.declaration.record_roots if profile.declaration is not None else ()
    return tuple(dict.fromkeys((*load_repository_paradigm().immutable_roots, *declared)))


def profile_root(root: Path, key: str) -> Path:
    profile = load_repository_profile(root)
    if profile.state == "invalid":
        raise ValueError(INVALID_PROFILE_ERROR)
    roots = profile.declaration.roots if profile.declaration else RepositoryRoots()
    return profile.root / getattr(roots, key)


def profile_required_gaps(profile: RepositoryProfile) -> tuple[str, ...]:
    return (INVALID_PROFILE_ERROR,) if profile.state == "invalid" else ()
