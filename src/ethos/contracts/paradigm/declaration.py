"""Repository paradigm contract.

The contract is repository-neutral. It names the protocol carriers that every
governed repository shares and the ecosystem modules that apply exactly when
their manifest is tracked, without encoding one repository or its product layout.
"""

import posixpath
import re
import tomllib
from functools import lru_cache
from importlib import resources
from typing import Annotated
from typing import Literal
from typing import Self
from typing import get_args

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field
from pydantic import model_validator

from ethos.contracts.value import FrozenMapping
from ethos.contracts.value import FrozenTuple

_DECLARATION = ConfigDict(frozen=True, strict=True, extra="forbid")
# A plain word: ASCII letters, digits and `_./=-`, which no shell reads as syntax.
_PLAIN_CHARACTER = "A-Za-z0-9_./="
PLAIN_WORD = rf"[{_PLAIN_CHARACTER}-]+"
# A command-line flag; and an invocation, plain words split by one space of which none is a flag:
# what a CI job's proof command is read as.
_FLAG = r"^--[a-z][a-z-]*$"
_INVOKED = rf"-?[{_PLAIN_CHARACTER}][{_PLAIN_CHARACTER}-]*"
_WORDS = rf"^{_INVOKED}(?: {_INVOKED})*$"
# The docs readers read these metadata fields by name; a declaration may add fields, not drop them.
_INTERPRETED_METADATA = frozenset({"subject", "role", "state", "relations"})
_INTERPRETED_DECISION = frozenset({"decision_id", "decision_status", "date"})
type BindingRole = Literal["profile", "release", "rules", "templates", "workspace"]


class RootCatalog(BaseModel):
    """Protocol entries a governed repository may track at its root."""

    model_config = _DECLARATION

    entry_documents: FrozenTuple[str]
    required_documents: FrozenTuple[str]
    # The one paragraph every governed entry opens with; a repository derives it, never composes it.
    agents_entry: str = Field(min_length=1)
    # The entry document that carries the paragraph; a reader takes its name from here.
    agent_entry_document: str = Field(min_length=1)
    protocol_files: FrozenTuple[str]
    forge_entries: FrozenTuple[str]
    governance_roots: FrozenTuple[str]

    @model_validator(mode="after")
    def require_admitted_documents(self) -> Self:
        """Keep every required document inside the admitted entry documents."""
        if not set(self.required_documents) <= set(self.entry_documents):
            message = "required paradigm documents must be admitted entry documents"
            raise ValueError(message)
        if self.agent_entry_document not in self.required_documents:
            message = "the agent entry document must be a required paradigm document"
            raise ValueError(message)
        return self


class BindingFileSet(BaseModel):
    """The ETHOS-defined files a repository binding may track, keyed by role."""

    model_config = _DECLARATION

    root: str
    files: FrozenMapping[str]
    workspace_tables: FrozenTuple[str]
    rules_tables: FrozenTuple[str]

    @model_validator(mode="after")
    def require_every_role(self) -> Self:
        """Declare exactly one file for each binding role."""
        if set(self.files) != set(get_args(BindingRole.__value__)):
            message = "binding files must name exactly the binding roles"
            raise ValueError(message)
        return self

    def path(self, role: BindingRole) -> str:
        """Return the repository-relative path of one role's binding file."""
        return f"{self.root}/{self.files[role]}"


class BranchNames(BaseModel):
    """The branch role names the paradigm fixes for every governed repository."""

    model_config = _DECLARATION

    release: str = Field(min_length=1)
    accepted: str = Field(min_length=1)
    candidate: str = Field(min_length=1)
    work_prefix: str = Field(min_length=1)
    proposal_prefix: str = Field(min_length=1)


class EditorDefaults(BaseModel):
    """EditorConfig values every governed repository selects for all files."""

    model_config = _DECLARATION

    charset: str
    end_of_line: str
    insert_final_newline: str


class TextNormalization(BaseModel):
    """Declarations that select UTF-8, LF line endings and a final newline."""

    model_config = _DECLARATION

    gitattributes: str
    editorconfig: EditorDefaults


class LicenseConventions(BaseModel):
    """The license grant carrier and its public entry."""

    model_config = _DECLARATION

    carrier: str
    entry: str


