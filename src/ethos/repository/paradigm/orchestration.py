"""Native orchestration of the repository paradigm.

Gates and CI steps run native tool commands or toolchain-owner tasks. A gate or step
that runs a tracked repository script is shell orchestration; a step, or a gate's
shell interpreter argument, that holds a shell program instead of one command is
inline shell. One command may continue its arguments over several lines, redirect its
output and quote any text; a Forge expression is resolved before the shell runs.

A CI step may keep a shell program only as an official installer or operating-system
glue that the retention record names by Forge file, job and the SHA-256 of its parsed
text. Each job a record lists must still carry that text; review, not the paradigm,
judges whether the record's evidence shows the glue is necessary.
"""

import posixpath
import re
import tomllib
from typing import TYPE_CHECKING
from typing import NamedTuple

import yaml

from ethos.contracts.digest import text_sha256
from ethos.contracts.gates import GateRegistryDeclaration
from ethos.contracts.paradigm.declaration import PLAIN_WORD
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.paradigm.pipelines import forge_pipeline_files
from ethos.repository.paradigm.scripts import is_script
from ethos.repository.policy.projections import COMMON_MODEL
from ethos.repository.profile import load_repository_profile

if TYPE_CHECKING:
    from collections.abc import Iterable
    from collections.abc import Iterator
    from collections.abc import Mapping
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import PipelineProof
    from ethos.contracts.paradigm.declaration import RepositoryParadigm
    from ethos.contracts.paradigm.declaration import StepRetention

_CONTROL_WORDS = frozenset({"case", "for", "if", "select", "until", "while"})
_SHELLS = frozenset({"bash", "cmd", "dash", "ksh", "powershell", "pwsh", "sh", "zsh"})
_SHELL_PROGRAM_FLAGS = frozenset({"-c", "-Command", "/c", "/C"})
_GITLAB_STEPS = ("before_script", "script", "after_script")
_RECORD_FIELDS = (
    "file",
    "jobs",
    "sha256",
    "class",
    "owner",
    "reason",
    "platforms",
    "evidence",
)
_DIGEST = re.compile(r"[0-9a-f]{64}")
# A word that redirects a command's input or output, and the target it holds; one that holds none
# takes the next word as its target. The shell passes the words after it on as arguments. `&>` is
# none: bash reads it as a redirection of both streams, sh as running the command in the background.
_REDIRECT = re.compile(r"\d*(?:>>|>&|<<<|<&|<>|>|<)(.*)")
# A Forge expression that closes on its own line, which GitHub resolves before the shell runs. One
# left open, or closed on a later line, is text.
_EXPRESSION = re.compile(r"\$\{\{[^\n]*?\}\}")
# What stands for an expression while the words are read: no source text holds it.
_HOLE = "\0"
_PLAIN = re.compile(PLAIN_WORD)
# A comment: a `#` at the start of a word, read only once no quote or escape can stand before it.
_COMMENT = re.compile(r"(?:^|[ \t])#")
# The blanks that separate words: space and tab, and no other space.
_BLANKS = re.compile(r"[ \t]+")
# GitLab's keys that configure the whole pipeline: no job, whatever they hold.
_GITLAB_GLOBALS = frozenset(
    {"after_script", "before_script", "cache", "default", "image", "include", "services"}
    | {"stages", "variables", "workflow"}
)
# The sessions that one command of a line asks nox for, the task runner behind the paradigm's
# Python runner entry: the whole names after its session flag, up to the first word that is not
# one. A name that ends in a Forge expression or stands in quotes is not a name and is not read.
_SESSION = r"[A-Za-z_][\w.-]*(?![\w.\-${])"
_SESSIONS = re.compile(
    r"(?<![\w.-])nox\b[^\n;&|]*?[ \t](?:-[se]|--sessions?)(?:=|[ \t]+)"
    rf"({_SESSION}(?:[ \t]+{_SESSION})*)"
)


class CiStep(NamedTuple):
    """One CI step: the carrier naming its position, its job and the text the Forge runs."""

    carrier: str
    job: str
    command: str


