# Tasks

## 1. Release version form

- [x] 1.1 Admit the stable tag form in the assembler and the journey. Done when
      `release_assets.distribution_version("0.2.0") == "0.2.0"`, `assemble` admits `v0.2.0`,
      `RELEASE_TAG` admits `v0.2.0` and `v0.2.0-beta.18`, and a malformed tag still refuses.
      Read at `47e1d9404`: the stable assembly and mapping tests pass, the malformed tag `v0.2`
      refuses, and 89 delivery unit tests passed in 7.25 s.
- [x] 1.2 Mark the GitHub release as a prerelease only for a tag with a prerelease suffix.
      Done when the publish step in `.config/ci/pipeline.cue` passes the prerelease flag
      derived from the release tag, the regenerated `.github/workflows/ci.yml` matches its
      source, and the `ci_templates` check passes. Read at `47e1d9404`: `ci_templates` passed
      and the publish step runs `gh release create` with the tag-derived flag.
- [x] 1.3 Update the unit tests and the `[Unreleased]` notes, and the guide's wording. Done when
      the release publication, rehearsal and journey unit tests pass and the notes state the
      change. Read at `47e1d9404`: the 89 delivery unit tests passed; the `[Unreleased]` bullet
      and the guide wording are in that commit.