class ConfigurationPlane(BaseModel):
    """The configuration root, its owner groups, toolchain planes and direct files."""

    model_config = _DECLARATION

    root: str
    owner_groups: FrozenTuple[str]
    planes: FrozenTuple[str]
    files: FrozenTuple[str]
    policy: str


class FormatterBinding(BaseModel):
    """The formatter one carrier class uses and the settings its binding declares."""

    model_config = _DECLARATION

    tool: str
    suffixes: FrozenTuple[str]
    settings: FrozenMapping[str | int | bool]
    # Keys the carrier must set to a value of its own; each maps to the value a repair writes.
    declared: FrozenMapping[str | int | bool] = Field(default_factory=dict)


class ReleaseConventions(BaseModel):
    """The version source, tag pattern, changelog and remote naming of a releasing repository."""

    model_config = _DECLARATION

    clone_remote: str = Field(min_length=1)
    version_file: str
    tag_pattern: str
    changelog: str
    changelog_heading: str
    # The one preamble sentence a governed changelog carries: both conventions named, both links
    # unversioned. A repository derives it; it does not compose its own.
    changelog_preamble: str = Field(min_length=1)


class Parameter(BaseModel):
    """One tunable value: its default, unit and the bound a repository's own value stays within.

    A floor row only rises: a higher value within the bound applies without a reason, and a lower
    one is refused, since lowering a floor loosens what it protects. Only a floor row may start at
    0, which is no floor; every other default is positive.
    """

    model_config = _DECLARATION

    group: str = Field(pattern=r"^[a-z]+$")
    key: str = Field(pattern=r"^[a-z][a-z_]*[a-z]$")
    default: int = Field(ge=0)
    unit: Literal["lines", "seconds", "bytes", "levels", "files"]
    bound: int = Field(gt=0)
    floor: bool = False
    retired: FrozenTuple[str] = ()

    @model_validator(mode="after")
    def require_room_above_default(self) -> Self:
        """Reject a bound that leaves a repository no higher value, and a 0 that is no floor."""
        if self.default == 0 and not self.floor:
            message = f"parameter {self.group}.{self.key} starts at 0 only as a floor"
            raise ValueError(message)
        if self.bound <= self.default:
            message = f"parameter {self.group}.{self.key} needs a bound above its default"
            raise ValueError(message)
        return self


class Language(BaseModel):
    """One code language: its suffixes, its measure and the names and scripts it fixes."""

    model_config = _DECLARATION

    id: str
    suffixes: FrozenTuple[str] = Field(min_length=1)
    measure: Literal["python-syntax", "lexer"]
    lexer: str = ""
    module_names: bool = False
    script: bool = False
    # The language's own test convention, as file-name patterns, and the assertions that deny a
    # value, each with one `{string}` where the denied literal stands.
    tests: FrozenTuple[str] = ()
    negations: FrozenTuple[str] = ()
    # The forms that write standard output, write standard error and print compact JSON on
    # standard output; matched after comments and string literals are blanked.
    screen_stdout: FrozenTuple[str] = ()
    screen_stderr: FrozenTuple[str] = ()
    compact_json: FrozenTuple[str] = ()

    @model_validator(mode="after")
    def require_well_formed(self) -> Self:
        """Name a lexer exactly when the language is measured by one; let each form compile.

        A negation holds one `{string}` for the denied literal, and only a language with a test
        convention declares one. A screen form is one compiling regular expression.
        """
        lexer = (self.measure == "lexer") == bool(self.lexer)
        negations = all(
            self.tests and form.count("{string}") == 1 and negation_pattern(form) is not None
            for form in self.negations
        )
        screen = (self.screen_stdout, self.screen_stderr, self.compact_json)
        forms = all(_compiles(form) for group in screen for form in group)
        if not (lexer and negations and forms):
            message = f"language {self.id}: a lexer measure names its lexer, each negation of"
            message += " a language with tests holds one compiling {string}, and each screen"
            message += " form compiles"
            raise ValueError(message)
        return self


# One denied value: quoted literals joined by `+`, each with Python's valid prefixes. An f-string
# is left out, since its value is built at run time; so is a literal with an escape.
_PREFIX = r"""(?:[rR][bB]?|[bB][rR]?|[uU])?"""
_LITERAL = _PREFIX + r"""(?:"[^"\n\\]*"|'[^'\n\\]*')"""
STRING_LITERAL = rf"""(?P<string>{_LITERAL}(?:\s*\+\s*{_LITERAL})*)"""
_LITERAL_PART = re.compile(_PREFIX + r"""(?:"([^"\n\\]*)"|'([^'\n\\]*)')""")