class _RetainedStep(NamedTuple):
    """One complete retention record entry, by its position in the record."""

    position: int
    file: str
    jobs: tuple[str, ...]
    sha256: str


class _ForgeLoader(yaml.SafeLoader):
    """Read Forge YAML, keeping a tagged node such as GitLab's !reference unread."""


_ForgeLoader.add_multi_constructor("!", lambda _loader, _suffix, _node: None)


def orchestration_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report CI steps and gates that run repository scripts or hold unrecorded programs."""
    scripts = sorted(path for path in tracked if is_script(paradigm, root, path))
    retention = paradigm.pipelines.retention
    records, record_gaps = _retained_steps(retention, root, tracked)
    admitted = {(entry.file, job, entry.sha256) for entry in records for job in entry.jobs}
    matched: set[tuple[str, str, str]] = set()
    repair = _inline_repair(retention.record)
    for forge, path in forge_pipeline_files(paradigm, tracked):
        for step in ci_steps(forge, path, tracked_text(root, path, tracked) or ""):
            script = next((entry for entry in scripts if entry in step.command), "")
            key = (path, step.job, text_sha256(step.command))
            # Retention owns a step as a whole by file, job and digest, whatever shape it reads as.
            if not script and key in admitted:
                matched.add(key)
                continue
            yield from _command_gaps(
                step.carrier, script, inline=inline_shell(step.command), repair=repair
            )
    for carrier, command in _gate_commands(paradigm, root, tracked):
        joined = " ".join(command)
        script = next((entry for entry in scripts if entry in joined), "")
        yield from _command_gaps(carrier, script, inline=_shell_program(command), repair=repair)
    yield from record_gaps
    for entry in records:
        for job in entry.jobs:
            if (entry.file, job, entry.sha256) not in matched:
                yield ParadigmGap(
                    "retained-step",
                    f"{retention.record}:step[{entry.position}].{job}",
                    f"re-record the edited step after re-justifying it, or remove {job} from "
                    "this record when the job no longer needs a retained shell program",
                )


def ci_steps(forge: str, path: str, text: str, *, strict: bool = False) -> list[CiStep]:
    """Return each CI step of one Forge's pipeline file with its job and position.

    A file that cannot be parsed, or that holds no mapping for its Forge's reader, holds no
    step; a `strict` reader is told so by an error that names the place of a parse failure.
    """
    document = _pipeline_mapping(forge, path, text, strict=strict)
    return list(_STEP_READERS[forge](path, document)) if document else []


def _pipeline_mapping(forge: str, path: str, text: str, *, strict: bool) -> dict[object, object]:
    """Parse one Forge's pipeline file into its mapping.

    A file that cannot be parsed, holds more than one document, or holds no mapping for its
    Forge's reader holds nothing; a `strict` reader is told so by an error that names the place
    of a parse failure.
    """
    try:
        document = yaml.load(text, Loader=_ForgeLoader)
    except yaml.YAMLError as error:
        if strict:
            mark = getattr(error, "problem_mark", None)
            place = f" at line {mark.line + 1}, column {mark.column + 1}" if mark else ""
            message = f"the pipeline file {path} cannot be parsed{place}"
            raise ValueError(message) from error
        return {}
    if forge not in _STEP_READERS or not isinstance(document, dict):
        if strict:
            message = f"the pipeline file {path} cannot be read as a {forge} pipeline"
            raise ValueError(message)
        return {}
    return document


def runner_sessions(command: str) -> set[str]:
    """Return the sessions that each line of one command asks the Python task runner for."""
    asked = _SESSIONS.findall(command.replace("\\\n", " "))
    return {name for names in asked for name in names.split()}


def forge_only_sessions(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str], planned: Iterable[str]
) -> tuple[int, dict[str, list[str]]]:
    """Return how many Forge jobs were read, and each session that only a job asks for.

    A session is listed with its jobs when a step of a pipeline file asks the task runner for it
    and none of the `planned` gate commands does. A step that runs anything else is not judged.
    A job is named by its pipeline file and its key there, and a pipeline file that cannot be
    read, parsed or taken as its Forge's mapping is an error, never an empty one. A mapping
    whose jobs have another shape than the Forge runs holds no job, as on the Forge.
    """
    local = {name for command in planned for name in runner_sessions(command)}
    jobs: set[str] = set()
    hosted: dict[str, set[str]] = {}
    for forge, path in forge_pipeline_files(paradigm, tracked):
        text = tracked_text(root, path, tracked)
        if text is None:
            message = f"the pipeline file {path} cannot be read"
            raise ValueError(message)
        for step in ci_steps(forge, path, text, strict=True):
            jobs.add(job := f"{path}:{step.job}")
            for name in runner_sessions(step.command) - local:
                hosted.setdefault(name, set()).add(job)
    return len(jobs), {name: sorted(hosted[name]) for name in sorted(hosted)}


def pipeline_proof_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report each Forge whose pipeline runs no job of ETHOS's full proof, or a CI that is absent.

    A Forge's gap is carried by the place where the Forge reads its pipeline files.
    """
    pipelines = paradigm.pipelines
    source = f"as {COMMON_MODEL} generates it through `ethos lane project`"
    proving: dict[str, bool] = {}
    for forge, path in forge_pipeline_files(paradigm, tracked):
        commands = _job_commands(forge, path, tracked_text(root, path, tracked) or "")
        proving[forge] = proving.get(forge, False) or any(
            _proves(pipelines.proof, command) for command in commands
        )
    if not proving:
        repair = f"run CI on at least one Forge, with ETHOS's full proof in a job {source}"
        yield ParadigmGap("pipeline-proof", pipelines.model_root, repair)
    for forge in pipelines.forge:
        if proving.get(forge.id) is False:
            directory = posixpath.dirname(forge.files[0])
            repair = f"run ETHOS's full proof in a job of this Forge's pipeline, {source}"
            yield ParadigmGap(
                "pipeline-proof", f"{directory}/" if directory else forge.files[0], repair
            )


