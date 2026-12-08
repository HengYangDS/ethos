# Design

## Context

`_verified_document_origins` in `src/ethos/adapters/repo/content/observation.py` reads each declared
original through `read_regular_bytes`, which opens it without following links and refuses anything
but a regular file. The retained-origin check is the only caller that passes `expected_mode`, and
it passes `0o755` for a `100755` tree entry and `0o644` otherwise, so the mode must equal one value.
Git records only whether a file is executable; the rest of the mode comes from the umask of the
process that checked it out. See proposal.md - Why for the failing runners.

## Goals / Non-Goals

**Goals:**

- A retained original verifies under any umask that leaves group and others without write.
- A file that others can write, that carries a special bit, or whose execute bits contradict its
  commit, stays refused.
- The refusal keeps its gap id and message; no caller changes its handling.

**Non-Goals:**

- Judging the read bits or the owner's write bit: Git records neither, and a user who can rewrite
  the file can rewrite it at any mode.

## Decisions

- **The reader takes whether the file is executable, not a mode.** `read_regular_bytes` replaces
  `expected_mode: int | None` with `executable: bool | None`; with a value, it refuses a mode that
  has a group or other write bit (`0o022`), a setuid, setgid or sticky bit (`0o7000`), or execute
  bits (`0o111`) set exactly when `executable` is false. The rule lives in one function beside the
  reader. Alternative: keep an exact mode and pass the umask-derived value; rejected, because the
  reader would have to know the checkout's umask, which nothing records.
- **Any execute bit counts.** A file whose only execute bit is for group or others is refused when
  its commit records it not executable. Git itself reads only the owner's bit, so such a file would
  show no change in `git status`; refusing it keeps the narrower reading that the proposal states,
  and no checkout produces it.
- **Special bits are refused.** Git neither records nor restores setuid, setgid or the sticky
  bit, so no checkout produces one on a retained original; one that is present was set by hand
  after the checkout, and the old exact mode refused it. Admitting it would widen the check beyond
  the umask case this change answers.
- **One gap.** Every refusal stays `docs_metadata_invalid:<taxonomy>:retained_origin`, as for bytes
  and for a missing commit; the registry does not need to tell the causes apart to keep its rules.

## Risks / Trade-offs

- [A checkout under umask 002 writes 664 and is still refused] → That umask lets a group rewrite
  the original, which is the case the check exists to catch; such a repository keeps its gap until
  its checkout drops group write.