def _compiles(form: str) -> bool:
    """Whether one declared screen form is a regular expression."""
    try:
        re.compile(form)
    except re.error:
        return False
    return True


def negation_pattern(form: str) -> re.Pattern[str] | None:
    """Compile one declared negation, its `{string}` standing for the denied literal."""
    try:
        return re.compile(form.replace("{string}", STRING_LITERAL))
    except re.error:
        return None


def literal_value(text: str) -> str:
    """Return the value that a matched denied literal spells, its parts joined."""
    return "".join(double or single for double, single in _LITERAL_PART.findall(text))


class DesignOwner(BaseModel):
    """The design contract, the anchors it owns, and the projections that link to it."""

    model_config = _DECLARATION

    path: str
    required_anchors: FrozenTuple[str] = Field(min_length=1)
    projections: FrozenTuple[str] = Field(min_length=1)
    projection_anchor: str
    # The one projection that carries no front matter, named rather than assumed.
    front_matter_exempt: str

    @model_validator(mode="after")
    def require_owned_projection_anchor(self) -> Self:
        """Keep the anchor every projection links to among the anchors the owner holds."""
        if self.projection_anchor not in self.required_anchors:
            message = "the projection anchor must be one of the design owner's required anchors"
            raise ValueError(message)
        if self.front_matter_exempt not in self.projections:
            message = "the front-matter-exempt projection must be one of the projections"
            raise ValueError(message)
        return self


class ReaderRole(BaseModel):
    """One reader role and the whole page it reads."""

    model_config = _DECLARATION

    role: str = Field(min_length=1)
    path: str = Field(min_length=1)


class DepartingState(BaseModel):
    """One state leaving a page, with the lifecycle state its page takes on."""

    model_config = _DECLARATION

    state: str = Field(min_length=1)
    becomes: str = Field(min_length=1)


class DecisionStatus(BaseModel):
    """One status a decision record may carry, with what it obliges the record to hold."""

    model_config = _DECLARATION

    # A record in force holds the five sections; one that no longer governs keeps what it has.
    in_force: bool
    # The relation key the record must name, such as its successor.
    requires: str | None = Field(default=None, min_length=1)