def _job_commands(forge: str, path: str, text: str) -> list[str]:
    """Return what the jobs of one pipeline file run: GitHub `run` steps, GitLab job scripts."""
    if forge != "gitlab":
        return [step.command for step in ci_steps(forge, path, text)]
    jobs = _pipeline_mapping(forge, path, text, strict=False)
    templates = [job for job in jobs if str(job).startswith(".") or job in _GITLAB_GLOBALS]
    return [
        line for job in jobs if job not in templates for line in _script(jobs, job, set()) or ()
    ]


def _script(jobs: Mapping[object, object], job: object, seen: set[object]) -> list[str] | None:
    """Return a GitLab job's `script`: its own, else the last parent's that declares one.

    None says the job and its parents declare none. A parent the file does not hold, such as one
    an `include:` file defines, or a cycle, is a `script` this reader cannot read: it ends the
    search with none read, so no earlier parent's `script` stands in for it.
    """
    body = jobs.get(job)
    if not isinstance(body, dict) or job in seen:
        return []
    if "script" in body:
        return _strings(body["script"])
    for parent in reversed(_strings(body.get("extends"))):
        script = _script(jobs, parent, {*seen, job})
        if script is not None:
            return script
    return None


def _entries(value: object) -> list[object]:
    """Read a GitLab key that holds one entry or a list of them."""
    return [value] if isinstance(value, str) else value if isinstance(value, list) else []


def _strings(value: object) -> list[str]:
    """Read the string entries of a GitLab key; any other entry is no string."""
    return [entry for entry in _entries(value) if isinstance(entry, str)]


def _proves(proof: PipelineProof, command: str) -> bool:
    """Whether one step runs the full proof, written so that the shell can read it only one way.

    The shell passes the command the step's words (`_plain_words`) less each redirection and its
    target, wherever they stand. In those, one of the invocations follows, then every required flag
    and no other argument than an accepted flag, so `--gate`, `--scope` or `--full=false` makes it
    another command.
    """
    words = _plain_words(command)
    if words is None:
        return False
    targets = _targets(words)
    passed = [w for at, w in enumerate(words) if at not in targets and not _REDIRECT.fullmatch(w)]
    required, flags = set(proof.required), {*proof.required, *proof.accepted}
    for invocation in (entry.split(" ") for entry in proof.invocations):
        size = len(invocation)
        for at in range(len(passed)):
            if (
                passed[at : at + size] == invocation
                and required <= set(passed[at + size :]) <= flags
            ):
                return True
    return False


