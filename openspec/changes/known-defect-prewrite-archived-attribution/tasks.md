# Tasks

## 1. Entry

- [x] 1.1 Add `defects/prewrite-archived-attribution-shadows-ambiguous-intent.md` in the YAML front
      matter form, with `since` `v0.2.0-alpha.5`, carrying the peer's report, its raw fields and
      the mechanism read at head `4f99bfbfb`. Done when the file carries the four fields, the
      `since` tag contains the cited commits, and Prettier and markdownlint accept it (the raw
      gap value is one 121-column token and stays whole on its line).
- [x] 1.2 Add the regression test in `tests/unit/admission/current/test_resolution.py`: an
      ambiguous official surface with an archived transition resolves to block with the ambiguity
      gap named and a scope report that agrees. Done when the test passes on the lane head.
- [x] 1.3 Add the changelog line (`CHANGELOG.md`, Unreleased, Changed). Done when the
      documentation gates pass on the head.

## Workflow follow-up

- The repair goes to a Change of its own: choose between the trigger order at `resolution.py:365`,
  the ambiguity check at `:443` and the selection-gap suppression in `governance.py:283-296`, and
  make `resolve_current_resolution`'s verdict agree with its own material scope.