class DocumentConventions(BaseModel):
    """Documentation vocabulary and requirements for the governed fleet."""

    model_config = _DECLARATION

    decision_record_name: str
    role_homes: FrozenTuple[str] = Field(min_length=1)
    # The home of each role that has one; an attached role lives with the pages it serves.
    role_home: FrozenMapping[str] = Field(default_factory=dict)
    attached_roles: FrozenTuple[str] = ()
    required: FrozenTuple[str]
    metadata_fields: FrozenTuple[str] = Field(min_length=1)
    # A decision record's fields beside the metadata fields, written before `relations`.
    decision_fields: FrozenTuple[str] = Field(min_length=1)
    states: FrozenTuple[str] = Field(min_length=1)
    # States that still enter a page while they are reported; each names the lifecycle state its
    # page takes on, so a repair carries the page to the right one. Empty once they are removed.
    departing: FrozenTuple[DepartingState] = ()
    # Keyed by the status's name, so the table itself names each one once.
    decision_status: FrozenMapping[DecisionStatus] = Field(min_length=1)
    roles: FrozenTuple[str] = Field(min_length=1)
    # Values the state model reserves; a page may not declare one even where a taxonomy allows it.
    reserved_states: FrozenTuple[str]
    # Each reader role with its whole page; the agent guidance is generated from these rows.
    reader: FrozenTuple[ReaderRole] = ()
    design_owner: DesignOwner

    @model_validator(mode="after")
    def require_owner_among_required(self) -> Self:
        """Keep the design owner among the documents a repository is required to hold."""
        if self.design_owner.path not in self.required:
            message = "the design owner must be a required document"
            raise ValueError(message)
        return self

    @model_validator(mode="after")
    def require_interpreted_vocabulary(self) -> Self:
        """Keep the fields the docs readers interpret by name, and reserved states out of states."""
        if _INTERPRETED_METADATA.difference(self.metadata_fields):
            message = "the metadata fields must keep subject, role, state and relations"
            raise ValueError(message)
        if (
            _INTERPRETED_DECISION.difference(self.decision_fields)
            or len(set(self.decision_fields)) != len(self.decision_fields)
            or set(self.decision_fields) & set(self.metadata_fields)
        ):
            message = (
                "the decision fields name decision_id, decision_status and date once each, "
                "apart from metadata"
            )
            raise ValueError(message)
        if set(self.reserved_states) & set(self.states):
            message = "a reserved state cannot be a declared state"
            raise ValueError(message)
        return self

    @model_validator(mode="after")
    def require_departing_vocabulary(self) -> Self:
        """Keep each departing value distinct, out of the other sets, and successor to a state."""
        states = self.departing_states
        if (
            len(set(states)) != len(states)
            or set(states) & (set(self.states) | set(self.reserved_states))
            or any(row.becomes not in self.states for row in self.departing)
        ):
            message = "a departing state is named once, outside the declared and reserved states"
            raise ValueError(message)
        return self

    @property
    def departing_states(self) -> tuple[str, ...]:
        """Return the states that leave a page while they are reported."""
        return tuple(row.state for row in self.departing)

    def departing_target(self, state: str) -> str | None:
        """Return the lifecycle state a departing value's page takes on, else None."""
        return next((row.becomes for row in self.departing if row.state == state), None)

    @model_validator(mode="after")
    def require_one_place_per_role(self) -> Self:
        """Place each declared role once, in a role home or attached, and give each home a role."""
        homed, attached = set(self.role_home), set(self.attached_roles)
        if (
            homed & attached
            or homed | attached != set(self.roles)
            or len(attached) != len(self.attached_roles)
            or set(self.role_home.values()) != set(self.role_homes)
        ):
            message = "paradigm_role_place_invalid"
            raise ValueError(message)
        return self

    @model_validator(mode="after")
    def require_one_page_per_reader(self) -> Self:
        """Give each reader role exactly one page."""
        if len({row.role for row in self.reader}) != len(self.reader):
            message = "each reader role names one page"
            raise ValueError(message)
        return self


class NameConventions(BaseModel):
    """The names an ecosystem or tool fixes, outside the shared kebab-case grammar."""

    model_config = _DECLARATION

    tool_basenames: FrozenTuple[str]


class ForgePipelines(BaseModel):
    """The pipeline files one Forge reads, as directory-bound basename patterns."""

    model_config = _DECLARATION

    id: str
    files: FrozenTuple[str] = Field(min_length=1)


class StepRetention(BaseModel):
    """Where a repository records the CI steps it keeps as shell programs, and what they may be."""

    model_config = _DECLARATION

    record: str
    classes: FrozenTuple[str] = Field(min_length=1)
    platforms: FrozenTuple[str] = Field(min_length=1)
    leaving_platforms: FrozenTuple[str] = ()

    @model_validator(mode="after")
    def require_leaving_outside_platforms(self) -> Self:
        """Never report a platform that the paradigm still names as one to remove."""
        if set(self.platforms) & set(self.leaving_platforms):
            message = "a leaving platform must not be a retained platform"
            raise ValueError(message)
        return self


class PipelineProof(BaseModel):
    """The command a CI job runs as ETHOS's full proof.

    One of the invocations, then every required flag and no argument but an accepted flag; a
    redirection and its target are no argument. An invocation is plain words split by one space,
    and none of them is a flag.
    """

    model_config = _DECLARATION

    invocations: FrozenTuple[Annotated[str, Field(pattern=_WORDS)]] = Field(min_length=1)
    required: FrozenTuple[Annotated[str, Field(pattern=_FLAG)]] = Field(min_length=1)
    accepted: FrozenTuple[Annotated[str, Field(pattern=_FLAG)]] = ()


class PipelineModel(BaseModel):
    """How a repository's CI is read.

    Where a repository that runs CI on several Forges keeps its one pipeline model, which shell
    steps a job may retain, and which step runs ETHOS's full proof.
    """

    model_config = _DECLARATION

    model_root: str
    model_suffix: str
    forge: FrozenTuple[ForgePipelines] = Field(min_length=2)
    retention: StepRetention
    proof: PipelineProof