def _plain_words(command: str) -> list[str] | None:
    """Split one step into its words when it is written plainly, else return None.

    Plainly is one line of plain words and redirections to plain targets: a Forge expression on one
    line reads as part of a word, a line continuation joins its lines, and a comment may end the
    step. A redirection that stands alone takes the next word, which must be plain. A quote, an
    escape, an expansion, an operator, a glob or any other character makes the step no proof, a
    false gap at worst, since the shell could read it otherwise than a reader does.
    """
    text = _EXPRESSION.sub(_HOLE, command)
    if (comment := _COMMENT.search(text)) is not None:
        if text[comment.start() :].strip().count("\n"):
            return None
        text = text[: comment.start()]
    text = text.replace("\\\n", "").strip(" \t\n")
    words = [word for word in _BLANKS.split(text) if word]
    following = [*words, ""]
    if "\n" in text or not all(map(_plain_or_redirection, words)):
        return None
    return words if all(_plain(following[at]) for at in _targets(words)) else None


def _plain_or_redirection(word: str) -> bool:
    """Return whether a word is plain, or a redirection whose attached target, if any, is plain."""
    redirect = _REDIRECT.fullmatch(word)
    target = redirect.group(1) if redirect else word
    return (bool(redirect) and not target) or _plain(target)


def _plain(word: str) -> bool:
    """Return whether a word is plain with its Forge expressions taken out.

    A word that is only an expression is not: GitHub may resolve it to no word at all, and the shell
    then gives its place to the next word.
    """
    return _PLAIN.fullmatch(word.replace(_HOLE, "")) is not None


def _targets(words: list[str]) -> set[int]:
    """Return the positions of the words that a redirection standing alone before them takes."""
    redirects = (_REDIRECT.fullmatch(word) for word in words)
    return {
        index + 1 for index, redirect in enumerate(redirects) if redirect and not redirect.group(1)
    }


def _inline_repair(record: str) -> str:
    return (
        "make the step invoke one native command or toolchain-owner task; move a sequence into a "
        "task, environment into the Forge's variables and a directory change into its "
        "working-directory key; record only an official installer or necessary operating-system "
        f"glue in {record}"
    )


def retained_step_keys(
    paradigm: RepositoryParadigm, files: Mapping[str, str]
) -> frozenset[tuple[str, str, str]]:
    """Return the Forge file, job and text digest of each step a complete record entry keeps."""
    retention = paradigm.pipelines.retention
    if retention.record not in files:
        return frozenset()
    records, _gaps = _record_entries(retention, files[retention.record])
    return frozenset((entry.file, job, entry.sha256) for entry in records for job in entry.jobs)


def retained_step_texts(
    paradigm: RepositoryParadigm, path: str, text: str, keys: frozenset[tuple[str, str, str]]
) -> frozenset[str]:
    """Return the step texts of one pipeline file that retention keeps in every job running them."""
    forge = next((forge for forge, _path in forge_pipeline_files(paradigm, (path,))), None)
    if not keys or forge is None:
        return frozenset()
    retained: set[str] = set()
    unretained: set[str] = set()
    for step in ci_steps(forge, path, text):
        key = (path, step.job, text_sha256(step.command))
        (retained if key in keys else unretained).add(step.command)
    return frozenset(retained - unretained)


def _retained_steps(
    retention: StepRetention, root: Path, tracked: frozenset[str]
) -> tuple[list[_RetainedStep], list[ParadigmGap]]:
    """Read the complete record entries and report the record or any entry that is not."""
    if retention.record not in tracked:
        return [], []
    return _record_entries(retention, tracked_text(root, retention.record, tracked))


