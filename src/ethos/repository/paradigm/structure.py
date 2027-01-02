"""The directory fan-out ceiling: the authored files a directory holds directly.

The paradigm report applies it to every authored directory; the ceiling is the `structure`
group's declared parameter, which a repository binding may lower, or raise with its reason.
"""

from typing import TYPE_CHECKING

from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.profile import RepositoryRoots
from ethos.repository.profile import effective_record_roots
from ethos.repository.profile import load_repository_profile

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import RepositoryParadigm


def directory_fan_out_gaps(
    paradigm: RepositoryParadigm,
    root: Path,
    authored_paths: Iterable[str],
    ceiling: int,
) -> tuple[ParadigmGap, ...]:
    """Report every authored directory whose direct tracked files exceed the ceiling.

    Files under a received path, under an effective record root, under a retained root or in the
    decision records' home are not counted. An invalid profile leaves the declared record roots
    unknown; the paradigm's immutable roots still exempt, as the positive-contract history read
    does.
    """
    profile = load_repository_profile(root)
    if profile.state == "invalid":
        prefixes = (*paradigm.immutable_roots, *paradigm.retained_roots)
    else:
        roots = profile.declaration.roots if profile.declaration else RepositoryRoots()
        prefixes = (
            *effective_record_roots(profile),
            *paradigm.retained_roots,
            f"{roots.docs.rstrip('/')}/decisions/",
        )
    counts: dict[str, int] = {}
    for path in authored_paths:
        if path.startswith(tuple(prefixes)):
            continue
        directory = path.rpartition("/")[0] or "."
        counts[directory] = counts.get(directory, 0) + 1
    gaps: list[ParadigmGap] = []
    for directory, count in sorted(counts.items()):
        if count > ceiling:
            label = "the repository root" if directory == "." else directory
            repair = (
                f"{label} holds {count} files directly; split it by capability into "
                f"subdirectories, each holding at most {ceiling} files"
            )
            gaps.append(ParadigmGap("directory-fan-out", directory, repair))
    return tuple(gaps)