class CommitGrammar(BaseModel):
    """The commit subject grammar and signature every governed repository shares."""

    model_config = _DECLARATION

    types: FrozenTuple[str]
    scope: str
    breaking_marker: str = Field(min_length=1, max_length=1)
    signature: Literal["ssh"]

    @model_validator(mode="after")
    def require_compilable_grammar(self) -> Self:
        """Reject duplicate types and a grammar that does not compile."""
        if not self.types or len(set(self.types)) != len(self.types):
            message = "commit grammar types must be unique and non-empty"
            raise ValueError(message)
        try:
            re.compile(self.subject_pattern())
        except re.error as error:
            message = f"commit grammar does not compile: {error}"
            raise ValueError(message) from error
        return self

    def subject_pattern(self, scopes: tuple[str, ...] = ()) -> str:
        """Compile the subject grammar, restricting scopes to a declared list when present."""
        scope = "|".join(re.escape(name) for name in scopes) if scopes else self.scope
        types = "|".join(self.types)
        return rf"^({types})(\(({scope})\))?{re.escape(self.breaking_marker)}?: .+"


class OpenSpecRules(BaseModel):
    """The common rules that begin each artifact's rules in every OpenSpec configuration."""

    model_config = _DECLARATION

    proposal: FrozenTuple[str] = Field(min_length=1)
    specs: FrozenTuple[str] = Field(min_length=1)
    design: FrozenTuple[str] = Field(min_length=1)
    tasks: FrozenTuple[str] = Field(min_length=1)


class OpenSpecConventions(BaseModel):
    """The selected artifact schema, the common artifact rules and the one Change-local record.

    The record is the file that ETHOS reads in a Change's directory beside its official artifacts.
    """

    model_config = _DECLARATION

    artifact_schema: Literal["spec-driven"]
    change_record: str = Field(pattern=r"^[a-z0-9-]+\.toml$")
    rules: OpenSpecRules


class ToolchainConventions(BaseModel):
    """The common verbs that the toolchain owner exposes as tasks, and the default release age."""

    model_config = _DECLARATION

    verbs: FrozenTuple[str] = Field(min_length=1)
    release_age_hours: int = Field(gt=0)


class ScriptGenerator(BaseModel):
    """One official generator whose recorded output a repository may track."""

    model_config = _DECLARATION

    id: str
    command: str
    record: str


class ScriptConventions(BaseModel):
    """How a tracked script is recognized and the generators that may produce one."""

    model_config = _DECLARATION

    interpreters: FrozenTuple[str] = Field(min_length=1)
    generator: FrozenTuple[ScriptGenerator]


class EcosystemModule(BaseModel):
    """One ecosystem module, applied exactly when its manifest is tracked at the root."""

    model_config = _DECLARATION

    id: Literal["python", "node", "go"]
    manifest: str
    lock: str
    lock_scope: Literal["manifest", "dependencies"]
    runner_entries: FrozenTuple[str] = ()
    # The dotted manifest key that states the language's lower bound as one >= clause.
    version_key: str = ""


class ToolCarrier(BaseModel):
    """One tool's canonical carrier, the names it discovers and where it embeds policy."""

    model_config = _DECLARATION

    id: str
    carrier: str
    root_names: FrozenTuple[str] = ()
    manifest_tables: FrozenTuple[str] = ()
    package_keys: FrozenTuple[str] = ()
    nested: bool = False


