# Design

## Context

See the [proposal](proposal.md). Today the paradigm owns `[release].changelog` (the file name) and
`[release].changelog_heading` (the heading grammar); `src/ethos/repository/release/changelog.py`
validates entries; `src/ethos/repository/paradigm/report.py` raises a gap when the file is absent
or an entry is malformed. Nothing owns the preamble, so each repository composes it again.

## Goals / Non-Goals

Goals:

- One sentence, one owner, compared rather than copied.
- A drift becomes visible in the report the moment any repository composes its own again.
- A repository formed by ETHOS starts compliant.

Non-Goals:

- Rewriting released entries. D78 keeps them as written; two repositories record a format switch
  inside a released entry.
- Pinning the format version anywhere in a changelog. The version stays in the paradigm alone.
- Requiring a particular first sentence. A repository may describe itself before the declared
  sentence; only the sentence's presence and the absence of a format version are judged.

## Decisions

1. **The sentence is a paradigm value, not a packaged file.**
   - **Rests on:** the report compares text and the formation writes it; both read
     `load_repository_paradigm()`, which already ships with the contracts. A packaged Markdown file
     would have to be read, parsed and compared against itself.
   - **Considered:** a packaged resource under `ethos/resources/` (rejected: more moving parts for
     one sentence, and the wheel's `force-include` list would grow).
   - **Cost:** one string in `paradigm.toml` and one field on `ReleaseConventions`.
2. **The check reads the preamble only: the text before the first `## ` heading.**
   - **Rests on:** D78's "released entries stay as written", and the existing grammar, which begins
     an entry at every `## ` heading.
   - **Effect:** a historical entry that names a version is not reported. An unreleased entry that
     records a switch is removed by the repository's own change.
3. **Two conditions, one gap.** The preamble reports when it lacks the declared sentence, or when
   it links a versioned Keep a Changelog or Semantic Versioning page. Both mean the same thing: the
   repository restated a convention ETHOS owns.
   - **Rests on:** the measured cases — nine repositories name a version in a link, and the three
     others differ in wording; neither alone covers all of them.
4. **The obligation reports before it refuses.**
   - **Rests on:** the paradigm's own rule that an obligation first shipped after beta.10 enters
     `reporting` and leaves only in a later release.
   - **Effect:** `changelog-preamble` joins `reporting` now; a later Change arms it.
5. **The canonical sentence is the one `openai-responses-proxy` already carries.**
   - **Rests on:** it names both conventions, links both unversioned pages, and needs no edit.
   - **Cost:** nothing; it gives the other repositories a verified target.
6. **One blueprint, three writers.**
   - **Rests on:** formation, the paradigm's repair of an absent changelog and the test fixture write
     the same first file; a second spelling would let a repaired repository start with the gap
     formation does not.
   - **Effect:** `new_changelog()` in `repository/release/changelog.py` is the one owner.

## Risks / Trade-offs

- **Wrapping.** A repository may wrap the sentence across lines. The comparison normalizes
  whitespace, so wrapping does not report.
- **A local convention line.** `aigw-cli` names its own pending-release rule in the preamble. It
  keeps that line; only the declared sentence and the absence of a version are judged.
- **ETHOS itself.** Its own changelog names `1.1.0` today and reports the gap as soon as this
  ships; this Change fixes it in the same commit.

## Migration Plan

Fleet-wide and per repository: each governed repository replaces its preamble in its own Change,
guided by the reported gap and its repair text. No stored object or schema changes.
