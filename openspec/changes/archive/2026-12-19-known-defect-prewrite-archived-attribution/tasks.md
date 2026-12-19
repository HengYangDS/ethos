# Tasks

## 1. Entry

- [x] 1.1 Add `defects/prewrite-archived-attribution-shadows-ambiguous-intent.md` in the YAML front
      matter form, with `since` `v0.2.0-alpha.5`, carrying the peer's report, its raw fields and
      the mechanism read at head `4f99bfbfb`. Done when the file carries the four fields, the
      `since` tag contains the cited commits, and Prettier and markdownlint accept it (the raw
      gap value is one 121-column token and stays whole on its line).
- [x] 1.2 Add the regression cases in `tests/unit/admission/current/test_resolution.py`: a
      blocking official report keeps the ambiguity gap on every run, with the archived transition
      stubbed and never consulted; a passing report lists the four active Changes and resolves
      to the stubbed archived pair on its `commitment` and `scope.archive_authority`, enforced
      unmarked; an unmarked companion case runs the resolution over the real fixture, captures
      the governance report it consumes and characterizes the open defect at both layers
      (`pass`, `change`, `post_archive_closeout` binding, four listed peers; then the archived
      stub consulted and a `pass` resolution), replaced with the marker by the repair Change;
      and a real repository whose HEAD archives `keep-github-alone` beside the four active
      Changes must resolve to block with the ambiguity gap named, `user_decision_required` true
      and a scope report that agrees with the verdict, a strict expected failure on the lane
      head. See design.md for the review answers (2026-12-17).
- [x] 1.3 Add the changelog line (`CHANGELOG.md`, Unreleased, Changed). Done when the
      documentation gates pass on the head.

## Workflow follow-up

- The repair goes to a Change of its own: choose between the trigger order at `resolution.py:365`,
  the ambiguity check at `:443` and the selection-gap suppression in `governance.py:283-296`, and
  make `resolve_current_resolution`'s verdict agree with its own material scope.