class RepositoryParadigm(BaseModel):
    """Executable repository paradigm declaration."""

    model_config = _DECLARATION

    id: Literal["repository-paradigm"]
    source_refs: FrozenTuple[str]
    root: RootCatalog
    binding: BindingFileSet
    branch: BranchNames
    normalization: TextNormalization
    license: LicenseConventions
    configuration: ConfigurationPlane
    immutable_roots: FrozenTuple[str]
    retained_roots: FrozenTuple[str]
    reporting: FrozenTuple[str] = ()
    private_address: str
    formatter: FrozenTuple[FormatterBinding]
    release: ReleaseConventions
    parameter: FrozenTuple[Parameter] = Field(min_length=1)
    language: FrozenTuple[Language] = Field(min_length=1)
    documents: DocumentConventions
    names: NameConventions
    pipelines: PipelineModel
    commit: CommitGrammar
    openspec: OpenSpecConventions
    toolchain: ToolchainConventions
    scripts: ScriptConventions
    module: FrozenTuple[EcosystemModule]
    tool: FrozenTuple[ToolCarrier]

    @model_validator(mode="after")
    def require_unique_identities(self) -> Self:
        """Reject duplicate identities and suffixes and ambiguous root names."""
        groups = (
            [module.id for module in self.module],
            [language.id for language in self.language],
            [suffix for language in self.language for suffix in language.suffixes],
            [formatter.tool for formatter in self.formatter],
            [suffix for formatter in self.formatter for suffix in formatter.suffixes],
            [tool.id for tool in self.tool],
            [name for tool in self.tool for name in tool.root_names],
            [table for tool in self.tool for table in tool.manifest_tables],
            [key for tool in self.tool for key in tool.package_keys],
            [(row.group, key) for row in self.parameter for key in (row.key, *row.retired)],
        )
        if any(len(set(group)) != len(group) for group in groups):
            message = "repository paradigm identities must be unique"
            raise ValueError(message)
        return self

    @model_validator(mode="after")
    def require_compilable_private_address(self) -> Self:
        """Reject a private-address pattern that does not compile."""
        try:
            re.compile(self.private_address)
        except re.error as error:
            message = f"private address pattern does not compile: {error}"
            raise ValueError(message) from error
        return self

    def armed(self, obligation: str) -> bool:
        """Return whether an obligation's gap blocks; a reporting one is named and does not."""
        return obligation not in self.reporting

    def names_private_address(self, text: str) -> bool:
        """Return whether text names a private-class network address."""
        return re.search(self.private_address, text) is not None

    @property
    def captured_roots(self) -> tuple[str, ...]:
        """Return the immutable and the retained roots, whose bytes are never authored input."""
        return (*self.immutable_roots, *self.retained_roots)

    @property
    def module_suffixes(self) -> tuple[str, ...]:
        """Return the suffixes of the languages whose toolchain fixes module names."""
        languages = (language for language in self.language if language.module_names)
        return tuple(suffix for language in languages for suffix in language.suffixes)

    @property
    def script_suffixes(self) -> tuple[str, ...]:
        """Return the suffixes of the languages whose files are scripts."""
        languages = (language for language in self.language if language.script)
        return tuple(suffix for language in languages for suffix in language.suffixes)

    def language_of(self, path: str) -> Language | None:
        """Return the code language whose suffix ends the path, if one does."""
        return next((item for item in self.language if path.endswith(item.suffixes)), None)

    def parameter_defaults(self, group: str) -> dict[str, int]:
        """Return each declared key of one parameter group with its default."""
        return {row.key: row.default for row in self.parameter if row.group == group}

    def parameter_row(self, group: str, key: str) -> Parameter:
        """Return one declared parameter."""
        return next(row for row in self.parameter if (row.group, row.key) == (group, key))

    def canonical_carrier(self, root_name: str) -> str:
        """Return the canonical carrier of a root name that a catalogued tool discovers."""
        return next((tool.carrier for tool in self.tool if root_name in tool.root_names), "")

    def native_carrier(self, basename: str) -> str:
        """Return the canonical carrier of a tool-native file name, or an empty string."""
        if basename == self.configuration.policy:
            return ""
        return next(
            (
                tool.carrier
                for tool in self.tool
                if basename in tool.root_names or basename == posixpath.basename(tool.carrier)
            ),
            "",
        )

    def owner_directories(self) -> dict[str, tuple[frozenset[str], bool]]:
        """Map each tool owner directory to its admitted file names and nested-tree support."""
        prefixes = tuple(
            f"{self.configuration.root}/{group}/" for group in self.configuration.owner_groups
        )
        owners: dict[str, tuple[frozenset[str], bool]] = {}
        for tool in self.tool:
            directory, name = posixpath.split(tool.carrier)
            if not directory.startswith(prefixes) or directory.count("/") != 2:
                continue
            names, nested = owners.get(directory, (frozenset(), False))
            owners[directory] = (names | {name}, nested or tool.nested)
        return owners


@lru_cache(maxsize=1)
def load_repository_paradigm() -> RepositoryParadigm:
    """Load the paradigm from the same package as its interpreting code."""
    source = resources.files(__package__).joinpath("paradigm.toml")
    payload = tomllib.loads(source.read_text(encoding="utf-8"))
    return RepositoryParadigm.model_validate(payload)


def binding_path(role: BindingRole) -> str:
    """Return the path of one binding carrier as the paradigm declares it."""
    return load_repository_paradigm().binding.path(role)