def _record_entries(
    retention: StepRetention, text: str | None
) -> tuple[list[_RetainedStep], list[ParadigmGap]]:
    """Parse the record's entries, reporting an unreadable record or any incomplete entry."""
    try:
        document = tomllib.loads(text) if text is not None else None
    except tomllib.TOMLDecodeError:
        document = None
    entries = document.get("step") if isinstance(document, dict) else None
    if not isinstance(document, dict) or set(document) - {"step"} or not isinstance(entries, list):
        unreadable = ParadigmGap(
            "retained-step",
            retention.record,
            f"write {retention.record} as TOML [[step]] tables",
        )
        return [], [unreadable]
    records: list[_RetainedStep] = []
    gaps: list[ParadigmGap] = []
    for index, entry in enumerate(entries):
        record = _retained_step(retention, index, entry)
        if record is None:
            gaps.append(
                ParadigmGap(
                    "retained-step",
                    f"{retention.record}:step[{index}]",
                    f"give each [[step]] exactly {', '.join(_RECORD_FIELDS[:-1])} and "
                    f"{_RECORD_FIELDS[-1]}: distinct jobs and platforms, a class from "
                    f"{', '.join(retention.classes)}, platforms from "
                    f"{', '.join(retention.platforms)}, and the lowercase SHA-256 of the step text",
                )
            )
            continue
        records.append(record)
        if leaving := sorted(set(entry["platforms"]) & set(retention.leaving_platforms)):
            gaps.append(
                ParadigmGap(
                    "retained-step-platform",
                    f"{retention.record}:step[{index}]",
                    f"remove the platform {', '.join(leaving)} from the entry, and the entry "
                    "with its step when no other platform runs it",
                )
            )
    return records, gaps


def _retained_step(retention: StepRetention, index: int, entry: object) -> _RetainedStep | None:
    """Return one entry when it is complete and uses catalogued values, otherwise None."""
    if not isinstance(entry, dict) or tuple(sorted(entry)) != tuple(sorted(_RECORD_FIELDS)):
        return None
    texts = [entry[name] for name in ("file", "owner", "reason", "evidence")]
    if not all(isinstance(text, str) and text.strip() for text in texts):
        return None
    jobs, platforms = entry["jobs"], entry["platforms"]
    if not (
        _distinct_names(jobs)
        and _distinct_names(platforms)
        and set(platforms) <= {*retention.platforms, *retention.leaving_platforms}
        and entry["class"] in retention.classes
        and isinstance(entry["sha256"], str)
        and _DIGEST.fullmatch(entry["sha256"])
    ):
        return None
    return _RetainedStep(index, entry["file"], tuple(jobs), entry["sha256"])


def _distinct_names(values: object) -> bool:
    return (
        isinstance(values, list)
        and bool(values)
        and all(isinstance(value, str) and value.strip() for value in values)
        and len(set(values)) == len(values)
    )


def inline_shell(command: str) -> bool:
    """Return whether one step's text is a shell program rather than one command.

    Blank lines around the text separate nothing, and inside a parameter expansion such as
    `${NAME:-a;b}` a separator is part of the word, as the shell reads it.
    """
    text = command.replace("\\\n", " ").strip()
    quote = opened = ""
    index = 0
    while index < len(text):
        character = text[index]
        if quote == "'":
            quote = "" if character == "'" else quote
        elif character == "\\":
            index += 1
        elif character == "`" or text.startswith("$(", index):
            return True
        elif quote:
            quote = "" if character == '"' else quote
        elif character in "'\"":
            quote = character
        elif (skipped := _skipped(text, index, comments=not opened.endswith("p"))) is not None:
            index = skipped
        elif not (opened := _expansions(text, index, opened)).endswith("p") and _separates(
            text, index
        ):
            return True
        index += 1
    return next(iter(text.split(maxsplit=1)), "") in _CONTROL_WORDS


