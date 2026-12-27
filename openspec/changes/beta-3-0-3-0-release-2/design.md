# Design: re-cut release head of 0.3.0-beta.3 on 14ab73dda

## Context

See proposal.md, Why. The lane cuts from accepted `dev` `14ab73dda`, where `dev`, `main` and
`candidate/dev` agree. `14ab73dda` is `ddee07c7d` (the archive of `beta-3-0-3-0-release`) plus the
five commits of `change-scope-gates-followup`; `VERSION` there is still `0.3.0-beta.3`.
`v0.3.0-beta.2..14ab73dda` is 34 commits, with seven Changes archived since `v0.3.0-beta.2`:
`supply-latest-stable-pins`, `budget-review-0-3-0-beta-1`, `docs-index-ceiling-text`,
`release-tag-parameter-removal`, `rebuild-tag-original-qualification`, `beta-3-0-3-0-release` and
`change-scope-gates-followup`. At `14ab73dda` `defects/` holds 111 entries: the 107 that the
earlier release commit left, plus the four that `change-scope-gates-followup` adds; one is
`state: "closed"`.

## Goals / Non-Goals

**Goals:**

- An entry that states the change `change-scope-gates-followup` makes and counts the defects at
  the new release head, each line true at `14ab73dda`.
- A release head that equals the accepted `main` head so `land --release` passes `accepted_ff`.

**Non-Goals:**

- Rewriting the earlier release commit, editing a published release page on either Forge, or any
  change to gates, specifications or product code.
- Waiting for further Changes: 统筹规划 confirmed on 2026-12-28 06:31 that the other Changes of
  底座研发's queue do not land before the tag.

## Decisions

1. **The release head is the new commit on top of `14ab73dda`.** The tag `v0.3.0-beta.3` is
   derived from the committed `VERSION`, unchanged; the earlier rehearsal (`52162856883`, head
   `ddee07c7d`) and qualifications (`GitLab 26974`, `GitHub 52172397658`, head `ddee07c7d`) name
   another commit and qualify nothing here, so the release build is rehearsed and the release head
   qualified again on the new head.
2. **The entry is amended, not rewritten.** One Fixed line states what `change-scope-gates-followup`
   repairs: `ethos plan --changed --json` keeps a rule-selected gate's rule-derived
   `selection_reasons` in a complete scope and marks only gates no rule selected as
   `complete_fallback`; a rule-set validation failure keeps the consumer gaps computed from its
   input rules. The defect-count sentence changes from 107 to 111 entries. No other line changes,
   because the five commits add no other observable change.
3. **`[release.upgrade_from]` stays as recorded.** `ethos lane upgrade-from --json` is run again
   at the new head; the entry's counts sentence is corrected if the derivation moved.
4. **The target declares the journeys of the current release pipeline**, unchanged since beta.1:
   it does not qualify Windows x64, the Homebrew channel, GitLab-hosted CI or GitLab publication,
   receipted rollback from a declared pin, a pin followed across landings, or interruption
   recovery and uninstall while a consumer runs.

## Risks / Trade-offs

- If another Change lands on `dev` before the tag, the release head moves again; 统筹规划 holds
  the freeze and will say so.

## Migration Plan

None. No supported command, argument or stored shape changes incompatibly.