def _expansions(text: str, index: int, opened: str) -> str:
    """Return the expansions open after the unquoted character at index, innermost last.

    `p` is a parameter expansion, inside which separators and `#` are part of the word; `c` is
    Bash's `${ cmd; }` or `${| cmd; }` command substitution, whose separators keep their meaning.
    The `$` of `$$` opens nothing, and `${{`, a Forge expression, is skipped before this is read.
    """
    run = text[:index]
    dollars = len(run) - len(run.rstrip("$"))
    # A `$` after an odd run of backslashes is a literal and starts no `$$` pair.
    before = run[: len(run) - dollars]
    escaped = dollars > 0 and (len(before) - len(before.rstrip("\\"))) % 2
    if text.startswith("${", index) and index + 2 < len(text) and not (dollars - escaped) % 2:
        after = text[index + 2]
        return opened + ("c" if after == "|" or after.isspace() else "p")
    return opened[:-1] if text[index] == "}" else opened


def _skipped(text: str, index: int, *, comments: bool) -> int | None:
    """Return where an unquoted Forge expression, or a comment where one can start, ends."""
    if text.startswith("${{", index):
        end = text.find("}}", index)
        return len(text) if end < 0 else end + 1
    if comments and text[index] == "#" and (index == 0 or text[index - 1].isspace()):
        end = text.find("\n", index)
        return len(text) if end < 0 else end - 1
    return None


def _separates(text: str, index: int) -> bool:
    """Return whether an unquoted character separates, chains or backgrounds commands."""
    character = text[index]
    if character in ";|" or (character == "&" and _background(text, index)):
        return True
    return character == "\n" and bool(text[index + 1 :].strip())


def _background(command: str, index: int) -> bool:
    """Return whether an ampersand chains or backgrounds commands, not redirects output."""
    before, after = command[index - 1 : index], command[index + 1 : index + 2]
    return after == "&" or (before not in "<>" and after != ">")


def _command_gaps(carrier: str, script: str, *, inline: bool, repair: str) -> Iterator[ParadigmGap]:
    if script:
        yield ParadigmGap(
            "shell-orchestration",
            carrier,
            f"replace {script} with a native command or toolchain-owner task",
        )
    elif inline:
        yield ParadigmGap("inline-shell", carrier, repair)


def _github_steps(path: str, document: dict[object, object]) -> Iterator[CiStep]:
    jobs = document.get("jobs")
    for job, body in jobs.items() if isinstance(jobs, dict) else ():
        steps = body.get("steps") if isinstance(body, dict) else None
        for index, step in enumerate(steps if isinstance(steps, list) else ()):
            if isinstance(step, dict) and isinstance(step.get("run"), str):
                yield CiStep(f"{path}:jobs.{job}.steps[{index}]", str(job), step["run"])


def _gitlab_steps(path: str, document: dict[object, object]) -> Iterator[CiStep]:
    for job, body in document.items():
        if not isinstance(body, dict):
            continue
        for key in _GITLAB_STEPS:
            for index, entry in enumerate(_entries(body.get(key))):
                if isinstance(entry, str):
                    yield CiStep(f"{path}:{job}.{key}[{index}]", str(job), entry)


_STEP_READERS = {"github": _github_steps, "gitlab": _gitlab_steps}


def _gate_commands(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[tuple[str, tuple[str, ...]]]:
    """Return the command of every declared gate, from the profile or its gate registry."""
    declaration = load_repository_profile(root).declaration
    proof = declaration.proof if declaration else None
    if proof is None:
        return
    profile = paradigm.binding.path("profile")
    for gate in proof.gates:
        yield f"{profile}:proof.gates.{gate.id}", tuple(gate.command)
    registry = proof.gate_registry
    text = tracked_text(root, registry, tracked) if registry else None
    if text is None:
        return
    try:
        declared = GateRegistryDeclaration.model_validate(tomllib.loads(text))
    except ValueError:
        return  # The gate registry owner reports an unreadable or invalid registry.
    for gate in declared.gates:
        yield f"{registry}:gates.{gate.id}", tuple(gate.command)


def _shell_program(command: tuple[str, ...]) -> bool:
    """Return whether a gate hands a program to a shell interpreter."""
    return (
        bool(command)
        and posixpath.basename(command[0]) in _SHELLS
        and any(word in _SHELL_PROGRAM_FLAGS for word in command[1:])
    )
