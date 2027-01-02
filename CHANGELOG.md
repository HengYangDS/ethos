# Changelog

All notable ETHOS changes are recorded here.

The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow
[Semantic Versioning](https://semver.org/).
Commit subjects follow Conventional Commits; they do not replace curated release notes.

Historical entries preserve recorded changes and dates; they do not by themselves
prove a tag, published package or hosted release. Release evidence and unresolved
historical bindings are governed by the [distribution specification](openspec/specs/distribution/spec.md).

## [Unreleased]

## [0.3.0-beta.4] - 2027-01-02

### Added

- The repository paradigm adds the `document-role-home` obligation: a documentation page's
  first-level directory is the home its declared role names, and the paradigm's documentation
  checks report a page whose directory is not that home. Attached roles and pages named by path
  are not compared, and this release reports the gap without refusing.
- ETHOS ships one default forge template set: GitHub `.github/PULL_REQUEST_TEMPLATE.md`,
  `.github/ISSUE_TEMPLATE/{bug_report,feature_request,task}.yml` and `config.yml`; GitLab
  `.gitlab/merge_request_templates/default.md` and `.gitlab/issue_templates/{bug,feature,task}.md`.
  Each repository receives the files of the forges its publication peers name, each with a
  provenance marker; an unmarked file at a default path is the repository's own and is never
  overwritten. The `forge-templates` obligation is reporting: a missing or altered marked
  default is reported and its repair writes or removes the file, and `.ethos/templates.toml`
  maps a template kind to `default`, `own` or `none`.

### Changed

- The paradigm's commit grammar accepts `style` among its commit types, the eleven of
  `@commitlint/config-conventional`; a repository's own `subject_pattern` is unchanged.
- The shipped CI model pins `jdx/mise-action` at v5.8.0 instead of v5.7.0; an adopter's
  generated workflows carry the new pin when its CI projections are rendered again.
- Not qualified by this release:
  - a receipted rollback from a declared pin and a pin followed across landings, each reported by
    the journey as `not_qualified`;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI and GitLab publication, which the target does not declare, and the Homebrew
    channel, which it does not qualify;
  - Windows x64, which the target does not declare.
- 0.3.0-beta.4 upgrades from 0.3.0-beta.3 and 0.2.0. The command `ethos lane upgrade-from`
  reads 23 subjects on the releasing host at the head that moves `VERSION` to 0.3.0-beta.4:
  22 inside the window, each pinning 0.3.0-beta.3, and 1 outside it, which pins 0.2.0-beta.12;
  none names an unlisted release, 4 consumer records could not be read, and no installation
  records no consumer. The release binding adds `0.3.0-beta.3` under `[release.upgrade_from]` as
  `attested-main` and keeps the earlier entries.

### Fixed

- Spec-free Change acceptance compiles from the artifacts the selected Change's schema declares as done, so a Change whose OpenSpec schema has no tasks artifact (a planning draft) compiles a Commitment instead of failing with `commitment_invalid`; artifact digests follow the official `artifactPaths` output paths.
- Commit-range admission on a non-ancestral range admits an introduced commit whose unsigned
  payload equals a commit reachable from the readable remote head, keeping its signature,
  private-address and observation gaps, while new and corrected commits stay judged in full.
  `ethos hook commit-range --fetch-remote-head --authorize` fetches an absent remote-head object
  by its exact ID, and hosted CI calls it for its pushed and pull-request ranges.
- `ethos lane repair-signature --rebuild` accepts a history rebuild in which several originals
  rebuild to one object: every pair stays conserved, the plan's own walk reports the count of
  merged twins as `merged_twins` before any write, and a reader asking for the original of a
  shared rebuilt object receives the smallest original id.
- `ethos lane repair-signature --apply` stores the plan's digest in its RESULT record instead of a
  copy of the plan, so a repair with a long corrections history fits the 1 MiB attestation member
  bound and can be retried; records that carry a stored plan still validate.
- A tuple-valued option consumes several values in one occurrence, so
  `ethos lane format --paths a b` equals `--paths a --paths b`, for every command whose field
  is a tuple.
- The decision-record rule `docs_decision_execution_content` refuses only a confident invocation:
  an option flag must look like `-x` or `--name`, a path operand holds no whitespace, and a code
  span whose `command_invocation` is unresolved is not a violation.
- Known defects that a release has repaired leave `defects/`: this release deletes
  `lane-format-paths-takes-one-path` (a second `--paths` operand was refused as unused tokens)
  and `docs-decision-execution-content-false-positives` (prose and log lines read as commands).
  109 entries remain.

## [0.3.0-beta.3] - 2026-12-28

### Changed

- The directory README paragraph of the documentation registry states that a repository may
  declare its index ceiling higher in `.ethos/rules.toml` `[paradigm.size]` within the paradigm's
  bound, with its reason, as for the document ceiling.
- Not qualified by this release:
  - a receipted rollback from a declared pin and a pin followed across landings, each reported by
    the journey as `not_qualified`;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI and GitLab publication, which the target does not declare, and the Homebrew
    channel, which it does not qualify;
  - Windows x64, which the target does not declare.
- 0.3.0-beta.3 upgrades from 0.3.0-beta.2 and 0.2.0. The command `ethos lane upgrade-from`
  reads 23 subjects on the releasing host at `f7067b100`: 22 inside the window, each pinning
  0.3.0-beta.2, and 1 outside it, which pins 0.2.0-beta.12; none names an unlisted release, 3
  consumer records could not be read, and no installation records no consumer. The release
  binding records `0.3.0-beta.2`, `0.3.0-beta.1` and `0.2.0` under `[release.upgrade_from]` as
  `attested-main` and keeps the earlier 0.2.0-beta.14 to 0.2.0-beta.18 entries.

### Fixed

- `ethos publish --rebuild` publishes a re-created release tag bound by a re-tag receipt or an
  applied rebuild on the proof its original release record embeds, instead of judging the tag
  commit's CHANGELOG under today's heading grammar; a tag no receipt or rebuild binds keeps
  today's policy.
- `ethos plan --changed --json` keeps a rule-selected gate's rule-derived `selection_reasons` in a
  complete scope; only a gate no rule selected reports `complete_fallback`. A rule-set validation
  failure keeps the consumer gaps computed from its input rules.
- Known defects that a release has repaired leave `defects/`: this release deletes
  `rebuild-tag-judged-under-todays-changelog-grammar` (a rebuilt release tag was refused under
  today's CHANGELOG grammar). 111 entries remain.

## [0.3.0-beta.2] - 2026-12-27

### Added

- `ethos lane lease revoke` deletes one exact expired Lease row whose Work Lane ref is absent, on
  the accepted root, by compare of its four coordinates, given as `--branch`, `--holder-ref`,
  `--generation` and `--expires-at`; `--apply` deletes the row. A valid or missing row, a row
  whose ref still exists and one whose coordinates moved are refused with `lease_not_expired`,
  `work_lane_missing_lease`, `lease_revoke_ref_present` or `lease_generation_stale`; a root other
  than the accepted root is refused with `lease_revoke_requires_accepted_root`.
- A rule may declare `consumes_rules`, the rule ids whose subjects it consumes. A changed path that
  selects a rule selects, transitively, every rule that consumes it, and each required gate of
  `ethos plan --changed --json` carries the `selection_reasons` that selected it: the rule and the
  path that matched, or the rule and the consumed rule; a gate selected by the complete-gate
  fallback carries the reason `complete_fallback`. A consumer declaration that names an unknown
  rule id is a rule-set compilation gap reported as `unknown_rule_consumes:<rule id>:<target>`,
  which the gap registry lists.
- `ethos plan --changed --json` reports `data.scope_state` — `empty`, `narrowed`,
  `complete_unmatched_paths` or `complete_rule_gaps` — and `data.unmatched_paths`, the changed
  paths that no active rule matched.
- The repository paradigm states two requirements. `external-links` runs only in its hosted CI job
  and is excluded from the default and full proof sets. The scc gate reports each file's complexity
  score as a report item that never refuses a repository alone, through one ETHOS adapter that
  reads `.config/checks/scc/scc.toml` as its only repository policy input.

### Changed

- `ethos lane retire absorbed-ref` retires one exact unlinked topic ref whose Lease row is expired:
  the preview admits the deletion, the apply revokes that exact expired row after the ref deletion,
  and a row in another state or one whose coordinates changed before the effect blocks with its
  state gap or `absorbed_ref_lease_drift` and deletes neither the ref nor the row.
- Changed-scope gate selection fails closed: a changed path that matches no active rule, a
  compilation gap of the rule set, or a matched rule's required gate that resolves to no declared
  gate selects the complete gate set that a full proof runs, and the plan names every unmatched
  path and compilation gap. A rule's required gates resolve against the repository's declared gate
  set, so a rule that names a declared gate outside the starter rules' gates selects it; before,
  an unresolved gate was skipped.
- The repository-governance specification states that a current effect's own fast-forward of the
  accepted branch brings a pre-adoption pre-state under the accepted identity, and that historical
  effect identity survives profile schema evolution.
- Not qualified by this release:
  - a receipted rollback from a declared pin and a pin followed across landings, each reported by
    the journey as `not_qualified`;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI and GitLab publication, which the target does not declare, and the Homebrew
    channel, which it does not qualify;
  - Windows x64, which the target does not declare.
- 0.3.0-beta.2 upgrades from 0.3.0-beta.1 and 0.2.0. The command `ethos lane upgrade-from`
  reads 21 subjects inside the window on the releasing host at `74ddb008f`: 20 pin 0.3.0-beta.1
  and 1 pins 0.2.0; none names an unlisted release, 3 consumer records could not be read, and no
  installation records no consumer. The release binding records `0.3.0-beta.1` and `0.2.0` under
  `[release.upgrade_from]` as `attested-main` and keeps the earlier 0.2.0-beta.14 to
  0.2.0-beta.18 entries.

### Fixed

- A proof refused at the plan names the repair of its gaps: its next action takes the remediation
  hint, then the registered repair, then the generic sentence, and a gapped proof result carries
  `data.remediation` as `land` does. An axis of the code correctness map that the profile maps to
  no gate is refused as `quality_gate_undeclared:<axis>`; the registry states the repairs of the
  proof-policy family, and the configuration reference states the `[proof]` declaration.
- The pre-push hook runs its admission inside one invocation scope, so the Attestation set is read
  and validated once per push instead of once for every ref line that the push updates. A push
  into a repository with a large Attestation set no longer exceeds the publication timeout in its
  own hook.
- The rebuild scan and transform replace a one-segment declared path inside a typed span of a
  declared host, its optional port and that segment — `https://<host>:<port>/v1` — together with
  the host and port, and leave the segment standing where it does not follow a declared host;
  rebuild readiness accepts such a record with the scan's count. A `retain` prefix whose first
  segment is that path refuses with `rebuild_retain_declared:<index>`.
- Known defects that a release has repaired leave `defects/`: this release deletes
  `prepush-hook-revalidates-attestation-set` (the pre-push hook validated the whole Attestation
  set again for every pushed ref). 107 entries remain.

## [0.3.0-beta.1] - 2026-12-24

### Added

- `ethos lane repair-signature --rebuild <record> --apply` rewrites the history that a landed record
  declares: it keeps the originals in an owner-only side repository, signs each rewritten commit and
  tag once, maps every quoted ID and digest, verifies the result without the key and moves all
  declared refs in one transaction. An interrupted run continues. With `--rollback` it moves them
  back while every ref and peer still stands where the apply left it.
- `ethos publish --rebuild <record>` reports what each peer lacks of a rebuilt history and, with
  `--apply`, sends its tags, the oldest first, and then its accepted and release branches. A stopped
  run continues. A moved tag publishes on its original's qualification. A peer that holds anything
  else refuses with `rebuild_peer_not_empty`, and no push replaces an original of a rebuild. Records
  from before a rebuild stay readable after Git collected the originals.
- A holder ref or actor that names any runtime other than the one observed in the process lineage
  is refused with `lease_holder_ref_names_another_runtime:<ref>`; a Codex session writes under its
  own `agent:codex:session:<id>` ref. The observed runtimes are one declared table, so a new
  runtime joins the same rule by one row. A caller with no agent runtime above it is decided as
  before.
- The paradigm report names, as `decision-record-form`, a number without a record file whose index
  row says that its record returns with the engine that reads its status. Every release since
  0.2.0-beta.16 is such an engine, but none reported the row. No verdict changes.
- The seven decision records that were removed on 2026-08-15 are back in `docs/decisions/`: DR-0001
  to DR-0005, DR-0007 and DR-0008. Each is marked as no longer in force; no ruling changes.
- The result of every command, in the CLI and from the MCP server, names the registered repair of
  each gap code that it lists: a note of kind `repair` in `diagnostics` of the JSON result and a
  `repair:` line in the human output. No verdict, gap, next action or exit status changes. Three
  codes gain a repair: `openspec_active_change_ambiguous`, `prewrite_index_prestate_unavailable`
  and `product_reference_not_admitted_at_baseline`.
- `ethos forge target`, `ethos forge job show` and `ethos forge job retry` answer for one declared
  peer: its web and API coordinates, one GitLab job by its id, and the one retry of a failed or
  canceled job of an expected commit. The group is hidden from `ethos --help`.
- A proof that is refused before its first gate names the gates it was asked for under
  `data.not_run`, and the human output prints every result's gates that did not run on a `not run:`
  line. Nine codes gain a repair, among them `openspec_material_path_uncovered`,
  `prewrite_patch_invalid` and `editor_root_missing`.

### Changed

- Rebuild readiness plans the whole rewrite, up to the names that need a signature. It refuses an
  expired record, an item in a file with zero bytes, an item that the plan would leave, a declared
  trailer above a message's last block, a file whose value types would change, a token that names
  two originals of which one is rewritten, two quotes that close one cycle, and a kept ref whose
  text quotes a rewritten object. It also refuses what a rewrite never touches: a declared item or
  a private address in a header or a whole path, an original's ID in a path, a tag's name or a
  gitlink, a merge that embeds a signed tag, and an object that Git no longer writes. It names
  each quoted ID of decimal digits alone with a commit or tag that holds it; such a token is mapped
  in messages and prose and stays in any other file. An unclassified result in a tag message refuses
  by the scan's gap alone; `rebuild_tag_message_untransformable` is gone.
- **Breaking:** `ethos hook retire-supply` plans and releases only the consumer records whose
  repository path is absent. The options `--release-absent` and `--grace-days` are gone; call it
  without them, as the one mode left takes neither.
- `ethos publish --observe-hosted` tells a run whose failures can all come from a job that no runner
  took, as GitHub states in the job's annotation, apart from a failed one: the job, the run and the
  peer are `unacquired`, and the result is `unknown` with `hosted_run_unacquired:<peer>` instead of
  `block` with `hosted_run_failed:<peer>`.
- The format gates `source-format`, `markdown-lint` and `config-quality` list the repository once
  per report and ask Prettier's ignore file once, and `markdown-lint` takes its format verdict from
  the format gate's bulk path. No verdict changes; when a formatter refuses a file,
  `markdown-lint` reports the refusal alone instead of listing the drift found before it.
- Patch admission no longer refuses a reference that a documentation page showed at the baseline in
  a line that the patch leaves alone, so a native apply is not refused for old text. A line that it
  writes, and a pipeline, a script or a module as a whole, still answer for what they name.
- Not qualified by this release:
  - a receipted rollback from a declared pin and a pin followed across landings, each reported by
    the journey as `not_qualified`;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI and GitLab publication, which the target does not declare, and the Homebrew
    channel, which it does not qualify;
  - Windows x64, which the target does not declare.
- 0.3.0-beta.1 upgrades from 0.2.0. The command `ethos lane upgrade-from` reads 17 subjects on the
  releasing host at `a5f50b678`: all 17 pin 0.2.0; none names an unlisted release, no consumer
  record went unread and none is unrecorded. The release binding records `0.2.0` under
  `[release.upgrade_from]` as `attested-main` and keeps the earlier 0.2.0-beta.14 to
  0.2.0-beta.18 entries.

### Removed

- **Breaking:** `ethos lane repair-signature` re-signs an unsigned accepted commit only when
  `--corrections` names it, as `{"<commit>": {"resign": true}}`, with a backup and a reason. The
  option `--replacement` is gone. A recorded repair still continues without its request.
- **Breaking:** four migrations of local state that every governed repository has passed. An install
  no longer removes `ethos-runtime-python` or reports `legacy_runtime_locator`; it no longer
  migrates the first Lease table, which now reads as `incompatible` and needs the authorized reset;
  a version 2 runtime manifest no longer names its source; and host installations pinned before
  consumers were recorded are no longer planned for removal. Migration: a repository that still
  holds one of these shapes installs 0.2.0 first.

### Fixed

- The scan for a private peer's identity finds an item on a line with a letter that grows in lower
  case, such as `İ`. The redaction, the push check and the rebuild share it.
- The history rebuild's transform removes a declared trailer or closing paragraph with its line
  break, and with the blank lines above it when a blank line or the message's end follows. Before,
  every such message ended in blank lines. A kept trailer directly below a removed one keeps its
  separation, and a kept trailer that cites the paragraph's text stays whole.
- Rebuild readiness accepts an original that holds the marker of a declared span, host or path, as
  an earlier redaction writes it. A marker that no entry keys still refuses with
  `rebuild_original_marker`. Counts, witnesses and the record's version do not change.
- A full proof of a Work Lane ends with `candidate_base_stale` soon after its candidate moves past
  the lane's head. It used to ask only before its admission and then ran every gate for a head that
  could no longer land.
- A gate declaration with an empty policy, profile, toolchain, execution mode, evidence class, tool
  adapter, network policy, version source, asset class or dimension is refused, as the published
  gate schema already refuses it.
- A generator record without a SHA-256 digest admits no tracked script. A script that could not be
  read used to match a record whose digest was empty.
- `ethos lane prewrite` names the missing template heading beside every path that it closes; it
  named the path alone, and only `ethos status` told the heading.
- `ethos lane repair-paradigm` states in its summary how many edits it plans, how many gaps
  they repair and how many are left to judgment, also when the plan itself is moved out of a
  bounded result.
- An executed proof of a HEAD that already has an admitted proof of the same Commitment and policy
  reports that proof as `proven` instead of recording a second one, which publication read as
  `contradiction`. It asks before its gates, when it holds the proof slot and before it records, and
  only while the worktree and the index equal the commit. A HEAD whose proofs already contradict
  blocks with `contradiction` and names a new commit as the way out.
- Superseded lane retirement reports every reason for which proof admission refuses the HEAD, and a
  new commit as the way out of `contradiction`; it answered `proof_not_proven` for all of them.
- A dependency-audit input that cannot be read is reported as `dependency_audit_input_unreadable`
  with the operating system error's name; the reason held the file's absolute host path.
- An allowed format root without a trailing slash admits only that file. Today `.gitlab-ci.yml`
  also admitted `.gitlab-ci.yml.bak.yml`.
- Known defects that a release has repaired leave `defects/`: this release deletes
  `retire-supply-release-absent-ignores-grace-days` (the release of absent consumers accepted
  `--release-absent` and `--grace-days` and ignored the grace period; both options are gone).
  103 entries remain.

## [0.2.0] - 2026-12-23

### Added

- The product design contract gains a `CLI Surface` section, kept by its `cli-surface` anchor in
  `required_anchors`: `--help` prints help on standard output and exits 0, a usage error writes
  its reason to standard error and exits 2 (with `--json`, the refusal document goes to standard
  output), and each installed command answers `--version` with `<name> <version>` from the
  package's version source. The repository-work skill names per-language reference
  implementations as recommendations. No verdict changes.
- The release pipeline admits a stable version tag `vX.Y.Z`: the assembler accepts it and records
  its distribution version as the version itself, the publication step marks the GitHub release
  a prerelease only when the tag carries a prerelease suffix, and the hosted journey accepts a
  stable release tag for a rehearsal, for a published release and as a named predecessor.

### Changed

- A Work Lane's lifecycle commands carry no compatibility promise in 0.2.0: `ethos lane start`,
  `lease`, `prewrite`, `project`, `format`, `status`, `refresh-base`, `handoff`, `retire`,
  `archive-change`, `restore-accepted`, `repair-signature` and `repair-paradigm`. A named surface
  batch after 0.2.0 merges them into one public reconciler and their names change then; until it
  lands, the `next_action` a result names is the supported way to continue.
- ETHOS overrides `css-select` to 7.0.0 in `package.json`, so its locked tree resolves `domutils`
  4.1.2 instead of 3.2.2. svgo 4.1.0 required `css-select` ^6.0.0, which pulled `domutils` 3.2.2;
  five advisories published on 2026-12-22 (GHSA-42h4-gpjh-8xhf, GHSA-5pwf-qwq7-cwxj,
  GHSA-f3vc-4w2g-4762, GHSA-pvqx-4ghw-x6gp and GHSA-qx47-vpjg-465w) affect `domutils` up to
  4.0.2. `css-select` 7.0.0 keeps the `is`, `selectAll`, `selectOne` and `compile` exports svgo
  imports and requires `domutils` ^4.0.2. No verdict changes.
- The stable release 0.2.0 is cut on 2026-12-23, the day its acceptance chain completes, without
  a release candidate and without the 72-hour and 7-day adopter observation the distribution
  specification requires; DR-0053 waives that stage evidence for 0.2.0 alone under the owner's
  direction of 2026-12-22 23:38:26. The two gate rows that DR-0048 kept under work,
  `store-retention` (17 of 18) and `proof-output-scratch` (14 of 18), leave 0.2.0 by waiver and
  stay open rows for 0.2.1 beside the eight DR-0048 moved there.
- Not qualified by this release:
  - a receipted rollback from a declared pin and a pin followed across landings, each reported by
    the journey as `not_qualified`;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI and GitLab publication, which are not 0.2.0 preconditions, and the Homebrew
    channel, which 0.2.0 does not qualify;
  - Windows x64, which 0.2.0 does not declare.
- 0.2.0 upgrades from 0.2.0-beta.18, 0.2.0-beta.16 and 0.2.0-beta.15. The command
  `ethos lane upgrade-from` reads 19 subjects on the releasing host at `c965bd46f`: 15 pin
  0.2.0-beta.18, 1 pins 0.2.0-beta.16, 3 pin 0.2.0-beta.15 and 1 selects 0.2.0-beta.18; none names
  an unlisted release, no consumer record went unread and none is unrecorded. The release binding
  records the three it upgrades from under `[release.upgrade_from]` as `attested-main`.
- The copies run of 2026-12-23 proves the candidate on disposable clones of the 19 governed trees
  the releasing host reads, one host ticket each. 14 of the 18 trees proved directly pass with
  no gap; di-effect passes 18 gates with no gap, where it blocked at 0.2.0-beta.18;
  architecture-publisher, `ethos-film` and filmkit block with the same gap lists as their controls
  under the selected 0.2.0-beta.18 runtime; openai-responses-proxy blocks in its source-checkout
  form (10 gates, 7 gaps) and passes in its installed-runtime form (10 gates, no gap);
  web-ingestion-benchmark passes in both forms (16 gates, no gap). By gap code, across the 4
  trees that block: `gate_failed` 11, `gate_execution_not_proven` 11,
  `quality_obligation_unproven` 6, `gate_dependency_not_proven` 4. No tree reports a new
  required gap or a new refusal. A session other than the run's author read the result before
  the tag.

## [0.2.0-beta.18] - 2026-12-22

### Added

- The paradigm reports two reporting obligations that change no verdict: `screen-output` names a
  source file that writes to standard output outside the `[screen] modules` declared in
  `.ethos/profile.toml`, or prints a compact JSON document on standard output even inside one, and
  `structured-logging` names a file that writes to standard error outside them. Each gap reads
  `repository_paradigm_screen_output:<path>` or `repository_paradigm_structured_logging:<path>`.
  A declared `[screen] modules` entry that matches no tracked path is reported as
  `repository_paradigm_screen_output:.ethos/profile.toml`, naming the entry to remove or the module
  that writes the screen. The profile accepts a new optional `[screen]` section (`modules`: tracked
  paths or directory roots ending in `/`). The product design contract gains the Screen Surface
  standard and requires its anchor `screen-surface` in the design owner document of a governed
  repository; a document without it reports
  `design_canonical_owner_anchor_missing:screen-surface`. The Python, Go, JavaScript, JSX,
  TypeScript, TSX and Rust language rows declare the `screen_stdout`, `screen_stderr` and
  `compact_json` forms the scan reads; the `jsx`, `typescript` and `tsx` rows also gain the `tests`
  file patterns that `javascript` already had (`*.test.*`, `*-test.*`, `*_test.*`, `test-*`,
  `*.spec.*`), and the `ethos-repository-work` skill names both reporting obligations.

### Changed

- ETHOS declares `[screen] modules` in `.ethos/profile.toml` for the 25 tracked files that write
  screen output or structured log lines, and the JSON documents those tools print on standard
  output are indented by two spaces: 12 print sites, five in three `tools/ci` scripts
  (`ci_projection.py`, `delivery/acceptance/mcp.py`, `dependency_audit.py`) and seven in six Node
  helpers (four under `src/ethos/adapters/gates/` and
  `src/ethos/adapters/openspec/configuration.mjs`, `relocation.mjs`).
  `tools/ci/hosted_verification.py`, one of the declared modules, still prints its report
  compact on standard output and in its receipt file; the paradigm scan misses that print because
  its `compact_json` form reads only `json.dumps(` inside the write call, and the paradigm report
  reads no screen gap at the release head. No verdict changes.
- 0.2.0-beta.18 upgrades from 0.2.0-beta.17, 0.2.0-beta.16, 0.2.0-beta.15 and 0.2.0-beta.14. The
  command `ethos lane upgrade-from` reads 17 subjects on the releasing host at `1b51acfb3`: 1 pins
  0.2.0-beta.17, 2 pin 0.2.0-beta.16, 11 pin 0.2.0-beta.15, 2 pin 0.2.0-beta.14 and 1 pins
  0.2.0-beta.12, whose record names an unsupported release; no consumer record went unread. The
  release binding records the four it upgrades from under `[release.upgrade_from]` as
  `attested-main`.

### Fixed

- `ethos lane restore-accepted` returns an accepted ref that stands at an unattested local commit to
  its latest attested accepted head, recording one `effect:accepted-restore` Attestation before the
  move and admitting only that recorded move through the reference-transaction hook.
- The input key of a gate whose provider states its inputs now keys the mode and name of every
  committed path, and a symbolic link with its blob, for the eight stated providers in
  `gate-inputs.toml` (`configuration`, `docs-registry`, `markdown-lint`, `module-layout`,
  `openspec`, `prose`, `schemas` and `skill-portfolio`). Removing a file that a shipped page links
  to, or a package's only data file, changing a file's mode or retargeting a link now moves the
  key; a gate keyed by the whole tree keeps its key. A result recorded under the old key is not
  compared with the new one, so the first comparison of each stated gate after the upgrade reads
  `none` until a result with the new key is recorded. No verdict changes.
- The declared `help` payload budget is 64 KiB, the next 16 KiB step above the measured
  `ethos lane --help --json` result of 50,397 bytes, so the lane group help prints its commands in
  full instead of as a bounded result.
- A Git process ended by a signal now reports `git_process_signaled` with verdict unknown, checked
  or not. The check reads a negative return code, so it does not fire on Windows, where a return
  code is unsigned; `git_attributes._marks` still reads any Git error as no marks. Seven admission
  handlers let the error through instead of reading it as a refused patch or a scope reading, and
  leave the index and HEAD unchanged: `patch_admission.patch_admission`, `_profile_repair_identity`,
  `staged_artifact_admission`, `index_prewrite.index_patch_prewrite`,
  `staged_tree.staged_tree_scope`, `paths.check_write_paths` (through `_projection_outputs` and
  `_tracked_and_ignored`) and `current/resolution._resolve_without_workspace_intent`. A signalled
  `ls-remote` probe raises the error instead of reporting `ls_remote_failed` with a negative exit
  code; so do `is_repository_top` and `bound_documents` instead of returning False or an empty
  result. `remote_availability` and `remote_availability_not_probed` move from
  `ethos.adapters.repo.git` to the new module `ethos.adapters.repo.git_remote`. The gap code
  `git_process_signaled` is registered under owner `adapters.repo`.
- Before the tag, the candidate of this release was proved on disposable copies of the governed
  trees that the releasing host reads, one clone per tree outside every repository and one host
  ticket per proof. The host reads 20 governed trees, ETHOS itself and 19 others. At
  `e6263e7e3`, the archive head of this Change before its CHANGELOG and decision edits, 13 of the
  19 others pass with no gap: agent-rules, aigw-cli, architecture-publications,
  data-department-recruitment, data-department-work-guidelines, ddwg-film, dmgr, local-models,
  memory-ops, openai-responses-proxy-rust, rethinking-work, symphron and toolchain-management.
  openai-responses-proxy passes when proved from the candidate's installed runtime form (its
  `python-quality` gate needs an installed immutable ETHOS runtime; its control under
  0.2.0-beta.15 also passes). 4 block on gates of their own and report the identical list under
  the runtime each already accepts at the same head: architecture-publisher with 12 gaps,
  di-effect with 10, `ethos-film` with 8 and filmkit with 5. di-effect passes under its accepted
  0.2.0-beta.16 with 18 gates and no gap and blocks under the candidate with 10: the 2026-12-18
  change to the shipped common CI model renders the upload step's condition differently from
  di-effect's `ci.yml`, reported as `source_generated_bytes_mismatch`, and nine gate gaps follow
  it. That is one new required gap of a tree that passed its predecessor, which R14 does not
  except; DR-0051 waives it for this release alone, as DR-0049 did for 0.2.0-beta.17, and the
  tree's repair is a re-render on its own dev. web-ingestion-benchmark blocked at its dev
  `3185015` with 8 gaps, among them a required `controlled-web-ingestion-ci-projection` gate
  whose output was `generated projection drift: .github/workflows/verify.yml`; its control under
  its accepted 0.2.0-beta.14 passes with 16 gates and no gap. Its repair landed on its own dev
  (`058913fe4`): the tree pins 0.2.0-beta.17 and re-renders `verify.yml` from that model, and
  the copies run reads it there passing with 16 gates and no gap, as its control under
  0.2.0-beta.17 does. By gap code, across the 4 trees that block: `gate_failed` 12,
  `gate_execution_not_proven` 12, `quality_obligation_unproven` 5,
  `gate_dependency_not_proven` 4, `source_generated_bytes_mismatch` 1,
  `source_integrity_unproven` 1. Prepared by the session that prepared this release and read by
  another before the tag; the trees' own owners hold the gaps as their lanes' business.

## [0.2.0-beta.17] - 2026-12-20

### Added

- The paradigm reports two documentation forms that no gate read, each a reporting obligation that
  changes no verdict. `document-metadata-keys` names a page whose front matter holds a key outside
  the declared fields, or the declared keys out of order with `relations` last; a decision record's
  fields, now declared as `decision_fields` (`decision_id`, `decision_status`, `date`), count for a
  record only. `decision-record-form` names a record whose role is not `decision` (with the
  decision fields the docs registry then requires), a record without its day in `date`, a body
  status or date line, a path in the decisions directory that is neither a record nor its README,
  and a number without its index row.
- The paradigm also reports `positive-contract`, a reporting obligation that changes no verdict:
  it names, one gap per file, each tracked test file whose negated assertion names a quoted value
  that no other line of that file holds and no tracked file outside the tests and the history
  holds. Its repair names the line, the value and the positive restatement. Test-file names and
  negation forms for Python, Go and JavaScript are declared in `paradigm.toml`. The status
  guidance names `data.paradigm.reported_gaps` and `ethos lane repair-paradigm`, and the product
  design contract states the positive-contract principle.

### Changed

- **Breaking:** A lane write by a caller whose agent-runtime ancestor carries a session marker
  (`CLAUDE_CODE_HOST_SESSION_ID`) is admitted only when the Lease's holder binding names that
  session, not to any caller that presents the holder's reference. A Lease minted by
  0.2.0-beta.16 has no binding: such a caller is refused with `lease_binding_missing:<branch>`
  until the holder runs `ethos lane lease rebind` (preview, then `--authorize --apply`) or a
  takeover mints a new generation; `lane handoff transfer` mints the target's generation unbound.
  A caller with no derived identity is decided on its label, with `identity_basis` `declared`;
  when its process identity cannot be read, `identity_basis` is `unavailable` and a Lease that
  records a binding, readable or not, is refused with `lease_identity_unavailable:<branch>`. The
  state store gains a `lease_bindings` table and refuses an unreadable one with
  `state_schema_binding_table_incompatible`; the MCP server refuses a call when its process
  identity cannot be read. Codes retired: `lease_actor_mismatch`,
  `handoff_target_actor_mismatch`, `lease_reacquire_actor_mismatch`,
  `lease_takeover_actor_mismatch`, `lease_takeover_lease_unknown`. Codes added:
  `lease_binding_missing`, `lease_binding_mismatch`, `lease_binding_unavailable`,
  `lease_binding_unreadable`, `lease_holder_ref_contradicts_derived_identity`,
  `lease_identity_unavailable`, `lease_rebind_generation_drift`, `lease_rebind_raced`,
  `lease_rebind_ref_not_own_session`, `lease_store_unavailable`, `merge_operation_unavailable`,
  `state_schema_binding_table_incompatible`.
- The shipped common CI model `.config/ci/verification.cue` gives the generated GitHub verification
  job's upload step the condition `if: "${{ !cancelled() && hashFiles('<report_path>') != '' }}"`
  instead of `always()`, so a job whose earlier step failed or was cancelled no longer adds a
  second "no files found" failure; `if-no-files-found: error` stays.
- The shipped format-selection policy moves the ceiling of Python product source from 90,000 to
  95,000 line-equivalents. A governed repository observes neither number: the source budget judges
  a repository by the policy file of its own tree, so this one is ETHOS's own.
- The shipped Markdown lint floor's `openspec/**` override changes `MD049: { style: asterisk }` to
  `MD049: { style: consistent }`: one emphasis marker per document, so a governed repository whose
  `openspec/**` its own Prettier owns no longer has `markdown-lint` refuse the formatter's
  underscores; a document that mixes both markers is still refused, and a document that passed
  before still passes.
- A known-defect entry is added: a commit on a tree with several active Changes is attributed to
  an archived Change and reported as `archive_attested` with uncovered paths instead of refusing
  `openspec_active_change_ambiguous`; naming the intended Change in `ETHOS_CHANGE` avoids it.
- A known-defect entry is added: a Work Lane's diff that touches a path with a non-ASCII name is
  refused as `changed_paths_invalid`, because `committed_change_paths` reads `git diff --name-only`
  without `-z` while `git_environment` points `GIT_CONFIG_GLOBAL` at `os.devnull`, so
  `core.quotePath` keeps its default and Git C-quotes the name (for example `"\303\251.txt"` for
  `é.txt`), which `_valid_path` refuses for its backslash; two `git status --porcelain` reads of
  the same shape sit beside it (`dirty_provenance`, `working_content_changed`). Running the proof
  with the indexed overlay in its environment, as the reporting session reads it:
  `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.quotePath GIT_CONFIG_VALUE_0=false`. The gap
  disappears and nothing else changes; reported 2026-12-17 on 0.2.0-beta.15 and not reproduced
  here.
- A known-defect entry is added: current authority, landing, proof and the retained-topic rename
  read the state store outside a handler that catches `sqlite3.Error`, so a store that cannot be
  read escapes as an exception with no registered code, while the Lease commands name the same
  store as `lease_store_unavailable:<branch>`; found by reading the source, not reproduced yet.
- 0.2.0-beta.17 upgrades from 0.2.0-beta.16, 0.2.0-beta.15 and 0.2.0-beta.14. The command
  `ethos lane upgrade-from` reads 16 subjects on the releasing host at `f69e9c720`: 3 pin
  0.2.0-beta.16, 10 pin 0.2.0-beta.15, 2 pin 0.2.0-beta.14 and 1 pins 0.2.0-beta.12, whose record
  names an unsupported release; 8 consumer records could not be read and name no release. The
  release binding records the three it upgrades from under `[release.upgrade_from]` as
  `attested-main`.

### Removed

- Known defects that a release has repaired no longer stay in `defects/`: this release deletes the
  two whose repair it ships. `lane-write-identity-is-caller-supplied` is gone because a lane write
  no longer admits any caller that copied the Lease holder's reference (the Change
  `lane-write-lease-holder` ships the repair, which keeps label-only admission for a caller with
  no derived identity); `lease-actor-mismatch-names-no-handoff` is gone because the same Change
  retires `lease_actor_mismatch` and the refusal it named now offers
  `ethos lane handoff transfer`. 104 entries remain, and none is closed.

### Fixed

- A merge request refused as stale names what differs from the recorded request, for example
  `merge_request_stale:subject` when only `--subject` changed, and a replay names `head` or `state`
  when those differ; the refusal itself is unchanged.
- A store or process failure that used to escape as a traceback or a raw message is now a coded
  refusal: `lane_start_failed:<errno name>`, `lane_start_state_unavailable`, `hook_process_failed`,
  `hook_store_unavailable`, `handoff_import_lease_left_behind`, `pre_commit_index_unreadable`,
  `git_effect_index_unreadable`, `git_effect_status_unreadable`, `archive_operation_io_failed`,
  `lease_generation_unreadable`, `lease_reacquire_control_root_unreadable`,
  `lease_binding_unreadable`, `lease_commit_uncertain` and `work_lane_authority_malformed`. A Lease
  write whose commit cannot be confirmed reads `unknown` rather than `block` (`unconfirmed_gap`),
  and every state-store write transaction waits the declared `timeout.lock_seconds` once
  (`state_transaction`) instead of SQLite's five-second default per call.
- A history repair validates a replacement object that is already an ancestor of `old`, such as a
  corrected object shared with an earlier repair's lineage: validation reads that object on demand
  instead of refusing it as `history_repair_unselected_object_changed`.
- Commit range admission refuses a proposed history that introduces, beyond its accepted prefixes,
  an object a completed repair superseded (`commit_range_superseded_history:<commit>`), so a merge
  that re-imports a pre-repair lane history blocks before publication.
- A retirement that meets a busy or unreadable state store reports the registered
  `lease_store_unavailable:<branch>` gap and its `store_unavailable` diagnostic instead of letting
  `sqlite3.Error` escape as a traceback; the store's own message is never printed.
- `ethos publish` refuses two `refs/tags/` targets with `publication_target_ref_multiple`, because
  one publication effect has one source object and both tags would have moved to the first tag's
  object; two branch refs stay admitted.
- The pre-commit hook selects a native policy dependency's `HEAD:` or index blob by whether that
  dependency path is in `HEAD`, not by whether the policy file is, so a staged extend-chain file of
  a committed policy no longer fails with `pre_commit_native_policy_unavailable`.
- `Outcome.combine` takes its next action only from a part that carries the combined verdict, so a
  blocked result no longer inherits a passing part's action.
- `run_command` removes inherited environment names case-insensitively only on Windows; on POSIX
  a `remove_env` or `remove_env_prefixes` entry matches the exact variable name.
- A full proof waiting for its repository's proof slot reads `refs/heads/candidate/dev` afresh on
  each poll, so it ends with `candidate_base_stale` when another lane moves the candidate while it
  waits instead of running its gates on the stale head.
- A refusal of the proof's relocatable image source keeps
  `hook_runtime_interpreter_source_unavailable` first and carries its cause beside it:
  `hook_runtime_interpreter_framework_build`, `hook_runtime_interpreter_identity_mismatch` or
  `hook_runtime_interpreter_layout_not_copyable`, each with its repair. A checkout whose
  environment runs on a Python that cannot be copied, such as Homebrew's framework build, now
  names the cause and what to rebuild it on.
- The departing-state repair leaves an indented `Status:` example as written when it rewrites a
  page's visible claim, as it already left a fenced example.
- A page that opens with a UTF-8 byte-order mark now declares the metadata its author wrote to the
  docs registry, docs health and design integrity, and `ethos lane repair-paradigm` edits it as
  any other page while keeping the mark. The shared front-matter read drops the mark, as the
  paradigm's page reader already did; before, such a page read as missing its metadata.
- A next action that names a root, such as a landing, closeout, publication, lane status or
  abandonment step, quotes it as one shell argument, so a root with a space or another special
  character no longer renders a command that splits the path.
- `ethos host status` counts an earlier live ticket whose record cannot be read, as admission does,
  so a later ticket is listed as `waiting`, not `holding`.
- A refused lane write names the recovery step from the same reading of the caller's identity that
  decided its gaps, not from a second reading of the process table.
- A refused `ethos lane lease rebind --apply` reports no Lease, since the write it refused confirms
  none.
- The paradigm reads a CI step as one command when a `;`, `|` or `&` sits inside a parameter
  expansion such as `${NAME:-a;b}`, or when a GitHub `run: |` block opens with an empty line; both
  were reported as a required `inline-shell` gap.
- Before the tag, the candidate of this release was proved on disposable copies of the governed
  trees that the releasing host reads, one clone per tree outside every repository and one host
  ticket per proof. The host reads 17 governed trees, ETHOS itself and 16 others, and the 16
  others were read at `238b661b9`. 12 pass with no gap: nine directly (aigw-cli,
  architecture-publications, data-department-recruitment, data-department-work-guidelines,
  ddwg-film, dmgr, local-models, symphron and toolchain-management), openai-responses-proxy when
  proved from the candidate's installed runtime form (its `python-quality` gate needs an installed
  immutable ETHOS runtime, and its control under 0.2.0-beta.15 passes), and rethinking-work and
  web-ingestion-benchmark on a re-run with their own CI launch environment (an inherited
  `PYTHONDONTWRITEBYTECODE=1` and a host `cue` 0.18.1 ahead of the locked 0.18.0; their controls
  under 0.2.0-beta.15 and 0.2.0-beta.14 block with the same lists). 3 block on gates of their own
  and report the identical list under the runtime each already accepts at the same head:
  architecture-publisher with 12 gaps, filmkit with 5 and `ethos-film` with 8. di-effect passes
  under its accepted 0.2.0-beta.16 with 18 gates and no gap and blocks under the candidate with
  10: the 2026-12-18 change to the shipped common CI model renders the upload step's condition
  differently from di-effect's `ci.yml`, reported as `source_generated_bytes_mismatch`, and nine
  gate gaps follow it. That is one new required gap of a tree that passed its predecessor, which
  R14 does not except; DR-0049 waives it for this release alone, and the tree's repair is a
  re-render once 0.2.0-beta.17 exists. By gap code, across the 4 trees that block:
  `gate_failed` 12, `gate_execution_not_proven` 12, `quality_obligation_unproven` 5,
  `gate_dependency_not_proven` 4, `source_generated_bytes_mismatch` 1,
  `source_integrity_unproven` 1. Prepared by the session that prepared this release and read by
  another before the tag; the trees' own owners hold the gaps as their lanes' business.

## [0.2.0-beta.16] - 2026-12-17

### Removed

- Known defects that a release has repaired no longer stay in `defects/`: the release that ships a
  repair deletes its entry and names it in its changelog entry. This release deletes the six whose
  repairs it ships: `retirement-index-rewrite-test-timing` (two retirement tests assumed that
  `git status` always rewrites the index, and could fail when it does not; the Change
  `retirement-index-rewrite-fixture` closed it in this window),
  `active-change-markdown-refused-as-another-owners`,
  `closeout-two-next-actions-disagree-at-a-lane-root`,
  `retirement-root-form-answers-a-pass-branch-form-refuses`,
  `empty-git-directory-refuses-lane-retirement` and
  `template-drift-prewrite-paths-uncovered`. 102 entries remain, and none is closed.

### Added

- A plain push of an issue carrier's data passes: `refs/bugs/<64-hex>` and
  `refs/identities/<64-hex>` are one ref kind, admitted by the `pre-push` hook and
  `ethos hook ref-update` for a creation or a
  fast-forward to a declared peer when every commit they add has the tree the carrier writes and
  holds no protected peer identity. A deletion, a rewrite or any other shape under those namespaces
  stays refused, and ETHOS never publishes an issue ref.
- The paradigm declares the home of each documentation role that has one, as `role_home`, and the
  attached roles `index`, `template` and `history`, whose pages live with the pages they serve
  (DR-0044). `evidence` and `findings` live in `research`, and `progress` in `plans`. The paradigm
  refuses to load when a declared role has no place or two, when a role that is not declared is
  given a home or attached, when a home lies outside the seven role homes, or when a role home holds
  no role. No gate reads the table yet; a check planned after 0.2.0 will.
- The paradigm report names each resolver in use whose release-age setting differs from the
  repository's (`release-age`, a reporting obligation that changes no verdict) and shows each
  resolver's own exemption entries under `release_age_exemptions`.
- `ethos lane repair-paradigm --fill <obligation>` plans the repairs that a reporting obligation
  offers only on request. `--fill release-age` writes uv's and npm's release-age lines and names
  uv's relock, run under Mise's environment, as the follow-up; a name that offers none blocks with
  `repair_fill_unknown`.
- The parameter `supply.ethos_release_age_seconds`, a repository's wait after an ETHOS release: 0
  by default, at most seven days. `ethos lane repair-paradigm` shows it; a value above 0 is named
  and holds no release yet.
- The paradigm reports `pipeline-proof`: on each Forge a governed repository runs CI on, a job runs
  ETHOS's full proof (`ethos prove` or `-m ethos.cli prove` with `--execute` and `--full` and no
  other argument than `--host` or `--json`, written in plain words: no quote or escape, no expansion
  but a Forge expression within a word, and no operator but a redirection to a plain word) in a
  GitHub `run` step or in a GitLab job's own or inherited `script`, and a repository with no
  pipeline file is asked for one. The gap names `.github/workflows/`, `.gitlab-ci.yml` or
  `.config/ci/`, its repair names the common verification model `.config/ci/verification.cue`, and
  it changes no verdict; in a repository whose only gap it is, `ethos lane repair-paradigm` answers
  `report_only`. ETHOS reports its own two gaps until its CI runs the proof as a step of its own.
- Decision records may carry the form's four statuses. `accepted` and `rejected` are in force and
  keep the five sections; `superseded` and `deprecated` no longer govern and keep the sections they
  were written in; a `superseded` record names its successor in `superseded_by`, or blocks with
  `docs_decision_relation_missing`. The statuses are declared in the documentation paradigm, and a
  record that passed before passes unchanged.
- `docs/reference/commands.md` lists every command with its arguments and options, the hidden
  `hook`, `lane` and `release` groups included. `python -m ethos.surface.cli.reference` writes it
  from the command catalog through Cyclopts, and an architecture test fails when the page differs.
  `.gitattributes` marks the page `linguist-generated`.
- The Docs Registry report requires every installed page's navigation to resolve: an unresolved or
  unlabelled link is reported per page and href (`installed_navigation_unresolved`,
  `installed_navigation_unlabelled`) and an unknown target per path
  (`installed_navigation_unknown`), read from the wheel's own `packages`/`force-include` table; the
  full proof's navigation test is retired in their favour.

### Changed

- The page-length ceiling of the docs registry and of the repository audit no longer binds a page
  under the documentation root that a `.gitattributes` file of the worktree marks
  `linguist-generated` or `linguist-vendored`; a mark in the Git directory's own attributes lifts
  nothing. `ethos prove`, `ethos land`, `ethos status` and the `repository-audit` gate take the
  same tracked list and marks from one read, so each judges one page the same. The registry still
  reads such a page's metadata, title, command examples and links, and still reports it when it
  cannot be read.
- A known-defect entry is added: a lane venv built by `uv sync` on Homebrew's framework Python is
  refused by the full proof's `local-install-smoke` with
  `hook_runtime_interpreter_source_unavailable`, after most of the proof has run; a venv built on a
  relocatable interpreter avoids it.
- A known-defect entry is added: a pytest session whose `--basetemp` lies inside the checkout ends
  as an `INTERNALERROR` about a crashed worker with `no tests ran`, because the guard in
  `tests/conftest.py` calls `pytest.exit` in every worker, so the refusal it wrote never reaches the
  controller's summary. The gates are unaffected: they place their temporary root outside the lane.
- The release publication runs in a protected environment. Its model job declares the `release`
  environment, whose only reviewer is the repository owner and whose branch policy admits `main`
  alone, and the repository enables immutable releases: a published release's tag and assets no
  longer change, and a publication waits for the owner's approval before it starts; the approval is
  asked for only after the build legs have passed (`needs.release-platforms.result == 'success'`),
  so a failed build is not put to the owner. The `release-provenance` row's other parts are
  unchanged, and no governed repository's pipeline changes.
- A known-defect entry is added: in a loose Markdown list, Prettier writes a blank line before a
  fenced code block that follows a paragraph, and the list rule of `markdown-lint` and
  `source-format` removes it, so a repository whose own formatting gate runs plain Prettier fails
  one side or the other. The entry names the condition, what was reproduced with Prettier 3.10.2
  and the workaround; the repair waits for the shared rules' owner.
- A known-defect entry is added: a full proof waiting for its repository's proof slot reads the
  candidate once per invocation, so it never sees the candidate move and runs to the end on a stale
  base. The entry names the shared read, the observed wait of about 30 minutes, the reproduction and
  the workaround.
- `.config/checks/format-selection/policy.toml` gives the `official-openspec` row only
  `openspec/changes/*/.openspec.yaml` instead of the whole Change directory, sends its
  `format_check` to `ethos prove --gate openspec --json` instead of the gate that refused it, and
  removes the `rebuild-record` row because the TOML row already owns `rebuild.toml`. A Change's
  Markdown therefore leaves that owner for the repository's Markdown one.
- The shipped format-selection policy moves the ceiling of Python tests from 120,000 to 130,000
  line-equivalents. A governed repository observes neither number: the source budget judges a
  repository by the policy file of its own tree, so this one is ETHOS's own.
- The product-boundary gate reads a narrower surface: `docs/concepts/` leaves the product surfaces,
  and `docs/history/` leaves `HISTORICAL_SURFACE_PREFIXES`, which now names only
  `openspec/changes/archive/`. A page under `docs/history/` is therefore in neither list.
- A `source_format_other_owner` refusal for a path that has a declared carrier owner names that
  formatter and its check, as `format_owner` and `format_check`, and puts the check in its next
  action. A path the gate would format but a review excluded (vendored, generated, captured) keeps
  the bare refusal, as decision 4 of the gate's Change asked.
- 0.2.0-beta.16 upgrades from 0.2.0-beta.15 and 0.2.0-beta.14. `ethos lane upgrade-from` reads 14
  subjects on the releasing host at `cbb7985dd`: 9 pin 0.2.0-beta.15, 4 pin 0.2.0-beta.14 and 1
  pins 0.2.0-beta.12, whose record names an unsupported release; 7 consumer records could not be
  read and name no release. The release binding records the two it upgrades from under
  `[release.upgrade_from]` as `attested-main`.

### Fixed

- `ethos lane repair-paradigm` names a gap that blocks before one that is only reported, in its
  next action and under `report_only`. It named the first such gap in report order, so the repair
  of a reporting obligation such as `package-docstring` could stand before the gap that a verdict
  waits on.
- `ethos lane repair-signature --corrections` can repair a commit recorded as `Name <>`: a
  correction's `expected.email` may be empty, and it then selects only an identity whose recorded
  email is empty. A `replacement` keeps every rule it had, so a repair never writes an empty
  identity.
- ETHOS no longer writes `Name <>` itself. A lifecycle commit and the `commit-msg` hook refuse an
  empty effective author or committer email with `commit_author_identity_unavailable` or
  `commit_committer_identity_unavailable`, whether or not the commit policy constrains that role,
  and a release tag refuses an empty tagger email before it signs, with
  `release_tag_tagger_identity_unavailable`.
- Four refusals and continuations answer as they act: `ethos land --closeout` run from a lane root
  names a continuation that runs with the accepted root's own coordinates, and its other next
  action agrees; the root form of `ethos lane retire landed` projects the lane linked at that
  root, so it and the `--branch` form give one verdict for one lane; a `.git` beneath an ignored
  path no longer refuses a lane's retirement, because the content walk reads the ignored
  directories and refuses only a `.git` that Git carries; and a prewrite inside a Change whose
  artifact has template drift names that Change's missing template headings beside the coverage
  gap, as `ethos status` already did.
- When Git refuses `git ls-files`, the repository audit hands that answer on and falls back to the
  pages on disk, instead of judging no page and passing while the Docs Registry blocks; the bound
  path reader propagates a Git error rather than turning "not the top" and "could not tell" into
  one answer.
- Before the tag, the candidate of this release was proved on disposable copies of the governed
  trees that the releasing host reads, one clone per tree outside every repository and one host
  ticket per proof. The host reads 14 governed trees, ETHOS itself and 13 others, and the 13
  others were read. 10 pass with no gap. 2 block on gates of their own, architecture-publisher
  with 12 gaps and filmkit with 5, and each reports the identical list under the runtime it
  already accepts, 0.2.0-beta.14 for architecture-publisher and 0.2.0-beta.15 for filmkit, at the
  same head. aigw-cli blocked on its first run at `cbb7985dd` because its own osv-scanner query to
  `api.osv.dev` failed after its retries (`connection reset by peer`), and passed on a second run
  at `899b4369d` with the governed tree unchanged; openai-responses-proxy's `python-quality`
  gate needs an installed immutable ETHOS runtime, and the tree passed when proved from the
  candidate's installed runtime form. dmgr passes under its accepted 0.2.0-beta.15 with 21 gates
  and no gap and blocks under the candidate with 12: the new rule that checks an active Change's
  Markdown with Prettier reports the table padding of
  `openspec/changes/core-mutation-survivors/proposal.md` as `source_format_drift`, and 11 gate
  gaps follow it. That is one new required gap of a tree that passed its predecessor, which R14
  does not except; DR-0046 waives it for this release alone, and dmgr's maintainer has the
  whitespace-only repair on its own branch. By gap code, across the 3 trees that block:
  `gate_failed` 10, `gate_execution_not_proven` 10, `gate_dependency_not_proven` 4,
  `quality_obligation_unproven` 4, `source_format_drift` 1. Prepared by the session that
  prepared this release and read by another before the tag; the trees' own owners hold the gaps
  as their lanes' business.

## [0.2.0-beta.15] - 2026-12-13

### Removed

- **BREAKING**: `ethos land --release` no longer accepts `--tag`. The release request carries no tag
  field: the name always derives from the committed version, and the release next action no longer
  renders the option, so a reader is never handed a form the product refuses. An adopter whose own
  workflow still passes `--tag` has it refused as an unknown argument. The release build's three
  call sites derive the name from the committed version as well: Nox `build` and `install_smoke`,
  and `tools/ci/delivery/release_assets.py`, which takes the version file alone and to which the
  publication step passes `VERSION`.
- **BREAKING**: the agent guidance under `governance_context.agent_guidance`, which `ethos status`
  and a proof's detailed result carry, no longer has `sections`. Each reader role that the paradigm
  declares, now with `writing` among them, carries the whole page it reads, bound by its digest,
  and the page's count of non-blank lines as `nonblank_lines`; a session or tool that read
  `governance_context.agent_guidance.sources[].sections` finds no such field.
- **BREAKING**: docs health no longer checks that plans are reachable from a hand-kept plan index.
  The docs registry result drops `unindexed_plans` and the docs gate its `plan-discoverability`
  dimension; a reader of that field finds none.
- Known defects that a release has repaired no longer stay in `defects/`: the release that ships a
  repair deletes its entry and names it in its changelog entry, and the field `fixed_in` leaves the
  entry's form. The 16 entries repaired in 0.2.0-beta.12, beta.13 and beta.14 are deleted, and this
  release deletes the three it repairs: `blocked-proof-hides-reported-gaps`,
  `forge-accepted-history-with-foreign-unsigned-commits` and
  `publication-ends-unknown-on-one-failed-read-back`. 101 entries stay open.

### Added

- A governed repository may keep at its root the citation file that GitHub and the Citation File
  Format read there, `CITATION.cff`; the file stays optional.
- A Work Lane takes the accepted history of a declared publication peer through the product.
  `ethos lane refresh-base --strategy merge --source-ref refs/remotes/<remote>/<accepted branch>`
  names the peer's accepted branch as the checkout last observed it, when the publication
  declaration that the Lane's head holds before the merge reads and has no gap in that commit and
  the checkout configures that peer's remote; every other tracking ref stays refused with
  `merge_source_ref_invalid`, and a declaration, or a file that it names, that the merged history
  changes exempts nothing. The merge continuation no longer judges a commit that such a branch
  already holds, whichever source brings it, and judges every other commit as before. Until now the
  merge took a Work Lane ref alone and judged the peer's own history, so a peer history that holds
  a commit without a trusted signature, such as a Forge's merge commit, could not enter a Lane
  through the product. Each branch is still judged for itself: history that one peer accepted is
  introduced to another peer whose accepted branch lacks it and to any peer's release branch that
  lacks it, so a proof that runs the commit-range gate refuses while that branch is behind. DR-0041
  records the owner's ruling.
- A repository can set the ceiling of its README index, `index_nonblank_lines` under
  `[paradigm.size]` in `.ethos/rules.toml`: 100 non-blank lines unless set, lower at will, and
  higher up to 500 when `[paradigm.size.reasons]` states why, as for the page ceiling beside it.
  The shipped docs-registry standard names it. The paradigm also declares the seven role homes,
  the documents a repository requires, the anchors that its design-owner page holds and the
  metadata vocabulary. No gate enforces the role homes yet, and the other declared values are those
  the docs gates already applied, so no verdict changes.
- Every bounded result's `bound` carries `required_gaps_total`, the number of required gaps before
  the bound, and `omitted_gaps`, the number it left out.

### Changed

- The docs state vocabulary is the lifecycle, `canonical` and `archived`, and
  `relations.canonical_for` is retired, because the design contract's links own which page is
  normative. A page that still declares `active`, `planned`, `experimental` or `superseded`, or
  the retired relation, is reported as `document-state-departed` or `document-relation-departed`
  without blocking, and `ethos lane repair-paradigm` rewrites its state and removes the relation.
  The reader roles of the agent guidance change as well (see Removed).
- The shipped Docs Registry states what the documentation vocabularies mean: a page's state is its
  lifecycle, its role says what it is for, the first-level directories of a documentation home are
  the seven role homes, below which a repository keeps its own subjects, and the language variants
  of a document are siblings under one parent. DR-0042, in the source, records the decision of
  2026-12-10 that fixes the seven names for every governed repository. The shipped Product Design
  Contract names the paradigm as the declarer of the vocabularies' values. No gate reads the role
  homes or the language rule yet, so no verdict changes.
- Within one command, a repeated read-only Git query with the same repository, arguments and
  environment is answered from the first query's result instead of starting Git again. Any Git
  command with an effect ends the sharing, so a read after a write runs again, and nothing is
  shared from one command to the next.
- The product design contract states what ETHOS guarantees: the loop
  `status → plan → prove → land → publish` and its evidence. Every promise to a governed repository
  is a kernel guarantee, an extension, which rules and OpenSpec records carry and ETHOS neither
  enforces nor attests, or a product requirement; accepted text promises as kernel only what the
  product enforces. The five feedback requirements of `repository-governance` and the handoff
  procedure of `command-plane` are named as agent methods' rules, and "Publish Falls Back To Local
  CI When Remote Is Unavailable" is renamed "Remote unavailability keeps local readiness and claims
  no hosted result". A gap registry row names under `guards` the kernel requirements its code keeps,
  43 codes in all; the registry test refuses a title that no accepted requirement carries and a
  guarded code that no test file names. The 21 kernel refusals that no test named are named by one
  now: 18 by a new test that fails when its refusal is removed, 3 by an existing test.
- A known-defect entry is added: a Node package supply whose lock differs from the repository's is
  reported as a missing OpenSpec CLI, because the OpenSpec adapter catches the resolver's refusal
  as a `ValueError`. The entry names the cause, the mechanism and the workaround; the repair is
  separate work.
- A known-defect entry is added: a Work Lane ref deletion can be refused with
  `git_effect_cas_rejected` while the ref never moved, because that one code names every nonzero
  exit of the native ref transaction and one unreadable intent file in the directory every lane
  shares refuses an unrelated deletion. The entry names both carriers, what was reproduced and the
  workaround; the repair is separate work.
- The repository paradigm no longer restricts which license a governed repository grants. It
  names the license by one declared SPDX expression of SPDX License List or `LicenseRef-`
  identifiers, the `license` of `[project]` in `pyproject.toml`, else of `package.json`, else
  `license` under `[release]` in `.ethos/release.toml`, and it no longer judges the text of
  `LICENSE`: the MIT and Apache-2.0 templates, their digests and the holder check are gone. A
  missing, invalid or restated declaration is the new reporting obligation `license-declaration`,
  named in the audit without blocking; ETHOS declares `license = "MIT"` in its own
  `pyproject.toml`.
- The supply moves to the newest releases older than the 24-hour bound: npm overrides `glob`
  15.0.2 and `tar` 8.1.4, with the npm lock moved through its resolver (30 entries moved, one
  removed because `axios` 1.22.0 no longer depends on `proxy-from-env`) and `uv.lock` re-resolved
  through `uv lock --upgrade` (15 packages); Mise `uv` 0.13.12 → 0.13.13 and `vale` 3.29.0 →
  3.30.0, with the repository's minimum Mise version 2026.11.14 → 2026.12.4 and that release's
  four checked platform digests; and the Action `astral-sh/setup-uv` v10.4.2, pinned by commit.
  `cross-spawn` stays at 7.1.2 because 8.0.0 is an ES module that breaks its consumers, and
  `minimatch` 11.0.11 and `tar` 8.1.5 wait for the bound to lift. The CI supply image is rebuilt
  at the new supply and rebound by digest. The two npm-bundled advisories keep their acceptances,
  rebound to the moved lock. The distribution's runtime floors rise with the lock:
  `cyclopts>=5.7.3`, `fastmcp>=4.2.7`, `filelock>=4.3.3`, `semver>=3.2.1` and `uv>=0.13.13`.
- The Mise lock's Python moves from python-build-standalone build 20261110 to 20261201, still
  CPython 3.14.10, on its four platforms, each checksum equal to the release's published digest.
  Build 20261208 carries only 3.14.11 and waits for the fleet's next supply wave, which moves every
  repository to one build together.
- The known-defect entries under `defects/` open with YAML front matter instead of a `+++` TOML
  header, each value double-quoted and a long value folded, so no header line passes 100 columns.
  Five entries are added: an edit to an archived Change is not refused, the hosted artifact
  retention is written twice, no code reads a forge's branch protection back, the paradigm report
  opens a tracked pipe or link, and no YAML read is bounded in length.
- Fifteen known-defect entries are added, each read against the source: nine results whose next step
  or detail does not help (an archive refusal, a closeout with a diverged release mirror, a hook
  install's rollback, an interrupted proof, a Mise fallback backend, a push refused by a required
  check, the legacy-provider notes on ETHOS's own gates, a repair preview that its apply refuses,
  and the lane start help); two refused retirements (an empty `.git` directory, and a merged lane
  that keeps only its branch and an expired lease); two Markdown list fixes that change the
  rendering; a readiness tier that may run one gate per CPU outside any ticket; and a gate that a
  starter rule requires but a proof leaves out without saying so.
- Five more known-defect entries are added: an archive preview that passes on a stale base and
  names neither the staleness nor the repair it will need, a declared CI file path that the
  operating system refuses and that raises instead of reading as a gap, a plain Git merge in a Work
  Lane that brings commits nothing judged, write admission refusing a test's bare import of a module
  beside it that pytest's default import mode makes importable, and two retirement tests that assume
  `git status` always rewrites the index and can fail when it does not, on a loaded proof host or
  with `GIT_OPTIONAL_LOCKS=0`.
- The product design contract is split by reader task. The Adoption Contract
  (`docs/governance/adoption-contract.md`) and the Recovery Contract
  (`docs/governance/recovery-contract.md`) carry, word for word, the sections that adopting a
  repository and recovering its runtime read; the contract keeps the rest under its path and
  anchors, and all three pages wrap at 100 columns. `ethos status` names the new pages as the
  sources of the `adoption` and `recovery` reader roles, and the wheel and the sdist ship them.
- `ethos status` evaluates the repository paradigm in a repository with a valid profile and
  carries the report's verdict, required gaps, reported gaps and next action under `paradigm` in
  its `data`. Required paradigm gaps join `required_gaps` and the verdict, so a governed tree that
  fails the paradigm now reads `block` from `status`, where it read `pass` before; `prove`, `land`
  and `publish` already refused that tree. Reported gaps join neither, and a plain Git checkout is
  not evaluated. When a required paradigm gap is all that blocks `status`, its next action is the
  paradigm's repair. The per-file code ceiling decides from physical lines first and measures only
  a file that can exceed it; a file the measure cannot read is still reported at any size.
- A full proof reads three things before its first gate. When a planned gate runs the
  generated-artifacts provider, residue that the provider refuses, such as a `.pytest_cache` at the
  root, ends an executed full proof at once with the provider's own gaps instead of in the
  readiness tier, and a preview reports those gaps in a note without adding them to its own, so
  `ethos land` refuses nothing new. A work lane's valid Lease that ends before
  `timeout.admission_seconds` plus the longest deadline among the planned gates is reported as a
  note, and so is a bound Change with tasks, all done, that is not archived. The notes change no
  verdict, state or gap. A preview gapped only by `full_proof_requires_execute` names the residue's
  removal, the Lease renewal or the Change's archive, in that order, as its next action.
  `ethos lane archive-change` reads the Change's completeness from the same predicate, and
  `ethos status` spells its renewal hint from the same place as the proof.

### Deprecated

- The docs states `active`, `planned`, `experimental` and `superseded` and the relation
  `relations.canonical_for` stop being accepted after 0.2.0, when the two reported obligations
  `document-state-departed` and `document-relation-departed` become required.

### Fixed

- A proof that a gate failed now says why in the result itself. Each executed gate whose verdict
  is not `pass` carries a bounded excerpt of what its command wrote under
  `data.checks[].failure_output` — its stderr's lines before its stdout's, each line and the
  whole excerpt capped, naming the streams it drew on and how many lines it left out — and a proof
  that refuses for a quality obligation or a source change carries the same excerpts.
  `bound.failing` reuses the excerpt its check recorded, naming both streams, instead of reading
  the streams again; a passing or unexecuted gate carries no excerpt.
- A reviewed-content receipt for `lane retire abandon` binds the external Git index by the
  listing it stages, not by the index file's inode, size, times or byte digest, which Git
  rewrites whenever it refreshes its stat cache. A read-only `git status` between review and
  apply no longer refuses `retirement_content_drift` while the staged entries stay identical;
  a staged change after review still does. A receipt written before this build keeps its
  identity-and-digest binding and is compared exactly as before. Each admission still refuses
  an index that is not this user's regular file, and a process holding it open still refuses
  `retirement_content_in_use`.
- A runtime payload mismatch names what differs: the refusal `hook_runtime_payload_mismatch` now
  carries the runtime and the paths found unexpected, missing or changed, each list cut at 20 paths
  beside its full count, and an image whose only difference is bytecode carries the deletion of all
  its bytecode as the next action. `ethos hook install --runtime` reports them as its
  `contract_observation`.
- The docs registry no longer refuses a retained original that was checked out under a strict
  umask. Its mode verifies when group and others cannot write it, it carries no setuid, setgid or
  sticky bit, and it carries an execute bit exactly when its origin commit records it executable,
  so 600 and 700 verify as 644 and 755 do; any other mode keeps the `retained_origin` gap.
- A publication no longer ends unknown when one read of a peer fails for a moment. A peer read that
  exits non-zero is read again, after 2, 4 and 8 seconds, while each pause fits inside the declared
  Git bound (`timeout.git_seconds`); the first read that succeeds stands, and a peer that refuses
  every read is reported unavailable with the number of reads made. This covers the reads before
  and after each push and every listing of a peer's refs. A read that times out, cannot start or
  returns a malformed advertisement is not read again, and no push is repeated.
- An interrupt during a proof reaches its cancellation within a quarter of a second instead of
  when the running gate finishes, which could take as long as that gate's deadline. Owned process
  groups are still cancelled before the executor joins its workers, and an interrupted proof claims
  no pass.
- Adoption exit and the reclamation of runtime generations no longer defer with
  `adoption_exit_runtime_use_unknown` because one listed process names another process's
  descriptor, such as `/dev/fd/42`: that name is read as absent, as a name that does not exist is.
  Other failures to read the host still defer.
- A failed check's cause record carries the gate's own message: the leading diagnostic's error,
  else the first non-empty line of its stderr, else the first non-empty line of the check's own
  stderr, cut at 240 characters and marked when cut, and never a provider's JSON report. The
  refusals `gate_provider_source_mismatch` and `gate_execution_not_proven` name the head the plan
  requires, the commit that answered and the interpreter that answered, and the remediation table
  says what to fix for each.
- A proof refused for an unproven quality obligation carries `data.quality_obligation_detail`: for
  each unproven axis, the declared, observed, unclaimed and extra subjects. Its next action names
  that field and the evidence that must measure the unclaimed subjects, where it named
  `ethos plan --changed --json` before, and a blocked proof that reached its gates carries
  `openspec_lifecycle` and `changed_paths` as a passing one does.
- `ethos adopt --evolve-starter` repeats the repository's `VERSION` in the regenerated starter
  before it composes it, so a proposal no longer reverts the version in `pyproject.toml` or
  deletes `uv.lock`. A repository without the version file is refused with
  `starter_evolution_version_source_missing`; formation writes that file for every repository it
  forms, and the paradigm already requires it.
- A repository formed from the `python-library` starter meets the paradigm it is formed under:
  `ethos adopt` repeats `VERSION` in the generated `pyproject.toml` and writes `uv.lock`, locked
  offline with the product's own interpreter, so a new repository no longer reports the
  `version-source` and `module-lock` gaps that `ethos status` now blocks on.
- Before the tag, the candidate of this release was proved on disposable copies of the governed
  trees that the releasing host reads, one clone per tree outside every repository and one host
  ticket per proof. 14 trees were read. 7 pass with no gap. 7 block on gates of their own, and each
  one's gap list was read again under the runtime that tree already accepts, 0.2.0-beta.14, at the
  same head: all 7 report the identical list there. A first run found one tree that passes under
  0.2.0-beta.14 and blocked under the candidate on its generated CI workflow, whose only difference
  was the moved `jdx/mise-action` pin of the adopters' CI model; the model keeps the pin of
  0.2.0-beta.14, and that tree passes. No tree reports a gap that its accepted runtime does not
  already report. By gap code, across the 7: `gate_execution_not_proven` 16, `gate_failed` 16,
  `quality_obligation_unproven` 10, `gate_dependency_not_proven` 4,
  `quality_behavior_javascript_native_diagnostics` 3, `quality_behavior_javascript_tests_failed` 3,
  `quality_behavior_javascript_coverage_failed` 2,
  `quality_behavior_javascript_coverage_scope_incomplete` 1,
  `quality_behavior_native_execution_failed` 1. Prepared by the session that prepared this release
  and read by another before the tag; the trees' own owners hold the gaps as their lanes' business.
- 0.2.0-beta.15 upgrades from 0.2.0-beta.14 and 0.2.0-beta.12. `ethos lane upgrade-from` reads 15
  subjects on the releasing host: 14 pin 0.2.0-beta.14, 13 of them selecting it and 1 a
  development build of it, and 1 pins and selects 0.2.0-beta.12; 6 consumer records could not be
  read and name no release. The release binding records the two it upgrades from under
  `[release.upgrade_from]` as `attested-main`. The release keeps result schema 3.

### Security

- The product npm lock moves `css-what` from 7.0.0 to 8.1.0 by an override, because three moderate
  advisories name releases below 8.1.0: GHSA-4x64-245j-54h4 (a selector escaping its scope), and
  GHSA-2xp8-p559-r942 and GHSA-9j36-46c5-8qff (stack exhaustion on deeply nested selectors). It
  arrives through `svgo` 4.1.0, directly and through `css-select` 6.0.0, and no `svgo` release
  declares `css-what` 8. Releases through 0.2.0-beta.14 lock 7.0.0.

## [0.2.0-beta.14] - 2026-12-07

### Removed

- **BREAKING**: ETHOS no longer runs on Python 3.12 or 3.13. The distribution declares
  `requires-python` `>=3.14,<3.15`, where 0.2.0-beta.13 declared `>=3.12,<3.15`, and its source uses
  syntax that exists only from Python 3.14, so an installer on an earlier interpreter refuses the
  release. The repositories that ETHOS manages keep the versions that they declare, and the observer
  that a native attempt supplies to them declares `Requires-Python: >=3.9` (see Fixed).

### Added

- `ethos publish --observe-hosted --json` states a head's release rehearsal when
  `.ethos/release.toml` holds `[release.rehearsal]`: the newest dispatched run of that commit on
  the named peer that ran the `release rehearsal` verdict job, under
  `data.hosted_observation.rehearsal`, with the peer, its state (`passed`, `failed`, `running`,
  `missing` or `unknown`), its run and attempt, and the gap `release_rehearsal_unproven:<state>`
  for every state but `passed`. A dispatched run of the commit that has not concluded states
  `running`. An answer that cannot be used states `unknown` with its reason and a step for a
  person; only a GitHub peer has a reader in this release, so a peer on another provider states
  `unknown`, and so does a table that names no declared peer, without a forge read. The probe of
  a release tag states the rehearsal too; a probe of any other ref, a landing preview, a
  retirement and an apply read none. The paradigm reports under `release-binding` a `rehearsal`
  that is not a table, a table without a `peer`, one whose peer is not a declared `ci_cd` peer,
  and one that holds a key other than `peer`. The obligation `release-rehearsal` is listed as
  reporting, so the gap `release_rehearsal_unproven` moves no verdict, required gap or next
  action.
- The paradigm declares one changelog preamble sentence, and every governed changelog derives it
  instead of composing its own. `ethos adopt create` writes it into a formed repository's
  `CHANGELOG.md`. The paradigm report names a changelog whose preamble lacks the sentence or links
  a versioned Keep a Changelog or Semantic Versioning page; the obligation reports and does not
  block, so a repository fixes its own file. ETHOS's own preamble now carries the sentence.
- The paradigm declares one opening paragraph for every governed `AGENTS.md`: use the installed
  ETHOS product, follow the status result and its guidance, keep OpenSpec as the intent owner, and
  obtain a lane decision before writing. The paradigm report names an entry whose opening — the
  text before its first level-two heading — lacks the paragraph; the obligation reports and does
  not block, and a repository keeps its own heading and local sections around it. A formed
  repository's entry holds the paragraph because `ethos adopt create` writes it, and ETHOS's own
  entry now opens with it.
- The paradigm declares one set of common OpenSpec rules. They take effect through the native
  `openspec instructions` command, which injects an artifact's declared rules into the instructions
  it returns; ETHOS keeps them consistent and parseable and the native validator keeps the
  structure legal, while whether an author loads the instructions, and the prose's quality, are
  outside what ETHOS proves. ETHOS's own entry now says to run
  `openspec instructions <artifact> --change <change>` before writing an artifact.

### Changed

- The manifest, the lock and the ruff target move to Python 3.14; the release suite repeats once on
  Linux x64 instead of at 3.12 and 3.13; host conformance runs one leg per platform, so the full
  matrix and the push tier coincide; and 938 modules drop `from __future__ import annotations`,
  which 3.14's lazy annotations make redundant. A consumer of the distribution installs this release
  under Python 3.14, and the repositories ETHOS manages keep their own declared versions. The
  observer that a native attempt supplies for a Python runtime report is an observer wheel derived
  from this one, with its own interpreter line, so a session keeps the version its repository
  declares.
- The format check and the pre-commit hook lay a repository's Python out at the repository's own
  Ruff target, and at the paradigm's declared default where the repository declares none; the
  target of the shipped settings, now `py314`, decides no other repository's layout.
- The paradigm admits a path that already sits at its tool's canonical carrier, which it previously
  reported as a foreign configuration file.
- The gate router reads a provider's signature as forward references, so a provider whose
  annotation names a type imported only for type checking still runs under Python 3.14's lazy
  annotations; the fixture repositories seed the paradigm's formatter carriers at the paradigm's
  declared target instead of ETHOS's own, so a fixture that declares Python 3.12 no longer meets
  a py314 carrier from its own tree.
- **BREAKING**: `ethos land --release` derives its tag from the committed version. A release request
  that names no tag now creates the signed tag `v` followed by the version that `VERSION` holds,
  where an aligned mirror release used to validate without any effect; a request that names a tag
  keeps it only when it equals the derived name. Every release now runs the tag and changelog policy
  that only a tagged release ran, so a repository that declares no `v*` tag pattern, or whose
  changelog does not name the version, can no longer move a release ref without a tag. A repeat of a
  release whose derived tag already exists at the released head reports `unchanged`.
- A new proposal ref no longer counts the commits that its remote's release branch already holds.
  When an update creates a proposal ref, the commits reachable from the declared remote's release
  branch, read from the local `refs/remotes/<remote>/<release_branch>`, leave its introduced range
  and receive no verdict; every other introduced commit, the lane's own included, is validated in
  full. An adopter whose release branch holds history that its accepted branch never received
  therefore no longer meets `commit_signature_missing` or `commit_subject_invalid` for those
  commits. The range report names the excluded commit as `release_exclusion`, and a refused probe's
  read-only `git log` continuation adds `^<release_exclusion>`. An existing proposal ref, a new ref
  of another kind, and a remote without a readable release branch keep their whole range. The
  exclusion trusts the local ref: one behind its remote narrows it, one that holds more than the
  remote publishes widens it.
- The shipped Ruff policy holds the two observer modules at `py39`
  (`per-file-target-version`), so the layout and lint of the observer follow the interpreter line it
  declares, and it ignores `TC001` to `TC003` for `src/ethos/application`, `src/ethos/contracts`,
  `src/ethos/surface` and `src/ethos/adapters/repo/native_effect_attestation.py`, whose annotations
  are read at run time. Both settings name ETHOS's own paths.
- ETHOS's CI supply image moves uv from 0.13.10 to 0.13.12, and the GitLab pipeline binds the
  rebuilt image by its digest and source commit.
- The shipped format-selection policy moves the ceiling of Python tests from 115,000 to 120,000
  line-equivalents. A governed repository observes neither number: the source budget judges a
  repository by the policy file of its own tree, so this one is ETHOS's own.

### Fixed

- The observer a native attempt supplies for a Python runtime report is now a wheel derived from
  the invoking runtime's verified wheel: it holds only the Ruff and pytest observer modules and
  declares `Requires-Python: >=3.9`, so a session child on Python 3.9 to 3.13 installs and runs it.
  Its bytes are packed deterministically and stored by digest under `observers/<sha256>/` beside
  the package store; a managed repository changes nothing.
- The prewrite admits the removal of one empty regular placeholder from `openspec/specs/`, so a
  repository whose canonical specs root holds a `.gitkeep` can take its first change; a member
  with content, a directory, a symlink or any other path in the same patch derives no repair.
- The 0.2.0-beta.13 entry states that the embedded OpenSpec CLI moves from 2.0.0 to 2.2.0, that
  the lock adds eight packages, and that the tar override removes four of them again; those
  describe an intermediate step of the supply move that release contains, and the entry's other
  references to 2.2.0 describe that step as well. `v0.2.0-beta.13` records OpenSpec 2.3.0 in
  `package.json` and its lock, with `skills` 1.9.0 and the `tar` 8.0.4 override; the supply entry
  and its two companion entries sit in that section, where the release that contains them
  belongs. The published release page keeps its original text and carries a correction appended
  on 2026-12-05. Read the tag's package files for the exact package set; this entry and the page
  no longer restate a package count.
- `ethos land --release` reports `unchanged`, not `released`, when a tagless selection is already
  aligned or repeats a released request, in the preview and the apply alike, and hands back no apply
  continuation. A selection that names a tag or moves its release ref keeps `ready_to_release` and
  `released`.
- A release interrupted after its ref moved and before a linked worktree's index followed reports
  `ready_to_release` again, and its recovery apply finishes the worktree sync and replays the
  release's Attestation instead of reporting the release as done.
- A result over its payload budget keeps, for each entry that carries a native process failure, an
  inline excerpt: the failure's code, reason and command and its first 20 output lines, with the
  count of the lines left out. The complete failure stays in `bound.detail`.
- Before the tag, the candidate of this release was proved on disposable copies of the governed
  trees that the releasing host reads, one clone per tree outside every repository and one host
  ticket per proof. 14 trees were read. 5 pass with no gap. 9 block on gates of their own, and each
  one's gap list was read again under the runtime that tree already accepts, at the same head: 8
  report the identical list there, and the ninth, `di-effect`, reports it under 0.2.0-beta.13 as
  well, so the gap appeared between 0.2.0-beta.12 and 0.2.0-beta.13 and is not this release's. No
  tree reports a gap that its accepted runtime does not already report. By gap code, across the 9:
  `gate_failed` 26, `gate_execution_not_proven` 26, `quality_obligation_unproven` 12,
  `gate_dependency_not_proven` 9, `quality_behavior_javascript_tests_failed` 3,
  `quality_behavior_javascript_native_diagnostics` 3, `quality_behavior_javascript_coverage_failed`
  2, `quality_behavior_javascript_coverage_scope_incomplete` 2, `source_integrity_unproven` 2,
  `source_generated_bytes_mismatch` 1, `quality_behavior_native_execution_failed` 1. Read by the
  session that prepared this release; the trees' own owners hold the gaps as their lanes' business.
- 0.2.0-beta.14 upgrades from 0.2.0-beta.13 and 0.2.0-beta.12. `ethos lane upgrade-from` reads 15
  subjects on the releasing host: 3 pin 0.2.0-beta.13 on their accepted branch, 9 pin 0.2.0-beta.12,
  2 select 0.2.0-beta.12 alone, and 1 still pins 0.2.0-beta.11 while selecting 0.2.0-beta.13. The
  release binding records the two it upgrades from under `[release.upgrade_from]` as
  `attested-main`. The release keeps result schema 3.
- Known open defects are kept in `defects/`, one file each, with the earliest release known to have
  the defect and its workaround: 77 are open at this release's head, and three close with this
  release — `bounded-result-drops-native-failure`, `release-unchanged-reports-released` and
  `proposal-ref-refused-for-merged-release-history` — each with the repair read at the release
  head. `cancellation-test-socket-bound-too-tight` stays open: the bound change removes one cause
  and two of three loaded suite runs still failed after it.
- The product declares the peer that runs its release rehearsal: `.ethos/release.toml` holds
  `[release.rehearsal]` with `peer = "github"`, so `ethos publish --observe-hosted` states a head's
  rehearsal beside the release probe. An older runtime reports the table as an unknown key of the
  release binding, and no managed repository is asked to declare one.
- The paradigm's reporting list holds seven obligations: `agents-entry`, `changelog-preamble`,
  `identifier-source`, `release-rehearsal`, `package-docstring`, `retained-step-platform` and
  `staged-openspec-tree`. No obligation is armed, so each names its gaps and blocks nothing. As in
  the previous entry, no total of obligations is printed.
- The product design contract states that rules bind roles: legislator, author, verifier and
  approver are roles that a person, an agent or a team may hold, a record states each role's holder
  or that there is none, and keeping author and approver apart is a target. It also names the
  release binding as the map from branch names to roles; the product still reads no such map, and
  the names stay fixed (known defect `contract-maps-branch-names-product-fixes-them`).

## [0.2.0-beta.13] - 2026-12-05

### Added

- The hosted workflow rehearses a release before its tag. A dispatch with `rehearse_head` set to
  the ref's head, whose version has no tag yet, builds every release platform from that head
  under the release's identity, assembles the assets in a job that cannot publish, and runs the
  adopter journey on that assembly on Linux x64, Linux ARM64 and macOS ARM64, with the predecessors
  that `[release.upgrade_from]` records or, where the head records none, the previous published
  release. The job `release rehearsal` gives the verdict and fails for a dispatch at another
  commit. A rehearsal publishes, tags and lands nothing. `nox -s release_journey` takes
  `--rehearse <directory>` in place of `--tag`: the subject is the build leg's archive, admitted
  only by the digest that the run's checksum file lists for its published name and that the run's
  Mise declaration carries, and its class in the journey's receipt is `rehearsed`. The rehearsal
  refuses by name an untrusted head, a version that has a tag, an invalid changelog entry and a
  dirty or stale checkout.
- A repository adopted with only its release branch can create its accepted branch while the hook
  is armed. The reference-transaction hook admits that one creation when the branch is absent from
  the ref store of the checkout's own repository, the new value is the release head, the checkout
  is clean at that commit, no candidate branch exists, the head carries a readable policy source,
  and each declared remote has only Git's default fetch refspec and no tracking ref of the branch.
  A condition that cannot be read refuses, an entry that Git cannot resolve counts as present, and
  a caller that sets `GIT_COMMON_DIR` is refused. On such a release root `ethos status` names the
  creation as the next step, after a fetch where a remote is configured; before, it stopped at
  `candidate_branch_missing`. The creation needs no proof and writes no record; the first landing
  onto the branch is proved as every landing is.
- The preview of `ethos hook retire-supply --release-absent` names in `data.unread` each record
  whose consumer path is neither a directory nor absent, with the reason: `unanswered` for a place
  the host does not let it look at, `dangling_link`, or `not_a_directory`. Such a record stays and
  is never planned. The cleanup that ends `ethos hook install` names such a consumer in `unread`
  too, and one whose selection it could not read as `selection_unread`. The entry of
  0.2.0-beta.12 stated these lines, which that release does not have.

### Changed

- **BREAKING**: ETHOS supports macOS and Linux only. No release from this one on publishes a Windows
  archive or a Windows wheel: the published platforms are `linux-x64`, `linux-arm64` and
  `macos-arm64`, each required. The product keeps one path, the POSIX one; the gap codes
  `git_object_trust_anchor_observation_unavailable`, `hook_launcher_platform_invalid`,
  `native_node_archive_members_invalid`, `native_security_api_missing` and
  `unsupported_access_entry` leave with their only producers. Each entry (the `ethos` console,
  `python -m ethos.cli` and the Git hook entry) refuses any other host with
  `host_platform_unsupported:<platform>` before it reads the repository. What a governed repository
  meets at its bind:
  - A Mise pin that lists `windows-x64` or `windows-arm64` for ETHOS's archive: an upgrade by
    `ethos lane repair-paradigm --pin` replaces the table with the release's bare entry, so the
    rows leave with it. For a table written by hand for this release, remove the rows and, in
    `mise.lock`, the Windows platform entries of `http:ethos`, then run `mise lock`. With the rows
    removed from the table alone, `mise lock` refuses to replace the locked Windows entry; rows
    left in place still lock and install, but name a Windows archive that does not exist.
  - A retained CI step whose record names the platform `windows` is still retained and is reported
    as `repository_paradigm_retained_step_platform`. A later release, no earlier than the next,
    reads such a record as incomplete, so remove the platform, or the entry with its step.
  - A pipeline declaration that names the runner system `windows` no longer compiles against the
    common CI model.
  - Release assembly takes one list of hosts (`--hosts`) and refuses a leg that carries another
    machine's runtime with `release_assets_distribution_mismatch`.
- The adopter journey decides the rollback after a declaration repair. After the retained upgrade
  and its repair, the successor's console, from the repaired lane, selects the predecessor that
  the repository holds as its rollback, and the receipt's `rollback_after_declaration_repair`
  records what the product decided: `admitted`, with the selection returned to the successor, or
  `refused`, with `runtime_rollback_declaration_repaired` and nothing changed. It held
  `not_qualified` before. Two limits stay not qualified, each by its own key in the same receipt:
  `receipted_rollback`, a receipted rollback from a declared pin, and
  `pin_across_landings`, a pin followed across landings. The install smoke keeps
  `not_qualified` for this rollback, which it does not run.
- Each governed repository declares its own Python version. The paradigm no longer fixes 3.12: a
  `pyproject.toml` declares its lower bound as any one `>=` clause of `requires-python` that names
  a version, and the Ruff carrier declares a `target-version` of its own, still repaired with
  `py312` while absent. When the shipped and the repository's Ruff settings render a Python file
  differently, the format check renders it again at the carrier's target and accepts it when the
  two then agree. Nothing that passed before is refused.
- The CI model that adopters render their workflows from pins `jdx/mise-action` v5.3.0 (was
  v5.2.7). The inputs the model sets, `version`, `install` and `cache`, keep their meaning, and the
  action still runs on Node 24; v5.3.0 adds the input `mise_env`, which the model does not set. A
  repository whose GitHub workflow is a projection of the model keeps its old file until it
  regenerates it: in the lane that binds this release, `ethos lane project --json` previews the
  one-line patch and `ethos lane project --patch <file> --apply --authorize --expect-head <head>`
  writes it; until then `ethos lane project --check` refuses the drift.
- ETHOS's own tree requires Mise 2026.11.14 (was 2026.11.9) and holds its three resolvers to a
  24-hour release age: Mise's `minimum_release_age`, uv's `exclude-newer` and, through the
  environment Mise gives each command, npm's `min-release-age`. A developer's own `~/.npmrc` is
  still read. The packaged product reads none of this for a governed repository, whose own Mise
  configuration is unchanged.
- This repository's audit policy no longer accepts its two picomatch copies, the 4.0.5 that npm
  12.2.3 bundles and the 2.3.2 that markdownlint-cli2 reaches: GHSA-fc5q-39xc-vjpf, the advisory
  they answered, was withdrawn, and the native audit no longer reports it. The acceptances of the
  glob 13.0.6 and minimatch 10.2.5 that npm bundles, which expired at the start of 2026-12-03 in
  0.2.0-beta.12, are renewed through 2026-12-16 and follow the lock to the OpenSpec move below and
  to the cross-spawn and tar overrides under Security. Three
  advisories of 2026-12-01 (UTC) name copies in that bundle and have no acceptance,
  GHSA-qxr8-q827-836c for that glob, GHSA-c859-jr93-m5j4 for that minimatch and GHSA-25mm-r35j-6hgm
  for its tar 7.5.22: while npm 12.2.3 is the registry's latest, the audit reports them and does not
  block on them.
- The package requires uv 0.13.10 or later (was 0.13.8), and the native tools that the product locks
  for every consumer take Grype 0.122.1 (was 0.122.0) and Vale 3.29.0 (was 3.27.0); each is its
  latest stable release. uv's Mise pin, its Python lock entry, the floor of its requirement and the
  CI supply image's base move together, as the notes of 0.2.0-beta.11 said they would: uv stayed at
  0.13.8 because the Windows executable of 0.13.9 carries no dependency data, and no Windows runtime
  remains. The hosted workflow's uv steps take the new pin.
- The embedded OpenSpec CLI moves from 2.0.0 to 2.2.0, its latest stable release, in `package.json`
  and the npm lock, which adds eight packages; the tar override under Security removes four of them
  again. An adopter sees two changes. A Change whose MODIFIED requirement grows past 500 characters,
  which the full proof already refused at archive readiness with
  `openspec_archived_requirement_invalid:<change>:<spec>:<requirement>`, is now refused earlier by
  OpenSpec's own validation, with `openspec_validation_failed:change:<change>`, and `ethos status`
  shows it before the proof. And `.agents/skills/.openspec-target` keeps no skill as the user's in
  OpenSpec 2.2: when it lists a tool, every OpenSpec skill package under the Skills root is
  OpenSpec's, now including one named `openspec`, a skill that 2.2 adds.
- On macOS and Linux, a trust-anchor file or directory whose permissions ETHOS cannot restrict to
  the current user is refused with `git_object_trust_anchor_protection_failed:<reason>`; before,
  the operating system's error was raised as it came.
- In a run of gates, each gate that makes a scratch directory of its own makes it inside the
  run's scratch root, which carries the owner mark where the run declares an actor and holds a host
  ticket, and which is removed with the run's runner, or when the process exits at the latest.
  Outside a run of gates the directory is still made under the temporary root. Before, six gate
  adapters made theirs directly under the host's temporary root, named by a product prefix and by
  no owner.
- The gap code `schema_retired` leaves with its only producer: the schema check no longer refuses
  a repository that holds the retired `system/schemas/kernel/capability-profile.schema.json`.
- The product design contract states that rules bind roles: legislator, author, verifier and
  approver are roles that a person, an agent or a team may hold, a record states each role's
  holder or that there is none, and keeping author and approver apart is a target. It also names
  the release binding, `.ethos/release.toml`, as the map from branch names to roles, with
  `work/*`, `proposal/*`, `dev` and `main` as the default names. The product still reads no such
  map, and the names stay fixed (known defect `contract-maps-branch-names-product-fixes-them`).
- 0.2.0-beta.13 upgrades directly from 0.2.0-beta.12. `ethos lane upgrade-from` reads 14 subjects
  on the releasing host, and every one has selected that release: 12 pin it on their accepted
  branch and 2 select it alone. 6 consumer records could not be read. The release binding records
  the set under `[release.upgrade_from]`. The hosted journey upgrades from 0.2.0-beta.12 on macOS
  arm64, Linux x64 and Linux arm64. The release keeps result schema 3.
- Before the tag, the candidate of this release (`1018883ab`) was proved on disposable copies of
  the governed trees that the releasing host reads, by a reader other than its authors. 14 trees
  were read; that count is the reader's own and was not reconciled with the 14 subjects tree by
  tree. The proof previews of all 14 equal those under 0.2.0-beta.12 in verdict, state, gate count
  and gap codes; only the plan digest differs. A full proof passed on 12. Of the other two, one has
  no accepted branch and was read by an evidence preview only, and one, whose own `dev` holds a
  drafted Change, previews five gaps, the same five that 0.2.0-beta.12 reports. 11 of the 12 full
  proofs ran the candidate from its source environment rather than the built runtime. In those
  copies the reader found no gate that declares `python-runtime-json` and no file that reads the
  observer wheel's environment variable, and so judged that they do not need the wheel; it did not
  read the tools that their gates call outside the copy. One full proof failed once on a timing
  assertion (0.561 s against a limit of 0.55 s) while the host's load was about 8 to 9, and passed
  when repeated; the cause was not established. Two other runs stopped on the reader's own launch
  environment, which the reader then corrected. New required gaps against 0.2.0-beta.12: 0, for
  every code. New refusals: 0.
- The paradigm's reporting list holds four obligations: `identifier-source`, `package-docstring`,
  `staged-openspec-tree` and `retained-step-platform`, which enters with this release. No
  obligation was armed. One gap code enters, `host_platform_unsupported`, with the removal of
  Windows; six leave, the five named with that removal and `schema_retired`. As in the previous
  entry, no total of obligations is printed.
- The release gate's rows by state at this release's base (`dev` at `1018883ab`): of 43 rows, 20
  have landed, 3 have their first slice landed, 4 are active, 1 is drafted and 15 are open. Of the
  nine rows of this beta, `release-rehearsal` landed; `fast-tier`, `gate-environment` and
  `rollback-after-repair` landed their first slice; `store-retention`, `proof-output-scratch` and
  `rehearsal-admission` are active; `release-provenance` is open; and `residue-class` left 0.2.0
  under DR-0035 on 2026-12-03.
- Not qualified by this beta:
  - a receipted rollback from a declared pin and a pin followed across landings, each reported by
    the journey as `not_qualified`;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI and GitLab publication, which are not 0.2.0 preconditions, and the Homebrew
    channel, which 0.2.0 does not qualify.
- Known open defects are kept in `defects/`, one file each, with the earliest release known to
  have the defect and its workaround: 76 are open at this release's head, 13 of them entered since
  0.2.0-beta.12, and one open entry was narrowed to macOS and Linux under a new name. Four close
  with this release: `closeout-refuses-pre-adoption-release-mirror`,
  `retag-preview-ready-on-unborn-checkout` and `picomatch-advisory-unfixed` by the changes stated
  here, and `host-leave-refused-while-a-reader-has-the-file-open-on-windows` with Windows.
- The tool supply moves to the newest stable release older than the 24-hour bound: npm pins
  `@fission-ai/openspec` 2.3.0, `eslint` 10.16.0, `globals` 17.15.0, `markdownlint-cli2` 0.24.2
  and `prettier` 3.10.2, the `glob` override 15.0.0 and `minimatch` 11.0.10, 31 Python lock
  packages (including cryptography
  51.0.0, uvicorn 0.55.0 and ty 1.0.0), and Mise's node 26.14.0, uv 0.13.12 and cue 0.18.0. The
  cross-spawn override stays 7.1.2 because 8.0.0 is an ES module its consumers call as a CommonJS
  function; tar stays 8.0.4 until 8.1.2 leaves the bound on 2026-12-04T20:35Z; python stays 3.14.10,
  inside the supported 3.12–3.14 line.
- `.config/ci/verification.cue` drops five unused old-style label aliases (`[Name=string]`) that
  cue 0.18.0's language version rejects, so the common model compiles unchanged at the new
  version; the drift fixture in `tests/architecture/test_ci_provider_projections.py` now derives
  its injected version from `.config/mise/config.toml` instead of a literal.
- The quality fixture declares the repository's 24-hour release age in its `[tool.uv]`, so its
  lock records the relative cutoff that `uv sync --locked` in the supply image recomputes; a lock
  recorded from a command-line cutoff made the image build refuse it.

### Fixed

- `ethos land --retag` re-creates a release tag from the accepted branch's head as well as from its
  mapped commit: a tag is planned when the asking checkout's head is the mapped commit, or is the
  accepted branch's head with the mapped commit among its ancestors. Any other checkout, an unborn
  one included, is refused with `release_retag_checkout_unrelated` at the preview as at the apply;
  this closes the known defect `retag-preview-ready-on-unborn-checkout`, whose preview answered
  `ready_to_retag`. A batch of tags on different commits is planned and applied under one plan
  digest and bound to the head it was asked from, so a checkout moved during the batch stops the
  next tag before its ref moves. A batch that a refusal stops reports its moved tags under
  `planned`, each with its receipt, and the rest under `refused` with the refusal's gaps.
- The JavaScript behavior gate no longer refuses a raw coverage file that holds a negative count.
  V8 counts the runs of a block in a signed 32-bit integer that wraps, so a block that ran `2**31`
  times or more in one test process is recorded with a negative count, and the gate blocked such
  a proof with `javascript_native_coverage_invalid`. A count is now any integer, and a script ran
  when one of its counts is not zero. What stays: c8 reads the raw files as Node wrote them and
  counts a branch whose count is negative as not covered, so its branch figure is one branch low
  for each wrapped block, and never too high.
- An accepted closeout no longer refuses a declared `accepted_ff` release mirror that stands at a
  commit made before the adoption, beside the accepted line. The closeout moves the accepted
  branch and the release branch to the candidate in one ref transaction; the identity of the
  mirror's pre-state was asked of the accepted head before that transaction, which does not
  descend from it, so the closeout blocked with `repository_historical_identity_invalid`. A
  current effect that itself fast-forwards the accepted branch to a head that descends from such a
  pre-state now reads it under the accepted identity, and every other revision of the effect still
  has to agree with that identity. The candidate has to hold the release branch's history first;
  without it the mirror policy answers `release_mirror_diverged`. What stays refused: a pre-state
  whose history carried the profile, a history too shallow to show that it never did, and a
  current effect that moves the mirror alone or moves both branches to a head that leaves the
  accepted line. A Lane that merged release-branch history with unsigned commits still cannot
  publish its proposal ref (known defect `proposal-ref-refused-for-merged-release-history`).

### Security

- The product npm lock moves cross-spawn from 7.0.6 to 7.1.2 by an override, because
  GHSA-ghv9-86vm-4v8m (critical) names 7.0.6: on Windows it let a command injection through when it
  started a batch file. OpenSpec 2.2.0, its latest release, pins 7.0.6 exactly; ESLint and
  foreground-child accept 7.1.2. ETHOS does not run on Windows, and on macOS and Linux the two
  versions start a process the same way. Releases through 0.2.0-beta.12 lock 7.0.6.
- The Python lock moves `semver` from 3.1.2 to 3.2.0, and `pyproject.toml` declares `semver>=3.2.0`,
  because GHSA-3qgw-g8j9-rcg4 names 3.1.2: `Version.bump_build()` searched build metadata with a
  regular expression that backtracks without bound on a long identifier without a digit. ETHOS
  calls that function nowhere. With the move, a version text of more than 255 characters is refused
  as invalid. Releases through 0.2.0-beta.12 lock 3.1.0, 3.1.1 or 3.1.2, each of which the
  advisory names.
- The product npm lock moves tar from 7.5.24 to 8.0.4 by an override, because GHSA-25mm-r35j-6hgm
  (high) names every tar from 7.5.22 to below 8.0.0: its synchronous extraction never completes once
  an entry has failed. `skills` 1.8.1, which OpenSpec 2.2.0 pins, declares `tar ^7.5.22`, and so
  does `skills` 1.9.1, its latest release. `skills` extracts asynchronously, and with its options
  tar 8.0.4 extracts a test archive as tar 7.5.24 does. No release locks tar 7.5.24: it entered the
  lock with OpenSpec 2.2.0. The npm that every release tag locks bundles tar 7.5.22, which the
  advisory also names and an override cannot reach.
- The product npm lock moves `dompurify` from 3.4.18 to 3.5.1 by an override, because
  GHSA-hrxw-jjj6-2g2j (high) names releases below 3.5.0. The advisory appeared after the
  dependency gate last passed, at `b0d2c79e` on 2026-11-30, and the finding, which a stable
  release fixes, would stop the release audit at the tag. `@allurereport/web-commons`, which the
  Allure report tooling brings in, declares `dompurify ^3.4.17` and accepts 3.5.1. Releases
  through 0.2.0-beta.12 lock 3.4.18, which the advisory names.

## [0.2.0-beta.12] - 2026-11-28

### Added

- The result of `ethos prove --readiness --execute` gains `data.unexamined`, which names what the
  run did not examine and refuses nothing. `gates` repeats the gates not run. On a Work Lane,
  `tests` maps each Python test that reads a path committed since the candidate branch to its
  reason: the test changed, a changed `conftest.py` is above it, it imports a changed file or a
  file that imports one, its text names a changed path, or it stages the package and the wheel's
  `force-include` table carries the path. `unread_paths` lists the changed paths that no test
  reads. `forge_only_sessions` lists each Nox session that a step of the pipeline files asks for
  and no planned gate's command does, with its jobs. A part that cannot be read is named under
  `unavailable`. The selection is a lower bound read from tracked text; ETHOS runs none of the
  tests, and a passing readiness run is neither the full proof's pass nor the Forges' pass.
- An executed `ethos prove` result states what its declared commands inherited from the launch,
  in `summary.environment`: the mode `inherited`, the count of variables, the count beside the
  product's list of kept names, the classes of credential among them, whether the locked
  toolchain was read, the locked tools that the launch path resolves outside their locked
  install, and the section and variable of each key of the Git configuration overlay. It holds
  names, classes and counts, and no value. Each check of a declared command names its
  `executable` and its `supplier`: `declared`, `locked`, `host-baseline`, `launch-path` or
  `unresolved`. No gate child's environment changes, and no verdict, gap, exit code or
  Attestation. The product design contract now states that ETHOS does not confine a declared
  command.
- An executed proof run with a frozen source gives each gate that executed an input key and
  records the run under `gate-results/` in the Git-common store. No gate is skipped: every gate
  still runs, and its verdict is compared with the earlier results of the same key. The result
  names the record and counts the comparisons in `data.gate_inputs`, and a differing earlier
  result is the note `gate_input_mismatch`, which changes no verdict, required gap, proof
  artifact or Attestation.
  The record also names the committed files that a stated provider opened outside its statement
  and the count of effective lines in the Git directory's local attributes file.
  `ethos hook retire-records` retires these records under the record floor.
- The preview of `ethos hook retire-records` reports what the store holds. `data.store` gives,
  for each top-level name of the Git-common store, the regular files, their bytes and the
  directories it could not read, with the time of the read; no link is followed.
  `summary.budget` gives the bytes of the directories that record retirement owns against
  `retention.status_bytes` (1 GiB), as `within` or `over`, with the count of the places that the
  read could not reach; a row that missed a place is `unread` unless the bytes that were counted
  already exceed the budget, and is never `within`. The preview of `ethos hook retire-supply`
  reports the host store's installations the same way against the new parameter
  `retention.host_bytes` (4 GiB). A budget only reports: a row that is over or unread changes no
  verdict, exit, required gap or next action, and no command refuses for bytes.
- `ethos hook retire-supply --scan <root> --release-absent --json` previews the consumer records
  of the host store whose repository path is absent, with the installation each one holds and its
  bytes. Only `--expect-plan <digest> --apply --authorize` releases them. The release unlinks
  records and removes no installation; its result names `ethos hook install`, whose cleanup
  retires an installation that no record needs. Only the host's answer that no entry exists counts
  as absence: a place it cannot look at is never planned. With the switch, `--grace-days` is
  accepted and has no effect, a known defect of this release. A repository at a scanned root that
  names an installation is recorded as its consumer first, so a moved repository keeps what it
  selects. This closes the known open defect of 0.2.0-beta.11 that no command releases an absent
  consumer. Without the switch the command plans and applies what it did.
- `ethos prove --execute` reports what its gates left in the lane as `data.footprint`: the files
  and bytes that appeared or changed under the evidence and artifact homes of the artifact
  topology, the new names under `build/runtime/work`, and each new nontracked root, read before
  the first gate and after the last. It is empty when nothing appeared, and a lane that cannot be
  listed reports why. The report changes no verdict, exit or required gap. It does not see a
  write inside a root that Git lists whole, such as an environment or a tool cache.
- A gate's declared command may name `{scratch}` in an argument: the scratch directory of its run
  of gates. The first command that names it makes the directory under the temporary root, every
  command of the run receives the same one, and it is removed with the run. The gate's identity
  keeps the placeholder, and a command that does not name it is launched as before. A command
  that already held the literal text `{scratch}` in an argument now receives the directory in its
  place. A runtime that does not read the placeholder passes the word through, so a registry
  names it only once every runtime that proves the repository reads it.
- The paradigm's tool catalog admits sqlfluff, with the carrier
  `.config/checks/sqlfluff/.sqlfluff`. A gate that runs the tool may declare `sqlfluff` among its
  tools; the carrier is then a source of that gate and the only tracked file named `.sqlfluff`.
  Without the row, a repository's own sqlfluff policy file under `.config/checks/sqlfluff/` was a
  configuration-carrier gap that none of its declarations closed; a policy file of another name
  there is still that gap, and a `.sqlfluff` in another directory under `.config/checks/` is a
  configuration-owner gap whose repair names the carrier. The row admits one carrier and adds
  no refusal, and ETHOS runs no sqlfluff gate. The configuration reference states the carrier,
  its binding flags, and how sqlfluff, Ruff and coverage.py resolve the relative paths of an
  explicit configuration file.
- ETHOS's known defects are recorded in its repository, one Markdown file each under `defects/`,
  with the fields `title`, `state`, `since`, `fixed_in` and `workaround`. 73 entries enter with
  this release: 65 are open, and the 8 that are closed are repaired in it.

### Changed

- The commit grammar admits the type `style`. The paradigm's types are now the eleven of the
  configuration that Conventional Commits 1.0.0 names: build, chore, ci, docs, feat, fix, perf,
  refactor, revert, style and test. Where the paradigm's grammar judges a commit, one that was
  refused for this type alone is accepted once the repository binds this release. No other type
  joins. A repository's own `subject_pattern` stays in force and is still reported as a restated
  grammar; one that restates the former ten types is no longer removed by the paradigm repair,
  so that repository refuses `style` until the field is removed by hand.
- The repair of the authored-name gap names a third way out beside a rename and a `linguist-*`
  mark: where an upstream contract fixes the name, the tracked manifest and the key whose value
  repeats it are declared under the profile's `identifier_sources`. No verdict changes.
- The shipped Vale policy ignores the front-matter field `workaround`, beside the seven fields it
  already ignored. The `prose` gate of every governed repository runs that policy, so Vale no
  longer reports inside a field of that name, and no diagnostic is added. The shipped
  markdownlint configuration names `defects/**/*.md` among its `globs`, which only a direct run
  of the tool reads: the `markdown-lint` gate names its files itself and is unchanged.
- The Docs Registry, which the product ships, gains the section "Decision records": every
  governed repository keeps its decision records in one form, which the section states beside
  the architecture decision record that it follows. No command, schema or check changes with
  it; each repository's keeper migrates its records through a lane of its own. The governance
  documents also gain the Writing Standard, one definition of fidelity, clarity and elegance
  that the Docs Registry and the product design contract cite.
- Two more shipped policy files change, and a governed repository observes neither. The Ruff
  policy gains a per-file ignore of `BLE001` for `src/ethos/adapters/admission/staged_tree.py`,
  a path of ETHOS's own source. The format-selection policy moves the ceiling of Python tests
  from 110,000 to 115,000 line-equivalents; the source budget judges a repository by the policy
  file of its own tree, so the number is ETHOS's own.
- 0.2.0-beta.12 upgrades directly from 0.2.0-beta.11. `ethos lane upgrade-from` reads 13
  subjects on the releasing host, and every one has selected that release: 8 pin it on their
  accepted branch and 5 select it alone. 3 consumer records could not be read. The release
  binding records the set under `[release.upgrade_from]` for the first time; 0.2.0-beta.11 was
  tagged without the record. The hosted journey upgrades from 0.2.0-beta.11 on macOS arm64, Linux
  x64 and Linux arm64. The release keeps result schema 3.
- Before the tag, the candidate of this release was proved on disposable copies of the governed
  trees that the releasing host reads, by a reader other than its authors. 14 trees were read;
  that count is the reader's own and was not reconciled with the 13 subjects tree by tree.
  At the head of the last product change, a full proof passed on 12. One was refused before
  execution on two required gaps of its own tree, `docs_length_exceeded` and
  `repository_paradigm_configuration_carrier`, which 0.2.0-beta.11 reports the same. One has no
  accepted branch and was read as evidence only; its five gaps are those that 0.2.0-beta.11
  reports. After the known-defect entries landed, the proof previews of all 14 equalled the
  earlier ones. New required gaps against 0.2.0-beta.11: 0, for every code. New refusals: 0. The
  release head, which moves the version, is read again before the tag.
- The paradigm's reporting list holds three obligations: `identifier-source`, `package-docstring`
  and `staged-openspec-tree`, which enters with this release. No obligation was armed, and no call
  that raises a paradigm gap was added or removed since 0.2.0-beta.11. One act that 0.2.0-beta.11
  let through is now refused, as the repair of a defect stated under Fixed: the
  reference-transaction hook refuses the deletion of a legacy release ref that stands before the
  commit of its legacy table. It reaches only a repository that declares a legacy table. The four
  gap codes that this release adds are named under Fixed: `legacy_role_rename_history_unshared`
  names a legacy role ref with no profile in its history, whose rename the hook of 0.2.0-beta.11
  refused at its apply, because it read the legacy table at the ref's own commit
  (`git_effect_cas_rejected`); and the three `proof_attestation_plan_artifact_*` codes concern only
  a proof record that cites its plan, a form that this release introduces. This entry prints no
  total of obligations: the previous entry's 47 has no recorded derivation, the product holds no
  enumeration of them, and a scan of the source finds 51 distinct ids that the paradigm report can
  raise, at 0.2.0-beta.11 and at this release alike.
- Not qualified by this beta:
  - a rollback after the declaration repair, which the journey reports as `not_qualified`;
  - the adopter journey on Windows, which no hosted job runs; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI and GitLab publication, which are not 0.2.0 preconditions, and the Homebrew
    channel, which 0.2.0 does not qualify.
- Known open defects are no longer listed here. Each file under `defects/` names the earliest
  release known to have the defect, and its workaround where there is one. One is stated here as
  well: the product design contract says that a repository maps its branch names to the roles, and
  the product reads no such mapping. The names are fixed (`main`, `dev`, `candidate/dev`, `work/`,
  `proposal/`), and a repository with other names renames them first. DR-0032 decides that a
  repository can declare its names, in steps after 0.2.0; until a step ships the names stay fixed,
  and the fixed names of a release before those steps are no compatibility promise.

### Deprecated

- Windows. ETHOS ends its support for Windows, in the product, its archives and its CI (decided
  2026-11-25). This release still builds and publishes the Windows archives and runs its
  Windows legs; a later release removes them. A new adoption should not start on Windows.

### Fixed

- A locked install of ETHOS's own tool supply again takes each archive from the URL that its Mise
  lock records. ETHOS ran the install in Mise's safe mode over a disposable copy that carried the
  repository's native trust. Mise 2026.11 loads such a copy as untrusted in safe mode: it pins
  only versions and checksums from the lock and downloads what the backend resolves, which for
  CPython is the newest build of the version. Whenever the publisher rebuilt a locked CPython
  version, every hosted install without a cached archive failed the locked checksum, as every job
  of a push run did on 2026-11-24 after the python-build-standalone build `20261123`. A copy that
  carries the root's native trust is now installed outside safe mode, with Mise's state kept in
  the disposable directory. A copy without that trust stays in safe mode. Provisioning a tool
  reads no Mise configuration above its disposable directory. The lock and the Mise floor do not
  move.
- A heavy run keeps its place in the host queue after its holder is killed. The slot was a lock
  that only the `ethos host run` process held, so a holder ended by `SIGKILL`, or by `SIGHUP`
  when its terminal closed, freed the slot while the command it had admitted kept running, and
  the next ticket was admitted beside it. The admitted command now inherits the lock: the place
  lasts until the last process that inherited it ends, and `ethos host status` lists such a
  ticket as `holding` with the new field `holder` reading `gone`. A holder that leaves releases
  the lock for every inheritor, so a command that returns frees its place at once, as before. A
  token joins its admission while the ticket's lock is held. Arrivals now enter the queue one at
  a time, each named after every ticket present, so two that arrive in the same instant are
  never both admitted to one slot; on macOS and Linux a reader that tests a ticket's lock no
  longer makes a dead ticket look live to another reader. A process that inherited the lock
  from a killed holder and never ends keeps the place until it is ended; the read names its
  ticket. This covers `ethos host run` on macOS and Linux. On Windows, and for the place that
  a full proof or a host proof takes for itself, the slot stays bound to the holder.
- The `source-format`, `markdown-lint` and `config-quality` gates start each native tool a fixed
  number of times, however many files a repository holds. They listed the whole repository once
  or four times for each file, and in a repository with its own Prettier ignore file they
  rendered every Prettier file in processes of its own. On one governed repository of 195 files
  the three gates took 140 seconds and started 3,162 commands; they take 9 seconds and start 75.
  Every verdict and postimage is unchanged.
- A full proof on a host that declares a load limit no longer waits one sampling interval, 15
  seconds, between its readiness gates and its first test or package gate when the host is quiet
  and both slots are free. The proof reads the host's load before its readiness gates, and that
  sample counts as the first of the two calm samples when it is at least one interval old. A
  wait for a slot or a busy sample still asks for two fresh calm samples.
- The reclamation of a runtime generation reads a listed path below a directory that it may not
  search as absent on Python 3.12 and 3.13 too, where it deferred with the permission error;
  Python 3.14 already answered so. A listed link that is there and whose target cannot be looked
  at still defers the reclamation.
- A lane abandonment asks the reference-transaction hook's own deletion predicate before it
  persists an operation, and its apply asks again before it removes anything, so a refused
  deletion no longer removes the worktree first and leaves the repository in
  `partial_transition`. The hook's legacy role protection reads the accepted head's committed
  table as well as the table at the deleted commit, so a legacy release ref that stands before
  the table's commit is protected before its rename. An absorbed retirement
  of a topic ref at an accepted head whose profile is valid and that carries no release binding
  is governed by the paradigm's default policy; a release binding that cannot be honored, or no
  valid profile, still refuses.
- Accepted closeout renames a legacy release ref that stands at a commit made before the
  adoption, or at a commit whose profile is of a retired schema: a pre-state revision in whose
  complete history no commit carries the repository profile, and from which the accepted head
  descends, is read under the accepted head's identity, for the rename, the release mirror's
  fast-forward and the release, and a ref that an effect creates at the commit the same effect
  deletes produces no revision. A move of another ref onto such a commit is still read under
  today's schema. A legacy role ref with no profile in its history that the accepted head does
  not descend from is refused by name, `legacy_role_rename_history_unshared:<branch>`. A legacy
  role ref whose history once carried the profile, and whose identity cannot be read now, keeps
  `repository_historical_identity_invalid`, whether or not it shares history.
- A proof of a lane with many changed paths is recorded. Its record carried the whole plan, and
  the Attestation set refuses a member above 1 MiB: a lane of 6,257 changed paths passed every
  gate and lost its record of 2,102,310 bytes to `attestation_member_too_large`. A proof record
  whose plan is too large to carry now cites the plan by its digest, under the predicate
  `proof:execution-digest`, and the plan is written beside the proof's other artifacts as
  `ethos/artifacts/<plan digest>.json`; at about 1,400 changed paths the record is under 2,000
  bytes. A record that stays within a third of the bound with its plan carries it as before, so
  an earlier release still admits it. The bound does not move. A plan file that is
  absent, that holds other bytes or that a write would replace is refused by name:
  `proof_attestation_plan_artifact_missing`, `proof_attestation_plan_artifact_digest_mismatch`
  and `proof_attestation_plan_artifact_collision`. A record that carries its plan is read as
  before. An earlier release does not admit a cited proof and proves the head itself; where the
  plan exceeds the bound, its own record is refused, so such a head cannot be proven there after
  a rollback. Each issued record that cites its plan writes the plan file, about 1.2 MB at about
  1,400 changed paths; an earlier release keeps those files and never reads or retires them.
- A staged admission is judged by its staged tree. The index-target preview of
  `ethos lane prewrite` and the commit's admission read the working files for OpenSpec. A landing
  whose patch was whole was refused at the preview, and at the commit until the working files
  held the same content; a commit whose own content was whole was refused for a fault in the
  working files outside it. Both moments now evaluate a projection of the staged tree, and its
  answer stands when it passes; a pass decided by the tree names it as `openspec.observed_tree`.
  The obligation `staged-openspec-tree` enters as reporting: a staged tree that does not pass,
  that cannot be observed or whose evaluation fails leaves the verdict to the working files, as
  before, and its gaps are returned as `reported_gaps`, a key that every prewrite answer reaching
  the evaluation now carries. The `pre-commit` hook prints one note for an admission that passes
  with reported gaps. A later release arms the obligation; such a tree is then refused. The
  preview without an index target, the worktree preview and a merge continuation are unchanged.

## [0.2.0-beta.11] - 2026-11-21

### Added

- Readers accept `next.inputs`: one entry for each value that only the agent can choose for the
  next step, with the request field's `name`, its `flag` and its `description`.
  `EthosResult.from_payload` keeps a carried `inputs` and re-derives the rest of the step, and the
  result schema admits the member. No command emits it in this release; the commands that do
  follow one release later, so a build one release older still reads their results.
- A release run attests `SHA256SUMS` with the archives, wheels and inventories it publishes. An
  accepted release identity can bind that file's digest and the name and digest of every wheel and
  archive it lists; identities recorded without the binding read as before, and a published file
  that disagrees with the checksum file refuses with `accepted_release_checksum_mismatch`.
- Where the accepted branch declares the exact GitHub pin, `ethos hook install`, `ethos lane start`
  and `ethos adopt --select-runtime` follow it forward only: they select the pinned release's
  install when it is newer than `CURRENT`, and otherwise keep `CURRENT` and name the state
  (`runtime_pin_behind_current`, `runtime_pin_unattested`, `runtime_pin_not_installed` or
  `runtime_selection_open`). `ethos hook install --runtime <R> --reason <text>` from a Work Lane
  records a `successor` or `rollback` receipt that holds `CURRENT` on R until the accepted pin
  changes or the lane retires. A cutover holds `ROLLBACK` only for a predecessor that an install of
  the repository can admit, and `ethos status` reports a held rollback that none can, with its
  repair. A repository without the pin behaves as before and reports `runtime_pin_absent`.
- `ethos hook bind-trust` binds the commit trust that a CI job's operator supplies to the
  checkout's local `gpg.ssh.allowedSignersFile`, so a job needs no ETHOS source checkout before
  `ethos hook commit-range`. It previews by default and writes with `--apply`. Its one input is a
  protected file named by `--anchor <path>` or `ETHOS_COMMIT_TRUST_ANCHOR`, or the public material
  in `ETHOS_COMMIT_ALLOWED_SIGNERS`; two inputs refuse with `ci_commit_trust_inputs_ambiguous`, and
  without one it binds nothing.
- `ethos host status --json` reads this host's declaration, its 1-minute load and every live ticket
  in arrival order with `holding` or `waiting`; `--guest-cpus <n>` checks the guests' virtual CPUs
  against `reserved_cpus`.
- A foreground host proof holds the host ticket while its test and package gates run, with the
  ticket's token and worker cap exported, and its result records the wait in `data.admission`.
- `docs/guides/ci-guest-host.md` covers a host that also runs CI guests.
- Every gap code the product raises is registered in one packaged table, with its owning package
  and, where the name does not say it, its meaning and fixed repair; a static test and the shared
  CLI test runner refuse an unregistered code. `ethos --help --json` prints one exit table, and
  every CLI exit reads its number from it by kind.
- `ethos host run --work <name>` claims `build/runtime/work/<name>/` for the run: before it queues,
  it writes `.ethos-owner.json` there with the actor the run declares, its operation and the time.
  A directory keeps its first mark. Another owner's mark, or one that cannot be read, refuses the
  run with `host_work_owned:<name>`; a name that is not one lowercase directory refuses with
  `host_work_invalid`, and a tree that cannot be written with `host_work_unavailable`. A run that
  declares no actor writes no mark.
- `ethos host status --guest-cpus <n>` reports `data.reservation.reservable_cpus`, the most this
  host can reserve.
- The Python behavior probe writes the same `.ethos-owner.json` into the scratch root of its
  attempt when its proof holds or has joined a host ticket and declares an actor, so a root that
  outlives an interrupted proof names its owner. The mark is removed with the scratch.
- `ethos lane repair-paradigm --pin` moves a repository to the release that runs it. The plan
  first declares that release's bare entry in `.config/mise/config.toml`, in the same admitted
  patch as its other repairs: it replaces an older bare pin or the `http:ethos` table with its
  sub-tables, and a repository without a selection gets its first pin. After the apply the next
  action is `mise --cd <root> lock`, and where the repository declares projections the result
  then names `ethos lane project --root <root> --json`; ETHOS runs neither. A repository that
  selects a newer release blocks the request with `runtime_pin_ahead:<version>`, plans nothing
  and names the same request run through `mise --cd <root> exec --locked`. A pin with options
  stays as it is. `ethos adopt`'s conflict for an older selection now names this command and says
  that it runs in a Work Lane. Without `--pin` the command and the paradigm report are unchanged.
- Every catalog command takes `--actor <identity>`: the executor's own identity for that invocation
  and its children, which wins over the fallback `ETHOS_ACTOR`. `ethos host run` alone takes none:
  it hands its words to the child command as before, with or without `--`. A result that lacks an
  actor (`invocation_actor_missing`) is the first to emit `next.inputs`: its step is an
  `instruction` whose one input holds the name `actor`, the flag `--actor` and a description. The
  step's prose names the CLI flag; a tool projection reads the input.
- `ethos publish --observe-hosted --json` reads the hosted runs of the worktree's head on every peer
  that declares `ci_cd`, through that provider's signed-in CLI. A run's own conclusion decides it: a
  run that passed is one row, and a run that failed or still runs lists its jobs that did not pass,
  with a job that the provider marks as allowed to fail listed as `allowed_failure`. It exits 1
  unless every CI peer's runs passed, naming `hosted_run_failed`, `hosted_run_missing`,
  `hosted_run_running` or `hosted_run_unknown` with the peer; a forge that cannot be read is
  `unknown`, never a pass. A repository that declares no CI peer passes in the state
  `no_ci_peer`, and `summary.ci_peers` counts the peers observed. `ethos land --json`, and the
  probe of the release branch or a release
  tag, state the same observation under `data.hosted_observation` and refuse nothing for it, so a
  preview and a release probe now ask the two CLIs, once for each CI peer when the runs passed. No
  refusal is added in this release; a release ref will require a passing observation no earlier
  than the next one.
- `ethos lane upgrade-from --json` derives, offline, the releases that the committed release
  upgrades from: the previous release and every release that a subject pins or has selected. A
  subject is a repository that this host's store records and that has selected a runtime, with or
  without a tracked pin; one with a pin is inside the window while its last landed bump is at most
  14 days older than the newest one read. The result counts the subjects by pin form and by
  selection alone, and names a selected version that the changelog does not list. It counts
  what it could not read by kind: unread consumers and records, pins and selections that cannot
  be read, and installations that record no consumer. The release
  binding records the set under `[release.upgrade_from]`, each release with its class, and the
  read blocks with `release_upgrade_from_empty` or `release_upgrade_from_incomplete` when the
  record lacks one. The paradigm no longer reports that key of the release table, unless its
  reader refuses the record. No other command reads the record in this release.
- `ethos release accept --checksums <SHA256SUMS>` accepts, on the releasing host, the release that
  the invoked installation is. It previews by default; with `--apply` it stores the release's
  wheel and records the accepted identity once, bound to the checksum file and every wheel and
  archive it lists, and a second run changes nothing. It refuses, with a repair, unless that
  installation is a release build of the version the accepted branch commits
  (`release_installation_absent`, `release_installation_older`, `release_installation_newer`),
  built from the commit that the version's tag names. In the repository that declares the ETHOS
  product profile, `ethos publish` refuses a release tag while the release policy of its
  checkout holds a gap. Every publication result with a target ref prints the report under
  `data.release_policy`; outside the product repository it passes with no gap, and that
  repository's publication does not otherwise change. After the first applied acceptance in the
  product repository, an engine older than 0.2.0-beta.11 no longer reads the accepted identity
  set (`accepted_release_attestation_invalid`), so that repository's runtime rolls back no
  further than 0.2.0-beta.11.
- A batch-head qualification and the drift schedule repeat ETHOS's test suite on Linux x64 at
  Python 3.12 and 3.13, which `hosted checks` needs, and on Windows x64 at Python 3.14, which may
  fail without failing the run. Each leg runs the shipped Python behavior probe as a leg: on the
  interpreter that started it, with coverage measured and no floor decided. The floor keeps one
  decision for a proof attempt, by its test gate. A push or pull request runs no leg. The probe's
  gates are unchanged.
- The release journey gains its Linux arm64 leg. A release run and a journey dispatch run the
  adopter journey on Linux x64, Linux arm64 and macOS arm64, the three hosts whose journey 0.2.0
  declares, each on a runner of its own architecture.

### Changed

- The supply moves to the newest stable releases. Mise moves to 2026.11.8 (the floor and the CI
  bootstrap with its six executable digests), and its lock takes uv 0.13.8, Vale 3.27.0 and the
  python-build-standalone 20261110 build of CPython 3.14.10. The npm pins move to Prettier 3.10.1,
  markdownlint-cli2 0.24.1 and ESLint 10.15.0, the `glob` and `minimatch` overrides to 14.0.6 and
  11.0.8, and the npm lock's transitive packages follow. The Python lock moves `coverage` 7.17.3,
  `cyclopts` 5.5.0, `fastmcp` and `fastmcp-slim` 4.2.0, `grimp` 3.20, `humanize` 4.17.0,
  `pydantic-settings` 2.16.3, `ruff` 0.17.5, `ty` 0.0.104 and `uv` 0.13.8, and the floors of the
  moved direct dependencies rise to their locked versions. The CI supply image's base moves to the
  uv 0.13.8 image that matches the uv pin.
- The locked npm moves to 12.2.3, the registry's latest since 2026-11-18. It bundles the same
  glob 13.0.6, minimatch 10.2.5 and picomatch 4.0.5 as npm 12.2.2, so no advisory leaves the
  known open defects. The move is needed all the same: once a newer npm exists, the dependency
  audit reads the findings that the locked npm bundles as fixable and blocks on them.
- The supply moves again on 2026-11-18, to the stable releases of that day's lock step. Mise
  moves to 2026.11.9 (the floor and the CI bootstrap with its six executable digests), and its
  lock takes Syft 1.57.2 and Grype 0.122.0. The `minimatch` override moves to 11.0.9. The Python
  lock moves 16 packages, among them `cyclopts` 5.5.2, `fastmcp` and `fastmcp-slim` 4.2.1,
  `filelock` 4.2.12, `platformdirs` 4.14.7, `semver` 3.1.2 and `ty` 0.0.105, and the floors of
  the moved direct dependencies rise to their locked versions.
- uv stays at 0.13.8. The Windows executable of uv 0.13.9 carries no dependency data, which
  0.13.8 has and the Linux and macOS executables of both have, so the release inventory cannot
  name uv's components in a Windows runtime. The pin, the Python lock and the CI supply image's
  base move together when a uv release for Windows carries that data again.
- The OpenSpec CLI stays at 2.0.0. Its release 2.1.0 removes an internal that ETHOS's OpenSpec
  configuration reader imports, and with it the reader refuses every configuration, so the pin
  moves together with the reader in a later release.
- Prettier 3.10.1 puts a `yield` operand that spans lines in parentheses, which changes one
  tracked file, the JavaScript test reporter. A repository whose `ethos lane format --check` names
  files after the move formats them once.
- `complexipy` stays below 9: version 9.0.0 scores cognitive complexity differently, and the
  decision-density baseline is pinned to the 8.x scores.
- A gate declaration names a provider by a catalog ID such as `provider.docs-registry`, which a
  packaged table maps to its implementation. An `ethos.<module>:<callable>` name keeps resolving
  for one support window, and its gate's result carries the note `gate_provider_legacy_name` with
  the ID to declare. A name that the catalog does not resolve refuses the proof with
  `gate_provider_unresolved:<gate>:<name>` before any gate runs. An earlier release refuses a
  registry that names an ID, so declare IDs once the release you would roll back to has the catalog.
- The release journey verifies every archive by its release's class: an `attested-main` release
  against the release workflow, `refs/heads/main` and the commit that its signed tag names, an
  `attested` release against its tag ref, and a `checksum` release against its `SHA256SUMS` alone.
  It no longer accepts an attestation of any workflow or ref of the repository, and it now
  verifies each predecessor too.
- The journey installs the prerelease and each predecessor through the exact pin
  `"github:HengYangDS/ethos" = "<version>"`, admits each locked entry against the release's
  checksums before the install, and requires Mise to refuse two locks that it rebinds to other
  bytes. Its receipt gains `mise`, `locks`, `refusals` and each asset's `class`, and keeps them
  when a leg fails; `--classes-only` stops the journey once the classes are verified and records
  the state `classes_verified`.
- A local archive installs from a table that strips its top directory, so the install holds the
  console in `bin/` and the runtime in `runtime/`, as a pinned release does. The published
  `http:` declaration and what adopters install do not change.
- **Breaking:** a release build's `ethos adopt` also plans its own pin in
  `.config/mise/config.toml`: the release's bare entry under `[tools]` and
  `locked_verify_provenance = true` under `[settings]`, as one step with its diff. A configuration
  that holds an `http:ethos` table or another ETHOS version is an `adoption_conflict`; to repair
  it, replace that entry with the release's bare entry and run `mise --cd <root> lock`. After an
  apply that wrote the pin the next action is the same command, and `ethos adopt --exit` removes
  that key alone. A repository that holds the `http:ethos` table can keep it: only `ethos adopt`
  refuses it, and binding this release through that table and `ethos hook install` works as
  before.
- **Breaking:** hosted CI artifacts expire after 14 days. Each pipeline model declares the
  retention once, and its projections carry `retention-days: 14` on every GitHub upload step and
  `expire_in: 14 days` on every GitLab `artifacts` block; until now each Forge kept an artifact for
  its own default. The common CI model carries the same retention on the verification jobs it
  generates. A repository whose CI files are projections keeps its old files until it regenerates
  them: once it binds this release, `ethos lane project --check` reports
  `generated_projection_drift` for them, and neither `ethos prove` nor a commit refuses the old
  files. Apply the patch that `ethos lane project --json` previews in the lane that binds the
  release. An artifact uploaded earlier keeps the retention it was uploaded with.
- **Breaking:** the contention gap now reads
  `host_admission_contended:<operation>:<pid>:<since>`; it names the holder's operation, process
  and start time instead of its repository path. The stable code `host_admission_contended` is
  unchanged, and a record written by an older engine names its executable. A reader matches the
  code before the first colon and does not parse what follows it.
- A queue ticket records the operation and the owner mark its holder declared, keeps its three
  older fields, and no result prints a holder's repository path; another repository's owner mark
  is not shown.
- The worker cap only lowers a `PYTEST_XDIST_AUTO_NUM_WORKERS` count that the environment already
  declares, so a guest with more CPUs cannot raise a hosted job's worker count.
- The package-docstring obligation reports and no longer blocks. A tracked `__init__.py` without
  an opening docstring still appears in the paradigm report with its repair, now under
  `reported_gaps` and not among the required gaps, so it no longer blocks `ethos prove`,
  `ethos land` or `ethos publish`, and `pre-commit` admits a staged one. beta.10 introduced the
  obligation already blocking, with no repair the product can write. The paradigm declares its
  reporting obligations in one list, which also holds the new `identifier-source`: an obligation
  enters as reporting in the release that first ships it.
- 0.2.0-beta.11 upgrades directly from 0.2.0-beta.10, the release that every governed repository
  the releasing host reads selects. Its hosted journey upgrades from it on macOS arm64, Linux x64
  and Linux arm64; the Linux arm64 leg runs for the first time with this release. It keeps result
  schema 3.
- Before the tag, the candidate of this release was read on disposable copies of the 13 governed
  repositories that the releasing host reads: status, the preview of the paradigm repair, the
  format and projection checks and the preview of the proof. New required gaps against
  0.2.0-beta.10: `generated_projection_drift`, 14, in 7 repositories, from the artifact retention
  of this release; `ethos lane project --json` previews its repair, applied after the bind and
  before the proof. Every other code: 0. New refusals: 0.
- The repository paradigm holds 47 obligations: 45 refuse and 2 report, `identifier-source` and
  `package-docstring`.
- Not qualified by this beta:
  - a rollback after the declaration repair, which the journey reports as `not_qualified`;
  - the adopter journey on Windows, which no hosted job runs yet; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI and GitLab publication, which are not 0.2.0 preconditions, and the Homebrew
    channel, which 0.2.0 does not qualify.
- Known open defects, none in a blocking class:
  - npm 12.2.3, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. Their ranges end at glob 14.0.1 and below
    minimatch 11.0.1, and the product's own copies, glob 14.0.6 and minimatch 11.0.9, are fixed
    releases; but no npm release bundles a fixed version yet. Without an acceptance the audit
    reports the bundled copies while npm 12.2.3 is the registry's latest, and blocks on them
    once a newer npm exists, although that npm may bundle the same versions. This repository's
    policy therefore accepts them, and the picomatch 4.0.5 that npm bundles, until 2026-12-02
    for its own lock; the acceptance covers no other repository's lock.
  - GHSA-fc5q-39xc-vjpf (CVE-2026-112366) names every picomatch release through 4.0.7, and no
    release fixes it. The product ships three copies. ETHOS reports one and does not block:
    4.0.7, the registry's latest. The 4.0.5 that npm 12.2.3 bundles is accepted with the two
    findings above. The third, 2.3.2, is what markdownlint-cli2 0.24.1 reaches through
    micromatch 4.0.8; each of those is its
    registry's latest, and micromatch takes the 2.x line alone, so no upgrade removes it. The
    audit blocks it as a finding behind the latest release, and this repository's policy accepts
    it until 2026-12-02 for its own lock; the acceptance covers no other repository's lock. The
    Markdown lint gate runs the matcher as a local command over the file names and the lint
    configuration of the repository that it judges. A pattern there can make that gate slow; the
    matcher serves no request.
  - Go's GO-2026-6859 (CVE-2026-97054) lets an HTTP/1 server in `net/http` crash; Go 1.26.11 and
    1.27.4 fix it. The bundled `cue` 0.17.1, `vale` 3.27.0 and `shfmt` are built with Go 1.26.5,
    1.27.3 and 1.27.1 and contain the affected code. ETHOS runs them only as local commands over
    repository files and starts no HTTP server through them; a later supply move takes releases
    built with a fixed Go.
  - In a lane whose selected runtime is an older release, a newer runtime's `ethos` console
    re-executes in the selected runtime, so a preview such as `ethos lane repair-paradigm` answers
    with the older build's result. To preview with the newer build, run its interpreter directly:
    `<runtime>/python/bin/python -B -I -m ethos.cli lane repair-paradigm --root <lane> --json`, or
    select it first. A result names the build that answered in `summary.runtime`.
  - An installation that only a moved, unmounted or deleted repository recorded stays in the shared
    store, because no command releases an absent consumer yet; `hook install`'s cleanup report lists
    such consumers under `absent`.
  - The decision-record rule reads a spaced hyphen or an arrow in prose as a command option, and a
    code span of two or more words as a possible invocation, and reports
    `docs_decision_execution_content`. In a decision record, name a command in words.
  - A focused proof, `ethos prove --execute --gate <ids>`, whose Commitment requires an axis that
    the selection does not cover is refused before any gate runs, and its result does not say that
    no selected gate ran. With `--host` and without `--full` or `--expect-head` it binds no source
    tree and reports evidence as unproven that it never examined. Pass `--expect-head`, or read
    the full proof.
  - A full proof whose host admission is refused does not yet report the readiness gates that
    ran before the refusal. A host proof does, and it names the gates that did not run in
    `data.not_run`.
  - The release journey counts any failed install of a rebound lock as Mise's refusal. It does
    not yet require the refusal to name its cause, so a failed download would read as a refusal.
    The journey's receipt records each refusal's text under `refusals`.
  - A gate that a repository declares as a command receives the environment of the shell that
    launched the proof, so its verdict can follow that shell. Measured on one governed
    repository, under this release and under 0.2.0-beta.10 alike: from a shell whose Mise
    activation variables had been removed while its `PATH` stayed activated, a test of such a
    gate read the npm that Node bundles and not the declared one (jdx/mise#15771), and the
    proof failed; from a clean environment it passed. Launch a local proof from the shell as it
    is, or under `env -i` with `HOME`, a system `PATH` and `TMPDIR`, and do not remove Mise's
    activation variables alone.
- The command reference splits by reader question, and five of its sections move with unchanged
  text and anchors. `docs/reference/integration-and-release.md` holds what was
  `docs/reference/command-plane.md#native-merge-continuation`,
  `#retained-candidate-materialization` and `#accepted-release-selection`;
  `docs/reference/ci-operations.md` holds what was `#native-ci-projection` and
  `#exact-ref-observation-for-ci`. The command reference keeps each heading with a pointer to the
  new place, so an old anchor still resolves, and the wheel and the source archive carry both new
  pages.
- **Breaking:** a wait for the host queue no longer ends at `timeout.admission_seconds`. A run or
  a proof keeps its place behind tickets whose holders live, however long they run, and its wait
  ends at the admission ceiling: the parameter's declared maximum, 36,000 seconds. A run without
  `--wait`, a host proof and a full proof waited at most the repository's bound before, 3,600
  seconds by default. A repository that declares a lower `timeout.admission_seconds` no longer
  shortens the wait of `ethos host run` or of a host proof for the host queue.
  `ethos host run --wait <seconds>` stays the caller's own total, now at most the ceiling, and
  `--wait 0` still asks once. A `--wait` that is no number ends at the ceiling; it waited without
  end before. `timeout.admission_seconds` still bounds, as one total, a full proof's waits for
  its repository's slot and for calm load, without the time it spent behind a live holder of the
  host slot. A caller that needs a shorter total for a proof keeps its own deadline, or runs the
  proof under `ethos host run --wait`.
- On a host that declares more than one slot, the worker cap is one slot's share of the CPUs that
  `reserved_cpus` leaves, at least one, so the slots can run at once. A host of one slot keeps its
  cap.
- The next action of `host_reservation_exceeded` names the value of `reserved_cpus` to declare. On
  a host whose guests hold as many virtual CPUs as it has, or more, it names the guests' sizes: no
  declaration reserves every CPU, and the earlier text asked for a value that none satisfies.
- **Breaking:** no continuation renders `export ETHOS_ACTOR=<holder>`. A result without an actor
  continues to the instruction `rerun the command with --actor <your own identity>`. A result whose
  actor is not the holder (`lease_holder_mismatch`, or `foreign_work_lane_retire_authority_required`
  at a retirement) continues to the `ethos lane handoff transfer` preview with the Lease's exact
  coordinates, as a decision for a person. Repair: a caller that ran or parsed the `export` line
  passes its own identity with `--actor`, or keeps `ETHOS_ACTOR` set, and takes the handoff to the
  holder. A reader of 0.2.0-beta.11 reads these results.
- The release journey runs in two stages, and one owner gives the children of each a fresh
  environment: a new home and temporary directory, Git without system or global configuration,
  system attributes or templates, and a path of links to the declared executables. Acquisition,
  the only stage that reaches the network, verifies each release, proves its pin and writes a
  manifest of the archives it verified. Qualification reads the manifest alone, checks its
  environment before its first child, hashes each archive again and installs it offline, with
  the manifest's digest as the checksum that Mise checks. Every journey step runs on that
  offline install; the pin's own installation is checked for its console in acquisition and
  then removed, where 0.2.0-beta.10 ran the steps on it. The
  forge token reaches the forge's client and Mise's pin calls and no other child, and the journey
  runs the Mise executable that the repository binds by digest. New refusals are
  `journey_environment_not_hermetic:<what>`, `release_journey_archive_tampered:<archive>` and
  `release_journey_manifest_invalid`; the receipt gains `venue`. A host that runs the journey
  needs `gh` and `curl` on its path.
- One record set serves every reader: the paradigm's immutable roots plus a profile's
  `record_roots`. `ethos lane format`, in its preview and apply forms, no longer rewrites a file
  under a declared record root that the merge base with the local accepted branch holds
  unchanged, and rewrites none of them when that base does not resolve; a record that the request
  names is repaired as before. The format gates and `ethos lane format --check` judge every
  record file as before, in every checkout. The format reports name the base as `record_base`,
  `unresolved` without one, and the kept files as `record_paths`. The source budget counts a
  carrier under a declared record root as a record. The paradigm declares `docs/archive/` and
  `evidence/` as its retained roots, which stay outside every authored input and outside
  redaction as before. The format policy's `immutable_record_roots` key is no longer read; the
  shipped policy keeps it for this release, and a policy without it is valid.
- A `source_format_drift` refusal of `ethos lane format --check` names its next step: the apply,
  the naming of a path under `record_paths`, or marking a third-party or generated path
  `linguist-vendored` or `linguist-generated` in `.gitattributes`. The refusal named no next step.

### Fixed

- `ethos lane format` and the source-format gate no longer select a path that Git attributes mark
  `linguist-vendored` or `linguist-generated`: they reported `source_format_drift` for an upstream
  license in a vendored tree, and `--apply` rewrote it. The Markdown, prose, link and configuration
  gates leave such a path alone too, and a format request that names one refuses
  `source_format_other_owner`.
  The mark counts where a `.gitattributes` file that Git tracks or would add gives it. A line in
  the Git directory's `info/attributes`, in a file that `core.attributesFile` names, or in a
  `.gitattributes` file that an exclude rule hides takes no path out of these checks: no commit
  carries such a line and a proof does not bind it. A pattern marks by exact case on every
  host.
- `ethos hook install` no longer names itself as its next step. When activation holds and
  reclamation is deferred, or when the installation refuses for a reason other than its state
  schema, the result continues to `ethos status --root <root> --json`, whose hook-runtime inspection
  names the repair; the verdict, the gap `hook_runtime_cleanup_deferred` and the exit are unchanged.
  The deferred result used to name `ethos hook install --json` without a root, and a refusal named
  the refused request again.
- The repository paradigm's authored-name rule admits a name that an upstream data contract fixes
  and that a tracked manifest repeats. Such a name could be neither renamed nor truthfully marked
  received, so the audit could not pass and no proof could run. A profile now declares
  `[[identifier_sources]]`: a glob of manifests, the dotted keys that hold identifiers, and whether
  a value is read whole, as dotted parts or as a relative path. The paradigm report lists each
  admission with its manifest under `name_admissions`, prewrite admits a new file by the same
  evidence, and a declaration without evidence is the gap
  `repository_paradigm_identifier_source`. A release older than this one refuses a profile that
  carries the new key, so add it after binding this release.
- A tracked file under a placement that the artifact topology denies can be removed.
  `ethos lane prewrite` and the pre-commit hook refused its deletion with the placement's gap, for
  example `retired_config_script_home` for a script under `.config/ci/scripts`, so a repository
  could not take away what the rule says does not belong. A removal is now admitted: for a
  worktree request the file is already absent, and for an index request the patch deletes it. A
  creation or an edit there stays refused.
- A provider's child no longer inherits the state that a shell's `mise activate` exports
  (`__MISE_DIFF` and its siblings). The providers removed only `MISE_` variables, so a
  test that itself ran `mise exec` resolved its tools in the launching shell's order: one head
  could fail a proof from an activated shell and pass it from a clean one. The Mise adapter now
  names both families once, and every child through which a provider resolves or runs locked
  tools starts without them. A gate that a repository declares as a command still receives
  the launching environment; the known open defects state it.
- A run that stops waiting for the host queue gives up its place. When the wait of `ethos host run`
  or of a foreground host proof reached its bound, met an OS error or was interrupted, the run left
  its ticket behind: the record and the lock file stayed for the next waiter to remove, and in a
  process that kept running the ticket stayed live, ahead of later arrivals and listed by
  `ethos host status`, until the interpreter collected the abandoned wait. A host proof whose
  admission is refused now keeps the results of the readiness gates that ran and names the gates
  that did not run in `data.not_run`; it reported `executed: false` and no check. Its verdict, its
  gap and its exit are unchanged. Neither defect is in a release: both came with the foreground
  host proof's ticket.
- `ethos adopt --select-runtime` treats the accepted pin as `ethos hook install` does. When the pin
  refuses because nothing is selected, the next action is the refusal's own repair, for example
  `mise --cd <root> install --locked`; it used to name the same request, which met the same
  refusal. Its plan also probes a pinned install against the root's publication declaration, so
  it refuses with `runtime_rollback_declaration_repaired` where the installation refuses; it used
  to select that install. For both commands that refusal now ends with "repeat this request with
  `--root <lane>`".
- `ethos adopt --exit` names a Mise pin that it keeps. When it cannot read the Mise configuration,
  or the bare pin is not a line of its own under `[tools]`, the plan's `pin` names the file and
  the reason under `kept`, the apply leaves the file as it is, and the applied result's next action
  names the file and the reason before `ethos status --json`. The plan used to read as if the
  repository held no pin, and the applied exit as if it had left none.
- `ethos host run` and a foreground host proof answer `host_admission_unavailable` when the run
  has ended and its place in the host queue cannot be given up, for example in a queue directory
  that can no longer be written. `ethos host run` raised the OS error itself, in 0.2.0-beta.10 as
  well.
- A gate that names one provider twice, by its catalog ID and by the legacy name of that ID, is
  refused before any gate runs: a registry as `gate_registry_invalid`, a profile's own gates as
  `repository_profile_invalid`. The gate contract compared the two names as text and accepted
  them, the provider ran twice, and for the source-integrity provider the proof then refused with
  `source_integrity_unproven`, which names an artifact and not the declaration. The gate schema
  now holds a verification provider reference to the form and the uniqueness of a provider
  reference; it accepted any string, repeated or not. A reader of the gap registry receives a copy
  of a row, so a change to it stays with that reader.
- A transition that follows the accepted pin no longer selects a checksum-class release (one
  before 0.2.0-alpha.29, or 0.2.0-beta.3) whose lock entry for the host's platform is absent or
  records no checksum. Only a release outside that class needed its entry, so such a pin selected
  whatever install Mise reported. The transition now keeps `CURRENT` and names
  `runtime_pin_unattested`, and refuses by that name when nothing is selected.
- The shared conformance of the CLI, SDK and MCP surfaces requires exactly the files an adoption
  plans: its two bindings, and the pin only from a release build. It accepted any superset.
- `ethos lane prewrite --patch` reads a patch's postimage wherever the process's temporary
  directory lies. With that directory inside a Git work tree, Git skipped every path of the
  patch in the admission's temporary workspace and reported success, so the admission judged the
  unchanged files: it admitted a patch whose undeclared reference or deleted input it must
  refuse, and refused the move of a dated Change with `prewrite_patch_postimage_failed`. The
  defect was measured in 0.2.0-beta.9 and 0.2.0-beta.10; with those releases, keep the
  temporary directory outside every checkout. The admission's workspace is
  now a repository of its own. A patch that declares a symbolic link or a submodule entry, or
  that changes a link, is refused: its postimage read as absent, and it was admitted without
  what the link names. What a patch does at each path is now read from Git, in that
  workspace's own index, and no longer from the patch's text: a patch that creates or deletes
  an empty file is read as that and not as an edit, the source of a move is read as deleted,
  and text after an entry without content moves no path of the request. A line of content
  that begins like a file line moves no path either: a patch that removes a line beginning with
  two hyphens and a space, or adds one beginning with two plus signs and a space, was refused
  with `prewrite_patch_paths_mismatch`, in 0.2.0-beta.10 as well. A request for a
  patch that moves a file names the move's source too, as the index target already requires:
  a request for the target alone left the source's deletion unjudged and is now refused with
  `prewrite_patch_paths_mismatch`, and the report's `paths` name both. The index target holds
  its request against the paths that Git changed in the candidate index as well. A patch
  whose target is the null path and whose hunk leaves content was admitted as a deletion on
  both targets while Git wrote that content to a file; both refuse it now.
- The quality gates of a repository with many code files run on Windows. The check that no code
  subject differs from the commit named every subject on one Git command line, which Windows
  refuses past 32,767 characters with `git_process_spawn_failed`; it now reads the differing
  paths and compares them itself. The defect is in every release through 0.2.0-beta.10.
- Text that ETHOS hands a native tool on its standard input keeps its line endings on Windows.
  The text went through a stream that wrote each newline as CRLF there, so the CUE compiler
  refused the pipeline model with `cue_compilation_failed`, and any other tool that reads text
  this way received other bytes than its caller sent. The defect is in every release through
  0.2.0-beta.10.
- A command that passes its time bound reports that bound as its timeout on every supported
  interpreter. Under Python 3.12 the refusal's `timeout_seconds` held the time that was left
  when the wait began, a little less than the bound, where no stream of the command was a pipe.
- `ethos hook retire-records --apply` no longer defers every batch under Python 3.12 or 3.13
  while a process with a long command line runs. A command line is tried as a path, and those
  interpreters raise for a name longer than a path may be, where Python 3.14 answers that no
  file lies there; the apply read the error as an unknown writer and answered
  `record_retirement_batch_deferred:<kind>:writer`. The defect is in every release from
  0.2.0-beta.7 through 0.2.0-beta.10; Python 3.14 is not affected.
- A full proof that cannot open the host queue, take its place in it or give that place up
  answers `host_admission_unavailable` and frees its repository's proof slot. It raised the OS
  error itself, in 0.2.0-beta.10 as well, in place of a gap or an interrupt
  already in flight, and a place that could not be given up left the slot held until the process
  ended. A ticket whose record cannot be removed no longer keeps its lock, which held its place
  in the host queue until its process ended.
- The cleanup of the host store at the end of `ethos hook install` keeps an installation whose
  consumer it cannot read. Under Python 3.14 a repository whose Git directory, or the directory
  of its runtime selectors, may not be searched was read as having released the installation.
  On every interpreter so was a repository whose recorded path is a link that names nothing,
  or a file that Git left when it moved its directory.
  The cleanup then removed the record and deleted an installation that the repository still
  selected. Both now read as unknown and keep the record and the installation. Both defects
  are in every release from 0.2.0-alpha.8 through 0.2.0-beta.10; the first shows under Python
  3.14 alone. Under Python 3.12 and 3.13 a repository below a directory that may not be
  searched ended the whole cleanup with an error; it reads as unknown too, and the cleanup
  goes on.

## [0.2.0-beta.10] - 2026-11-14

### Added

- `SECURITY.md` names the private route for vulnerability reports, gives examples of what to
  report, lists the documented limits that are not vulnerabilities, and says that only a new
  release carries a fix.
- Each `worktrees` entry of `ethos lane status --json` carries `prunable` and `prune_reason`
  beside `locked` and `lock_reason`.

### Changed

- When the repository paradigm refuses for gaps that `ethos lane repair-paradigm` can write, a
  proof, landing or publication names the repair preview `ethos lane repair-paradigm --json` as
  its next action; a gap that needs judgment still names its own repair.
- The four maintainer Skills and the packaged `ethos-repository-work` Skill carry
  `metadata.internal: "true"`, so `npx skills add HengYangDS/ethos` offers none of them; agents
  read the Skill version that their installed ETHOS reports.
- The repository paradigm requires `.config/mise/mise.lock` only when `.config/mise/config.toml`
  selects a tool; mise writes no lock for a configuration that only declares tasks. The paradigm
  and the gates share this rule.
- **Breaking:** Markdown lists follow one blank-line rule, which the Markdown format, its check, the
  Markdown gate and `pre-commit` share for every authored Markdown file: a list item with one
  paragraph is followed directly by the next item, and a block follows the paragraph that
  introduces it directly; only an item with two or more paragraphs is followed by a blank line.
  Prettier alone kept a stray blank line, which made the whole list loose. A repository whose lists
  break the rule fails `markdown_list_spacing:<path>:<line>` until `ethos lane format --apply`
  repairs it in a Work Lane.
- **Breaking:** the files that the format policy gives to `repository-canonical-text` (INI and
  `.cfg` files, the Vale vocabularies, `LICENSE`, `VERSION`, `.editorconfig`, `.gitattributes`,
  `.gitignore`, `.gitkeep`, `.shellcheckrc` and the CI supply's `Dockerfile` and `.dockerignore`)
  now have an acting owner: no blank line at the start or the end, at most one in a row, and one
  final newline. `ethos lane format` checks and repairs them, the source-format gate reports
  `source_format_drift:<path>`, and `pre-commit` refuses `pre_commit_text_layout:<path>:<line>`. The
  configuration reference lists the blank-line owner of every format.
- **Breaking:** every tracked `__init__.py` that a repository authors opens with a docstring that
  names its package's purpose. An empty marker, or one without a docstring, is the paradigm gap
  `repository_paradigm_package_docstring:<path>`, and `pre-commit` refuses a staged one with
  `pre_commit_package_docstring:<path>`. ETHOS has none.
- **Breaking:** every README that the docs registry admits declares `role: index` and holds its
  directory's purpose, scope and navigation in at most 100 nonblank lines. Docs health reports
  `docs_readme_not_index:<path>` and `docs_index_too_long:<path>:<lines>>100`; policy,
  procedure, evidence and history move to named pages. ETHOS's own READMEs conform.
- The Python lock moves to the newest releases that have been public for at least 24 hours:
  `cyclopts` 5.4.1, `fastmcp` and `fastmcp-slim` 4.1.8, `ty` 0.0.101 and `uncalled-for` 0.6.1,
  and the floors of the moved direct dependencies rise to their locked versions. The CI supply
  image builds on the uv 0.13.7 image, which matches the uv pin.
- 0.2.0-beta.10 upgrades directly from 0.2.0-beta.9, 0.2.0-beta.7, 0.2.0-beta.6, 0.2.0-beta.5 and
  0.2.0-alpha.29, the releases that governed adopters select. Its hosted journey upgrades from each
  of them on macOS arm64 and Linux x64. It keeps result schema 3.
- Not qualified by this beta:
  - a rollback after the declaration repair, which the journey reports as `not_qualified`;
  - the adopter journey on Linux arm64, which 0.2.0 declares but no hosted job runs yet; the Linux
    arm64 runtime is qualified by its release leg's install smoke and inventories;
  - the adopter journey on Windows, which no hosted job runs yet; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - npm 12.2.2, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. No npm release fixes them yet, so ETHOS
    reports them and does not block.
  - Go's GO-2026-6859 (CVE-2026-97054) lets an HTTP/1 server in `net/http` crash; Go 1.26.11 and
    1.27.4 fix it. The bundled `cue`, `vale` and `shfmt` contain the affected code. ETHOS runs them
    only as local commands over repository files and starts no HTTP server through them. No
    release of CUE, Vale or shfmt is built with a fixed Go yet; a later supply move takes one.
  - In a lane whose selected runtime is an older release, a newer runtime's `ethos` console
    re-executes in the selected runtime, so a preview such as `ethos lane repair-paradigm` answers
    with the older build's result. To preview with the newer build, run its interpreter directly:
    `<runtime>/python/bin/python -B -I -m ethos.cli lane repair-paradigm --root <lane> --json`, or
    select it first. A result names the build that answered in `summary.runtime`.
  - An installation that only a moved, unmounted or deleted repository recorded stays in the shared
    store, because no command releases an absent consumer yet; `hook install`'s cleanup report lists
    such consumers under `absent`.

### Fixed

- `ethos adopt --create` applies the plan that its preview showed when the preview and the apply
  spell one destination differently, such as `/tmp` and `/private/tmp` on macOS; the plan digest
  no longer binds the caller's spelling of the root.
- A repository formed with `ethos adopt --create` and the `foundation` starter passes the repository
  paradigm on its first commit: formation writes `CONTRIBUTING.md` and a task-only
  `.config/mise/config.toml`, applies the paradigm's own repairs, and refuses
  `formation_starter_paradigm_gap` before any effect if a gap remains. The `python-library` starter
  lists its remaining gaps as `paradigm_gaps`.
- Under an installed runtime, `pre-commit` in the product's own repository no longer refuses every
  commit with `format_selection_increment_invalid`: the staged text check reads its canonical-text
  rows from the shipped format policy.
- A worktree whose path holds a newline is no longer misread: every ETHOS reader of
  `git worktree list` takes its NUL-terminated `--porcelain -z` form through one parser, and
  `ethos lane status --json` reports a lock reason as Git records it rather than quoted.

### Security

- The Node.js supply moves to 26.13.1, a security release with nine High-severity fixes under
  seven CVE identifiers, all on the server side, and six Medium and three Low fixes.

## [0.2.0-beta.9] - 2026-11-12

### Added

- `ethos lane repair-signature --census` counts, with no key and no write, each form of a private
  peer identity and each attribution trailer that a repository's local refs reach, by ref class.
  With `--rebuild <record> --key-stdin`, readiness checks a Change-local `rebuild.toml` record
  against the repository and refuses each unsafe state by a fixed gap; the rebuild apply follows
  in a later release.
- An OpenSpec Change may hold one `rebuild.toml` record beside its official artifacts; prewrite
  admits it for the selected Change only.
- The documentation registry admits `role: tutorial`, the learning-oriented page that Diátaxis
  places beside how-to, reference and explanation.

### Changed

- **Breaking:** the redaction, the push check and the keyless marker verifier share one scan,
  which now also reads percent-encoded paths. Re-verifying an earlier redaction whose base held a
  crossing entry or a percent-encoded fed path now reports `redaction_unverified`; recorded
  attestations stay valid.
- **Breaking:** the embedded OpenSpec CLI moves to 2.0.0. The owner took it before ETHOS's 24-hour
  release age; that exception covers this package alone and lapses at 2026-11-12T22:41:44Z.
  OpenSpec 2.0 installs its skills in `.agents/skills/` and records which are its own in
  `.agents/skills/.openspec-target`, and the skill portfolio now routes those packages to
  OpenSpec, as OpenSpec reads that record. A repository that keeps skill or command copies from
  an older OpenSpec release runs `openspec update` once.
- The locks take the newest stable releases at least 24 hours old, among them Go 1.27.4, Syft 1.57.1
  and Grype 0.121.3. The declared floors of `fastmcp`, `filelock`, `markdown-it-py`, `semver` and
  `ty` rise to their locked versions. Mise stays at 2026.10.25: while the CI supply image was built,
  `mise install --locked` under Mise 2026.11.6 refused the locked Python 3.14.10 archive for Linux
  arm64 on its checksum.
- 0.2.0-beta.9 upgrades directly from 0.2.0-beta.8, 0.2.0-beta.7, 0.2.0-beta.6, 0.2.0-beta.5,
  0.2.0-beta.2 and 0.2.0-alpha.29, the releases that governed adopters select. Its hosted journey
  upgrades from each of them on macOS arm64 and Linux x64. It keeps result schema 3.
- Not qualified by this beta:
  - a rollback after the declaration repair, which the journey reports as `not_qualified`;
  - the adopter journey on Linux arm64, which 0.2.0 declares but no hosted job runs yet; the Linux
    arm64 runtime is qualified by its release leg's install smoke and inventories;
  - the adopter journey on Windows, which no hosted job runs yet; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - npm 12.2.2, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. No npm release fixes them yet, so ETHOS
    reports them and does not block.
  - Go's GO-2026-6859 (CVE-2026-97054), published on 2026-11-11, lets an HTTP/1 server in
    `net/http` crash; Go 1.26.11 and 1.27.4 fix it. The bundled `cue` (built with go1.26.5),
    `vale` (go1.25.7) and `shfmt` (go1.27.1) contain the affected code, and `govulncheck` finds a
    call path to it in `cue` and `vale`. ETHOS runs them only as local commands over repository
    files and starts no HTTP server through them. No release of CUE, Vale or shfmt is built with a
    fixed Go yet; a later supply move takes one.
  - In a lane whose selected runtime is an older release, a newer runtime's `ethos` console
    re-executes in the selected runtime, so a preview such as `ethos lane repair-paradigm` answers
    with the older build's result, which can read as nothing to do. To preview with the newer
    build, run its interpreter directly, as in
    `<runtime>/python/bin/python -B -I -m ethos.cli lane repair-paradigm --root <lane> --json`, or
    select it first. A result from 0.2.0-beta.6 or later names the build that answered in
    `summary.runtime`.
  - An installation that only a moved, unmounted or deleted repository recorded stays in the shared
    store, because no command releases an absent consumer yet; `hook install`'s cleanup report lists
    such consumers under `absent`.

### Fixed

- A handed-off Work Lane lands on its new holder's proof. Among current proofs of one HEAD, a
  proof whose recorded Lease generation for a lane is lower than another valid proof's for the
  same lane no longer takes part in the binding and contradiction comparisons, so a repository
  transition after `lane handoff transfer` stops refusing `contradiction`. Proofs of one
  generation by different verifiers still contradict.

## [0.2.0-beta.8] - 2026-11-12

### Added

- A governed repository may keep at its root the Markdown community health files that GitHub
  reads there, beside `CONTRIBUTING.md`: `ACCESSIBILITY.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`
  and `SUPPORT.md`.

### Changed

- 0.2.0-beta.8 upgrades directly from 0.2.0-beta.7, 0.2.0-beta.6, 0.2.0-beta.5, 0.2.0-beta.2 and
  0.2.0-alpha.29, the releases that governed adopters select. Its hosted journey upgrades from each
  of them on macOS arm64 and Linux x64. It keeps result schema 3.
- Not qualified by this beta:
  - a rollback after the declaration repair, which the journey reports as `not_qualified`;
  - the adopter journey on Linux arm64, which 0.2.0 declares but no hosted job runs yet; the Linux
    arm64 runtime is qualified by its release leg's install smoke and inventories;
  - the adopter journey on Windows, which no hosted job runs yet; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - npm 12.2.2, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. No npm release fixes them yet, so ETHOS
    reports them and does not block.
  - Go's GO-2026-6859 (CVE-2026-97054), published on 2026-11-11, lets an HTTP/1 server in
    `net/http` crash; Go 1.26.11 and 1.27.4 fix it. The bundled `cue` (built with go1.26.5),
    `vale` (go1.25.7) and `shfmt` (go1.27.1) contain the affected code, and `govulncheck` finds a
    call path to it in `cue` and `vale`. ETHOS runs them only as local commands over repository
    files and starts no HTTP server through them. No release of CUE, Vale or shfmt is built with a
    fixed Go yet; a later supply move takes one.
  - In a lane whose selected runtime is an older release, a newer runtime's `ethos` console
    re-executes in the selected runtime, so a preview such as `ethos lane repair-paradigm` answers
    with the older build's result, which can read as nothing to do. To preview with the newer
    build, run its interpreter directly, as in
    `<runtime>/python/bin/python -B -I -m ethos.cli lane repair-paradigm --root <lane> --json`, or
    select it first. A result from 0.2.0-beta.6 or later names the build that answered in
    `summary.runtime`.
  - An installation that only a moved, unmounted or deleted repository recorded stays in the shared
    store, because no command releases an absent consumer yet; `hook install`'s cleanup report lists
    such consumers under `absent`.

### Fixed

- The protected-peer feed reads the host, port and namespace path of a remote's
  `forgeRepository`, as its documentation states, instead of only its whole value as a path. A
  forge web address on its own port in a redaction root now classifies as a span that
  `ethos lane redact private-addresses` replaces, instead of refusing as unclassified.
- `ethos lane repair-paradigm --apply` and the profile that `ethos adopt` writes indent TOML by the
  shipped Taplo policy's `indent_string`, two spaces, instead of four, so a repaired `record_roots`
  array passes the format check of a repository whose Taplo settings equal the shipped ones. A
  repository whose Taplo file declares other `[formatting]` settings still refuses
  `native_formatter_policy_conflict` until it takes the shipped settings.

## [0.2.0-beta.7] - 2026-11-11

### Added

- The ETHOS repository's full proof runs `commit-ranges`, which judges with the candidate's own
  source the commits that the next `dev` and `main` pushes to each configured peer carry beyond
  its tracking tip, so a new commit check no longer runs first in hosted CI. A checkout without
  a declared peer remote, such as a hosted one, passes it as not applicable.
- `ethos lane prewrite --target index --patch <file>` checks an exact selective
  staging patch without substituting unrelated working content. It reuses staged
  admission, binds the real index prestate and fences concurrent changes to HEAD,
  index and lane authority. Candidate indexes and objects are removed before
  return; the normal Git effect still needs fresh admission and hooks. The
  default target remains `worktree`.
- `ethos lane redact private-addresses` removes a protected forge's identity from a repository's
  records. A peer is protected when its host is private-class or `remote.<name>.forgePrivate` is
  true; its feed is read from local Git state and never printed. The keyless preview lists each
  occurrence's file, line and form and whether it lies in the effective record roots, the
  paradigm's immutable roots plus the profile's new `record_roots`;
  `--apply --key-stdin --authorize --expect-head <oid>` writes keyed
  `<hex32>.<hex32>.private-peer.invalid` markers and replacement numbers in those roots under
  prewrite, and a record holding a redacted file's SHA-256 follows it;
  `--verify --key-stdin --base <rev> --head <rev>` re-derives them from the base and records the
  Attestation `redaction:private-peer`, refusing a key of another generation without `--rotate`.
  Without a feed the clone can know, every mode answers `unknown` with
  `peer_identity_feed_unreadable:<remote>` or `peer_identity_feed_empty` and writes and records
  nothing.
- Push admission refuses the protected peer identity a push adds once the repository profile
  declares `[peer_identity] mode = "required"` (default `disabled`), read at the commit push
  admission trusts. It reads only the commits a push adds beyond every tip the peer advertises and a
  pushed tag's message, and refuses a fed host, a fed full path, a port after any host and a closed
  context with a fed value as `peer_identity_literal:<form>:<n>:<m>:<line>`, never with the value;
  an unreadable advertisement refuses as `peer_identity_range_unknown:<remote>`. A feed the clone
  cannot know refuses first, with the same gaps as the redaction verb, and a remote marked
  `forgePrivate` feeds whether or not the publication declaration names it.
  `ethos hook commit-range --check peer-identity` checks raw pushes in the GitLab job with the job's
  own identity variables and is inert without them. Commit validation verifies without a key that a
  marker edit under a record root reproduces what it replaces, and admits a record that describes
  the marker's form by placeholder labels. `status` lists a protected peer under `disabled` and an
  unread mode in `summary.peer_identity_advisories`, and
  `ethos lane repair-paradigm` moves a `rules.toml` `[artifacts]` table's roots into the profile's
  `record_roots`, then retires the table.
- `ethos status`, `ethos land` and `ethos lane prewrite` accept `--change <id>`, and the MCP
  `status` and `land` tools accept `change`, as `plan` and `prove` already did. An explicit Change
  takes precedence over an inherited `ETHOS_CHANGE` for the whole invocation, including the hooks
  and other child processes it starts, and ends with it.
- `pre-commit` admits the paradigm's per-file code ceiling on each staged regular file of a
  registered language. It measures the index blob with the paradigm report's measure and resolved
  ceiling, and refuses with `pre_commit_code_size_exceeded:<path>:<lines>><ceiling>`, so an
  oversized module fails at its commit instead of at readiness or the proof.
- `ethos hook retire-records` previews store retention: run by the selected runtime, it classifies
  the store's proof-check documents, merge preimages, gate attempt archives and terminal lane
  retirement units, keeps every record that a live Attestation member, a kept store file or the
  accepted tree names, and writes the plan of the records older than their floor. Its
  `--expect-plan <digest> --apply --authorize` deletes, batch by batch through recoverable
  tombstones, only the planned records that a fresh scan still selects; it defers a batch while
  another ETHOS interpreter of the repository runs or the Attestation set moves, and receipts each
  run. The paradigm's new `retention` group declares the floors `grace_seconds` and
  `record_seconds`, which a repository may raise but not lower, and the decoding bounds. Writing
  content identical to an existing content-addressed file refreshes its mtime, and links it again
  when an apply renamed it away; every Attestation set swap takes the custody lock.
- `ethos --help --json` prints the root operation catalog as one result within its 48 KiB `help`
  payload budget: each root command's flags and request schema, and each operation's selectors,
  request fields, effects, destructiveness, authorization and exit; `ethos <command> --help --json`
  prints one command's part. Text help lists each operation with the flags that select it.

### Changed

- **Breaking:** the root commands `status`, `plan`, `prove`, `land`, `publish` and `adopt` select
  one declared catalog operation (`ethos.contracts.operations`) for every transport, so the CLI, the
  SDK functions and the MCP tools refuse the same requests alike. A request whose flags select no
  operation, or that sets a flag its operation does not take, exits 2 with
  `command_operation_unmatched:<command>` or `command_field_refused:<field>` (JSON under `--json`)
  instead of proceeding, ignoring the flag or blocking with an operation code. A preview refuses
  `--authorize` and `--expect-plan-digest`. Retired: `release_options_conflict`,
  `proof_readiness_options_invalid`, `remote_publication_receipt_apply_required`,
  `publication_peer_selection_receipt_conflict`, `adoption_exit_combined_with_adoption`,
  `adoption_runtime_selection_requires_existing_repository`, `starter_evolution_requires_work_lane`,
  `starter_evolution_request_invalid`, `formation_expect_head_not_applicable`, and
  `local_source_acceptance_effect_forbidden` and `local_source_proof_requires_full_repository` where
  `--acceptance-purpose` is refused. Drop the flag, or choose an operation from
  `ethos <command> --help`. `ProofRequest` is now a frozen Pydantic model; import it from
  `ethos.contracts.operations.prove`.
- **Breaking (exit status):** a usage error exits 2 with a `usage_refused` result for every command,
  as JSON on stdout under `--json` and with the parser's message on stderr, and the root commands no
  longer parse negated flags such as `--no-apply`; a result that cannot be delivered exits 3 (was
  1); `ethos publish --ref … --probe-remote` exits 1 when its verdict is `unknown` (was 0);
  `ethos adopt --apply` blocked by an invalid profile exits 1 (was 0); `ethos adopt --create`
  without `--root` refuses with `formation_root_required` and exits 2 (was 1).
- **Breaking:** `ethos attestation record`, `query` and `release` and `ethos host run` are
  catalog entries (`ethos.contracts.operations`) that the one generic adapter renders, as the root
  commands are. A usage error names the command's full path
  (`command_usage_invalid:attestation record`, with that path as the result's `command`), and
  their negated flags `--no-apply`, `--no-review-content`, `--empty-evidence` and `--no-json` are
  no longer parsed. `host run` takes `--root`, which binds before `--` as `--json` and `--wait`
  already did; the documented `ethos host run [--wait <seconds>] -- <command...>` is unchanged and
  still exits with the command's status without printing a result. The structured `next` takes
  these commands' effects, authority and deletion from their entries, and
  `ethos attestation --help --json` prints that group's part of the catalog.
- **Breaking:** the seven `ethos hook` commands are catalog entries that the generic adapter
  renders. A usage error names the command's full path (`command_usage_invalid:hook install`, with
  that path as the result's `command`), `ethos hook --help --json` prints the group's part of the
  catalog, and the structured `next` takes these commands' effects, authority and deletion from
  their entries.
- **Breaking:** `ethos hook install --authorize` without `--reset-state` exits 2 with
  `command_field_refused:authorize`; the authorization was ignored, since it authorizes only the
  state reset.
- **Breaking:** `ethos hook retire-supply` and `ethos hook retire-records` refuse `--authorize`
  without `--apply`, which their previews ignored, with exit 2 and
  `command_field_refused:authorize`.
- **Breaking:** `ethos hook admit` takes one path per `--paths`, so several paths after one flag
  exit 2 with `command_usage_invalid:hook admit`; paths given as words or by repeating the flag
  bind as before.
- **Breaking:** the hook commands' negated flags `--no-require-editor-root`, `--no-reset-state`,
  `--no-apply`, `--no-authorize` and `--no-json` are no longer parsed.
- **Breaking:** `ethos lane status`, `housekeeping`, `candidate`, `prewrite`, `start`,
  `refresh-base`, `archive-change`, `project`, `format`, `repair-paradigm`, `trust-commit-signer`,
  `repair-signature` and `redact private-addresses` are catalog entries that the generic adapter
  renders. A usage error names the command's full path (`command_usage_invalid:lane start`, with
  that path as the result's `command`), `ethos lane --help --json` prints the group's entries, and
  the structured `next` takes these commands' effects, authority and deletion from their entries,
  so a candidate refresh apply reads as `confirm-irreversible` and destructive. Their negated
  flags, such as `--no-apply`, `--no-check` and `--no-json`, are no longer parsed.
  `lane prewrite --patch -` now reads the patch from standard input as `--patch=-` did,
  `lane format` also takes its paths by `--paths`, and the CLI, not the operation, reads standard
  input.
- **Breaking:** `ethos lane housekeeping`, `refresh-base`, `project`, `format`,
  `trust-commit-signer`, `repair-signature` and `redact private-addresses` refuse `--authorize`
  without `--apply`, which their previews ignored, with exit 2 and
  `command_field_refused:authorize`.
- **Breaking:** `ethos lane candidate` refuses a field outside the mode it selects, with exit 2 and
  `command_field_refused:<field>`: `--authorize` or `--confirm-irreversible` on a bootstrap,
  `--authorize` without `--apply`, `--confirm-irreversible` outside a refresh apply, `--path` on a
  refresh or a materialization, and the materialization's `--preserved-preimage`,
  `--retention-ref`, `--reason` and `--expect-state` outside `--materialize`. `--materialize` with
  `--refresh-from-accepted` exits 2 with `command_operation_unmatched:lane candidate` instead of
  the `candidate_mode_conflict` gap.
- **Breaking:** `ethos lane prewrite` takes one path per `--paths`, so several paths after one flag,
  as in `--paths a b` or `--paths=a b`, exit 2 with `command_usage_invalid:lane prewrite`; paths
  given as words or by repeating the flag bind as before.
- **Breaking:** `ethos lane redact private-addresses --apply --verify` exits 2 with
  `command_operation_unmatched:lane redact private-addresses`; the verify ran and `--apply` was
  ignored.
- **Breaking:** `ethos lane retire abandon`, `recover`, `absorbed-ref`, `superseded` and `landed`,
  `ethos lane lease renew`, `resume`, `reacquire` and `takeover` and `ethos lane handoff transfer`,
  `export`, `import` and `revoke-source` are catalog entries that the generic adapter renders, so
  no `lane` command keeps a parser of its own. A usage error names the command's full path
  (`command_usage_invalid:lane retire landed`, with that path as the result's `command`), an
  unknown subcommand names its group (`command_usage_invalid:lane retire`, also for
  `lane redact`), `ethos lane retire --help --json`, `lane lease` and `lane handoff` print their
  group's entries, and their negated flags, such as `--no-apply` and `--no-review-content`, are no
  longer parsed. The structured `next` takes these commands' effects, authority and deletion from
  their entries, so a rendered retirement, Lease or handoff step names its form, a takeover
  preview reads as `attestation` as its apply does, and `lane handoff import --apply` adds
  `host-write`, since the import adds a worktree. A Lease result whose verdict is `unknown` reports
  the state `unknown` instead of `blocked`, as every lane result does.
- **Breaking:** `ethos lane retire abandon`, `recover`, `absorbed-ref`, `superseded` and `landed`
  and `ethos lane lease reacquire` refuse `--authorize` without `--apply`, which their previews
  ignored, with exit 2 and `command_field_refused:authorize`, and `lane retire absorbed-ref`
  refuses `--confirm-irreversible` without `--apply` alike.
- **Breaking:** `ethos lane retire abandon` selects its receipt by `--receipt` alone:
  `--receipt-sha256` without `--receipt`, which ran the receipt path with an empty receipt, exits 2
  with `command_field_refused:receipt_sha256`, and the derivation's `--branch`, `--path`,
  `--reason-code`, `--reason` and `--review-content` beside `--receipt`, which the receipt ignored,
  exit 2 with `command_field_refused:<field>`. `--apply` without `--receipt` keeps its
  `lane_retirement_receipt_required` gap.
- **Breaking:** `ethos lane handoff export` no longer takes `--ttl-seconds`, which no export read;
  it exits 2 with `command_usage_invalid:lane handoff export`.
- **Breaking:** the `docs-registry` gate's provider is
  `ethos.application.docs_registry:docs_registry_report`; a gate registry that still names the
  former provider in the root CLI's reference module no longer resolves it. The provider checks
  each documented command example against the catalog's command and group paths and the `mcp`
  launcher instead of building the command line, and an unknown example's
  `unknown_ethos_command_example` gap names every word before its first option, or `ethos` when it
  starts with an option.
- **Breaking:** the structured `next` reads every ETHOS argv through the catalog alone: an argv that
  selects no catalog operation, including one whose words name no catalog command, such as
  `ethos mcp` or a retired command, reports the `opaque` effect, `destructive` and `human` with an
  empty `form`. Before, `ethos mcp` read `execute` and `opaque`, and another argv that names no
  catalog command read `local-evidence-write`, with `execute` or `local-write` by its flags, not
  destructive, and the authority of its strongest flag.
- **Breaking:** a group's `--help --json` lists its own commands in full and its nested groups by
  name and help in `data.groups`, so `ethos lane --help --json` lists the twelve `lane` commands and
  the `lane redact`, `retire`, `lease` and `handoff` groups within the 48 KiB help budget instead of
  moving every `lane` command to the bound detail; bare `ethos --help --json` adds the shown groups
  `attestation` and `host`.
- A gate registry whose `default` proof set is narrower than `full` now refuses to load when
  the dependency closure of `default` holds a gate that is not offline or that is a package
  gate: `default proof gate is not an offline source check`. A registry whose `default` equals
  `full`, as every governed repository's undeclared sets do, is unaffected.
- A failure inside one gate no longer crashes or empties the proof. Any exception that one
  provider or one gate raises becomes that gate's own outcome, and every other gate keeps running
  and keeps its evidence. A timeout stays `unknown` with `gate_timeout:<gate>`; a failure that
  carries a decision keeps its verdict class and gaps; any other error blocks with
  `gate_runner_error:<gate>` or `gate_provider_error:<gate>:<provider>`, recording its type,
  message and raising frame. A provider report that JSON cannot hold fails its provider instead
  of the proof's artifact, and an interrupt still stops the run.
- The root SDK functions run the request their selection validated, as the CLI and the MCP tools
  already do: each catalog operation maps to one implementation in
  `ethos.application.catalog.IMPLEMENTATIONS`, so a list arrives as a tuple,
  `land_repository(root, apply="false")` previews as it selects, `prove_repository(root, {...})`
  returns its refusal instead of raising `AttributeError`, and a mapping whose `root` entry is the
  very `root` argument now runs where it was refused. Names, keyword signatures, defaults and
  docstrings are unchanged.
- The CI model that adopters render their workflows from pins `jdx/mise-action` v5.2.7, whose
  download failures log the HTTP status and host and whose retries back off longer.
- `next.form` names a root command's catalog operation, whose effects, destructiveness and
  authorization `next` carries: `ethos prove --json` and `ethos land --closeout --json` read, and
  `ethos publish` reads and remote-reads. A root argv that selects no operation is `opaque` and
  destructive, and a person decides it. The result schema admits the authorization `delegation`,
  which no step emits yet.
- `ethos land --closeout` without `--apply` no longer rebinds worktrees left on renamed legacy role
  refs. It reports `branch_role_rebinding_pending:<ref>`, and `ethos status` names the same, with
  `ethos land --closeout --apply --authorize --expect-head <head>` as the next step, which binds
  each worktree by compare-and-swap of its `HEAD` and binds nothing when refused. A legacy role
  rename needs Git 2.46 or later and otherwise refuses with `branch_role_rename_git_unsupported`
  before moving any ref. The rename preview no longer needs `--authorize`, and `next` for
  `ethos land --closeout --json` no longer reports a local write.
- A reviewed lane abandonment keeps its reviewed nodes in one content-addressed manifest under the
  store's `requests/lane-retirement-manifest/`, which its request and terminal receipt bind by
  digest, size and per-root totals, instead of carrying every node inline in both. A terminal
  retirement deletes its manifest unless another request without a terminal receipt binds it. A
  missing or altered manifest refuses removal and selects a fresh content review, and a request
  written before this change no longer applies: its recovery names a fresh content review of the
  same target.
- The shared operations moved from `ethos.domain` to `ethos.application`: `inspect_repository`,
  `plan_repository`, `adopt_repository`, `land_repository` and `publish_repository` are now in
  `ethos.application.inspection`, `ethos.application.plan`, `ethos.application.adoption`,
  `ethos.application.land.operation` and `ethos.application.publication.operation`. Proof joins
  them as `prove_repository` in `ethos.application.proof.operation`. The SDK is not qualified for
  0.2.0; callers of the old paths update their imports.
- The packaged `ethos-repository-work` Skill and the quickstart tell agents to act on the typed
  `next` step: run `next.argv` only for a `command`, take a `decision` to the person, and read
  `next_action` as its rendering for people. The package acceptance readers follow `next` too.
- A Python test run whose tests all pass but whose coverage is below the declared floor now blocks
  with `quality_behavior_coverage_below_floor` instead of `quality_behavior_tests_failed`, and its
  coverage evidence names the floor.
- The paradigm reports every `rules.toml` table that no reader consults as `rules-binding`, and
  `ethos lane repair-paradigm --apply` deletes it, or the file once nothing remains. Its readers
  consult `[paradigm]`, `[profiles]` and `[[rule]]`; `[artifacts]` and a `[quality]` table that
  holds `code_size` keep their own gaps, and a bare value stays reported without a repair.
- The paradigm reports every key of the release binding's `[release]` table other than `mirror`
  as `release-binding`, with or without release tags, and `ethos lane repair-paradigm --apply`
  deletes it; `version_source` and `tag_pattern` there had no reader.
- Every governed repository keeps a version identity, whether or not it tags releases: `VERSION`
  as the only version source and a Keep a Changelog `CHANGELOG.md`. Only the tag pattern stays a
  release check, and the license grant stays a duty of released repositories. A missing `VERSION`
  names a manifest's version in its repair and is never seeded; the repair creates an absent
  changelog, and `ethos form` writes `VERSION` `0.1.0-alpha.0` and the changelog. A literal
  `pyproject.toml` `project.version` equal to `VERSION` now counts as its projection, as a
  `package.json` version does.
- The locks take the newest stable releases at least 24 hours old, among them Cyclopts 5.4.0,
  Pydantic 2.14.3, Ruff 0.17.4 and OpenSpec 1.16.1, with the glob 14.0.4 and minimatch 11.0.5
  overrides. The declared floors of cel-expr-python, Cyclopts, Pydantic and Ruff rise to their
  locked versions.
- 0.2.0-beta.7 upgrades directly from 0.2.0-beta.6, 0.2.0-beta.5, 0.2.0-beta.2 and 0.2.0-alpha.29,
  the releases that governed adopters select. Its hosted journey upgrades from each of them on macOS
  arm64 and Linux x64. It keeps result
  schema 3.
- Not qualified by this beta:
  - a rollback after the declaration repair, which the journey reports as
    `not_qualified`;
  - the adopter journey on Linux arm64, which 0.2.0 declares but no hosted job runs yet; the Linux
    arm64 runtime is qualified by its release leg's install smoke and
    inventories;
  - the adopter journey on Windows, which no hosted job runs yet; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - npm 12.2.2, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. No npm release fixes them yet, so ETHOS
    reports them and does not
    block.
  - In a lane whose selected runtime is an older release, a newer runtime's `ethos` console
    re-executes in the selected runtime, so a preview such as `ethos lane repair-paradigm` answers
    with the older build's result, which can read as nothing to do. To preview with the newer build,
    run its interpreter directly, as in
    `<runtime>/python/bin/python -B -I -m ethos.cli lane repair-paradigm --root <lane> --json`, or
    select it first. A result from 0.2.0-beta.6 or later names the build that answered in
    `summary.runtime`.
  - An installation that only a moved, unmounted or deleted repository recorded stays in the shared
    store, because no command releases an absent consumer yet; `hook install`'s cleanup report lists
    such consumers under `absent`.

### Fixed

- Cancelling a command no longer fails cleanup when Darwin refuses the group signal while the group
  leader is still exiting: the process owner waits within its reaping grace for the leader to become
  reapable, and a lasting refusal still fails as a survivor.
- Landing's predecessor policy probe is bounded by the gate deadline instead of the tool deadline,
  so a landing under host load waits for the installed runtime's plan instead of refusing with
  `predecessor_policy_probe_timeout`.
- The paradigm no longer judges a retained original that the docs registry verifies as an authored
  document: its front-matter, decision-record-name, authored-name and formatter checks skip it, and
  `ethos lane repair-paradigm` plans no edit of it. A changed, mode-mismatched, unobserved or
  malformed original keeps every check.
- ETHOS reads its own options only before `--`, so `ethos host run -- <command...>` passes every
  later token to the command. After `--`, `--version` printed ETHOS's version instead of running
  the command, `--json` turned ETHOS's own failure into a JSON frame, and `--root` bound the
  repository when no `--root` came before `--`.
- The Go gates run the `go` that ETHOS resolved with that executable's own root. An ambient
  `GOROOT` that the repository's locked tools did not set selected another Go's tools, and the
  gates failed with a compiler version mismatch; a `GOROOT` that the locked tools set still applies.
- `ethos lane handoff revoke-source` with a package whose manifest is missing or unsafe blocks with
  the manifest's own gap, such as `handoff_manifest_missing`, instead of a validation message.
- The Python behavior probe syncs its temporary test environment offline and then renews the access
  time of every file and directory in it before it runs the tests, keeping each modification time
  and never following a symlink. On macOS, that environment's sources had kept the uv cache's old
  access times, so a full proof that ran over 03:35 local time could lose them when macOS removed
  per-user temporary files not accessed for three days.
- `ethos lane housekeeping --apply --authorize` keeps a detached worktree whose `HEAD` no retaining
  ref reaches, reporting `worktree_head_unreachable`, or `worktree_reachability_unavailable` when
  Git cannot answer, and one that holds ignored files outside the regenerable roots, a root `.venv`
  or `node_modules` and a `__pycache__` whose bytecode sits beside its sources, reporting
  `worktree_ignored_content`. Retaining refs are heads, tags, remote-tracking refs and
  `refs/keep/*`.
- `hook install`'s shared-store cleanup treats a consumer whose path no longer exists as unknown
  liveness: it keeps that consumer's record and every installation the consumer recorded, and its
  cleanup report lists the consumer under `absent`, so a moved or unmounted repository keeps its
  pinned runtime.
- Gate verification reads another ETHOS process's bounded result in full too: a gate whose command
  prints an ETHOS result reports the complete gaps of its bound detail, and a detail that cannot be
  read leaves the gate `unknown` with the expansion's own gap.
- The semantic closure no longer counts a bare word in prose or code, such as
  `importlib.metadata.distributions`, as a consumer of a retired directory of the same name: a bare
  word names a directory only in a Markdown link, and a path literal such as `legacy/` still names
  one.
- The MCP server and lane merges strip surrounding whitespace from `ETHOS_ACTOR`, as every other
  reader of the variable already did.

### Removed

- ETHOS's own `shell-lint` gate, its Nox session and its pre-commit hook. The paradigm already
  refuses every tracked script that is not recorded generator output, so the gate had nothing to
  judge; `.shellcheckrc` stays as the paradigm's declared ShellCheck carrier. The shipped shell
  format rows now name that refusal and `ethos prove --json` instead of the removed session.
- **Breaking:** `ethos publish --apply` without `--receipt`, with or without `--ref`, `--peer` or
  `--retire`, the MCP `publish` tool's `apply` without `receipt`, and with them the readiness state
  `publication_deferred`. Run
  `ethos publish --ref <ref> --probe-remote --expect-head <head> --json`, then its `next`.
- **Breaking for `npm run ethos`:** the npm launcher under `distributions/npm`, its test and the
  root `ethos` and `test:npm` scripts. Run the installed `ethos`, or `uv run ethos` from a checkout.
  `VERSION` is now the release version's only carrier.

## [0.2.0-beta.6] - 2026-11-07

### Changed

- **Breaking for agent kits: result schema 3.** A schema-2 payload is refused, and no schema-2
  reader remains.
  - Every JSON result fits its budget: 16 KiB, or 32 KiB for `plan`. A larger result keeps its wire
    fields, its small `data` entries and each failing step's first 20 output lines, and adds a
    top-level `bound`. `bound.detail` names the digest-bound artifact of the full result, which
    `ethos.result.expand_result` reads. Detail older than seven days is removed whenever new detail
    is written.
  - `summary.runtime` names the product version, distribution version and source commit of the
    build that produced the result.
  - `next` is the step that `next_action` renders, as data. A `command` carries its exact ETHOS
    `argv`. `effects` are ordered `read`, `remote-read`, `execute`, `local-evidence-write`,
    `local-write`, `host-write`, `remote-write` and the unbounded `opaque`. `authorization` is the
    strongest authority token in the argv (`apply`, `authorize`, `confirm-irreversible`,
    `attestation`), `none`, or `human` for a decision or an opaque step. `destructive` says whether
    the argv selects the deletion of something it does not recreate; cleanup that another operation
    performs under a liveness check is not counted, and that operation reports it in its result.
    `form` stays empty until command forms are declared. `binding` names the values the argv binds.
  - A decision whose text is one exact ETHOS argv carries that argv with authorization `human`, for
    a person to approve. Kits run only `kind == "command"`.
  - Plain `hook install`, `lane start --apply` and `lane candidate --apply` still retire unused
    runtime generations under that liveness check, and report it.
- **Breaking:** a retirement receipt applies only with `--retire`, and a publication receipt refuses
  it. Either mismatch refuses with `remote_publication_receipt_retire_mismatch` before any peer
  effect. The dry run's continuation carries the flag.
- **Breaking:** `ethos lane candidate --refresh-from-accepted --apply` refuses with
  `candidate_refresh_unaccepted_commits` when the candidate holds commits that accepted does not
  contain, unless `--confirm-irreversible` is given.
- **Breaking: the publication declaration carries no peer coordinate and no unexecuted command.**
  `.ethos/release.toml` no longer takes `forge_repository` in a peer, nor
  `local_verification_command` and `local_installation_command` in `[publication]`. The loader
  refuses each with `publication_declaration_field_retired:<field>`, the paradigm reports it, and
  `ethos lane repair-paradigm --apply` removes it without echoing its value. A declaration without a
  `[publication]` table declares no peers.
- Review observation resolves a peer's web repository from the local
  `remote.<name>.forgeRepository`, else from an `http` or `https` remote without userinfo. An
  SSH-only peer stays unknown with `forge_repository_unresolved:<name>`, and its next action is the
  `git config --local` command that records the web repository.
- The local CI fallback is publish's own admission of the proof Attestation for its head. The
  `local_ci` session and its evidence reader are gone.
- **Breaking for rollbacks:** `ethos hook install --runtime <older>` refuses with
  `runtime_rollback_declaration_repaired`, before it pins or selects anything, when the older
  runtime refuses the root's repaired declaration. First restore the predecessor's declaration in a
  lane whose HEAD contains the accepted tip. `status` names the supported rollback command whenever
  a ROLLBACK runtime is held.
- An invalid profile's result names each problem in `data.profile_problems` by its kind and key
  path, at most 20, with their count, and never by its value.
- 0.2.0-beta.6 upgrades directly from 0.2.0-beta.5, 0.2.0-beta.4, 0.2.0-beta.2 and 0.2.0-alpha.29,
  the releases that governed adopters select. Its hosted journey upgrades from each of them on macOS
  and Linux and repairs the declaration on the way.
- Not qualified by this beta:
  - a rollback after the declaration repair, which the journey reports as `not_qualified`;
  - the adopter journey on Windows, which no hosted job runs yet; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - npm 12.2.2, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. No npm release fixes them yet, so ETHOS
    reports them and does not block.
  - On macOS, a full proof that runs over 03:35 local time can lose sources from its temporary
    environment and fail with an import error. At that time macOS removes per-user temporary files
    that were not accessed for three days, and files that uv installs keep its cache's old access
    times. A rerun passes.
  - `ethos lane housekeeping --apply --authorize` removes clean detached worktrees below temporary
    roots without checking that another ref still reaches their `HEAD`.
  - `hook install`'s shared-store cleanup treats a consumer path that no longer exists as released,
    so a moved or unmounted repository can lose its pinned runtime until it runs `hook install`
    again.

### Fixed

- A gate provider whose report returns after its deadline keeps that report. The gate stays unknown
  with `gate_timeout:<gate>`, and the diagnostic names the provider, its bound and its elapsed
  seconds.
- ETHOS reads another ETHOS process's bounded result in full before it reads a moved or shortened
  field. This covers landing's predecessor policy probe, which had blocked every self-hosted
  landing, the candidate reference-transaction reader, the hosted verification receipt and the
  rollback preflight. `ethos.result.expand_result` returns the result as its producer wrote it.
- Archive resolution stops at the commit that current history holds, so a fast-forward lane refresh
  no longer makes the roots at its new head refuse with `openspec_archive_attestation_ambiguous`.

## [0.2.0-beta.5] - 2026-11-07

### Added

- `ethos prove --readiness --execute` runs the full plan's readiness tier alone: every gate that is
  not a test or package gate and does not depend on one. It never waits for the proof slot or host
  load, writes no attestation, can never satisfy landing, and reports each test and package gate as
  `not_run`.

### Changed

- The paradigm's private-address class no longer includes the IPv4 and IPv6 loopback and
  link-local literals. They disclose no peer, and in adopters they often carry security controls.
  ETHOS's own product boundary still refuses them on its product surfaces.
- The locks take the newest stable releases at least 24 hours old, among them coverage 7.17.2,
  Syft 1.57.0 and Grype 0.121.2. The declared floors of filelock, platformdirs and ty rise to their
  locked versions.
- ETHOS's CI refuses a stale supply image before any proof gate. The image binding records the
  commit its image was built from, and the CI projection check refuses with
  `supply_image_stale:<path>` when one of the image's inputs changed since.
- 0.2.0-beta.5 upgrades directly from 0.2.0-beta.4, 0.2.0-beta.2 and 0.2.0-alpha.29, the releases
  that governed adopters select. Its hosted journey upgrades from, and rolls back to, each of them
  on macOS and Linux. It changes neither the result schema nor the release declaration, so adopter
  kits and declarations move unchanged.
- Not qualified by this beta:
  - the adopter journey on Windows, which no hosted job runs yet; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - npm 12.2.2, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. No npm release fixes them yet, so ETHOS
    reports them and does not block.

### Fixed

- Locked npm tools resolve under mise 2026.11.2.
  - **Cause.** mise 2026.11.2 resolves a locked npm tool from the aube lock sidecar that its lock
    names, under `.config/mise/locks/<tool>/<version>/`. ETHOS resolved the supply in a copy that
    held only the mise configuration and lock, so those tools read as not installed, and adopters'
    behavior gates refused with `mise_supply_incomplete`.
  - **Fix.** The supply closure carries every file of each sidecar directory that the lock names,
    and checks each again against the repository before mise runs. A sidecar directory outside the
    repository refuses with `mise_lock_sidecar_outside_root:<directory>`, and a changed sidecar
    refuses as a changed version carrier.
  - **Trust.** From mise 2026.11.2, native mise also resolves a locked aube install for an
    untrusted copy. ETHOS still records and carries no trust of its own.

## [0.2.0-beta.4] - 2026-11-06

### Fixed

- Windows runtimes are published again.
  - **Cause.** Syft classifies Node.js only in a file named `node`, so the inventories of a Windows
    archive missed its bundled `node.exe`, and both Windows release legs of beta.3 failed their
    component check. The upstream report is
    [Syft issue 5533](https://github.com/anchore/syft/issues/5533).
  - **Declaration.** When the catalog lacks the runtime's Node executable, the inventory owner
    declares it in both inventories from the locked Node supply. The declaration is bound to the
    shipped file's SHA-256 and to the archive's runtime platform. It carries Syft's identity fields
    and `foundBy` `ethos-locked-supply`.
  - **Refusal.** A different file refuses with `release_inventory_component_unverified:node`.
  - **Scan.** The binary scan matches the declared Node as it matches Syft's own record, and no
    longer lists that file as unidentified.
  - **Removal.** The declaration lapses once a locked Syft classifies `node.exe`.
- A release names every declared platform it does not publish.
  - Each release leg declares whether its platform is required. The workflow's failure tolerance
    and the assembler's `--required` and `--optional` hosts derive from that declaration.
  - A failed optional leg is left out with the cause `leg_incomplete`. The notes say that an
    adopter that installs ETHOS on such a host keeps its current release.
  - Assembly refuses an undeclared host. CUE refuses an emulated required leg and an optional
    journey leg.
  - beta.3's notes needed a hand amendment for this.
- Release assembly checks each leg's source commit against the release head, and its distribution
  version against the tag.
- Repository sessions obtain Gitleaks, Syft, Grype and Node through the repository's own mise.
  - A hosted job no longer depends on which tools its staging list fetched. beta.3's release runs
    failed on Syft, and then on Grype, for that reason.
  - The staging command accepts every registered native tool.
- The dependency audit rides out network resets from OSV with a bounded backoff. It reports a
  Python audit that produced no output by its native reason, instead of as an unidentified finding.

### Changed

- 0.2.0-beta.4 upgrades directly from 0.2.0-beta.3, 0.2.0-beta.2 and 0.2.0-alpha.29, the releases
  that governed adopters select. Its hosted journey upgrades from, and rolls back to, each of them
  on macOS and Linux.
- Each host-conformance leg that matches a release leg's runner and Python catalogs the runtime
  archive that its install smoke kept, on every commit, so the release's inventory step no longer
  first runs at release time.
- Not qualified by this beta:
  - the adopter journey on Windows, which no hosted job runs yet; Windows runtimes are qualified by
    their release legs' install smoke and inventories;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - npm 12.2.2, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. No npm release fixes them yet, so ETHOS
    reports them and does not block.

## [0.2.0-beta.3] - 2026-11-06

### Added

- Each release publishes two inventories beside every runtime archive: an SPDX 2.3 SBOM, for
  consumers, and a Syft JSON inventory that captures Go symbols, for binary scans. Both name the
  archive's published file and SHA-256, are covered by `SHA256SUMS` and the build provenance
  attestation, and must hold every component that the runtime's owners declare: the bundled Go
  tools, uv's crates, Node and each shipped Python distribution. An inventory that names another
  archive, or a second declaration, stops the release. So does a required platform without both
  inventories. An optional Windows platform without both is left out, and the release notes name
  it.
- A release run reports the binary-level advisories of the inventories it published, in a
  read-only `release-binary-scan` job that never blocks the release. Its report names Grype and
  its database, each archive's digest, one row per archive, package, version and advisory, the
  executables that no package identifies, and any platform it could not scan. A `scan_tag`
  dispatch scans an already published release again from its inventories. On alpha.29's macOS
  archive the symbol-capturing inventory yields the same 63 advisories as a direct scan of the
  runtime, where an SPDX input yields 113.
- `ethos land --retag <tag>` re-creates a signed release tag whose target a completed signature or
  history repair replaced, on the mapped replacement commit, with the original name, tagger, date
  and message; only the target and the signature change. The preview names each refused tag with
  its gaps and reports one plan digest, and `--apply --authorize --expect-plan-digest <digest>`
  moves the tag refs and records one `release:mapped-retag` attestation per tag. A pruned original
  is restored from the repair's backup bundle. Publication qualifies the re-created tag by the
  proof that its original release record embeds.
- A Work Lane's holder reads and renews its Lease through native commands. `ethos status` names
  `lease_generation`, `lease_expires_at` and `lease_seconds_left` in its summary, which stays inline
  when the detail moves to an artifact, and points at the renewal with less than two hours left, or
  at resumption once the Lease has expired. `ethos lane lease renew` and `resume` without
  coordinates preview from the current Lease and return the exact apply command; an apply without
  all four coordinates refuses with `lease_coordinates_required`.

### Changed

- 0.2.0-beta.3 upgrades directly from 0.2.0-beta.2 and from 0.2.0-alpha.29, the releases that
  governed adopters selected when it was released. Its hosted journey upgrades from, and rolls back
  to, each of them on macOS and Linux.
- A command now reports `unknown` where it reported `block` before: for a gate that timed out, a
  command that is absent and a prerequisite whose state is unknown. A script that reads ETHOS
  verdicts treats `pass`, `block` and `unknown` as the whole closed set and stops on anything that
  is not `pass`.
- Not qualified by this beta:
  - the adopter journey on Windows, which no hosted job runs yet;
  - interruption recovery and uninstall while a consumer runs, which the journey reports as
    `not_qualified`;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - npm 12.2.2, the registry's latest, bundles glob 13.0.6 and minimatch 10.2.5, which
    GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 name. No npm release fixes them yet, so ETHOS
    reports them and does not block.
  - The dependency audit gives up on one network reset from `api.osv.dev`, and a proof then names
    only `finding_identity_unavailable` instead of the reset.
- A result for a gate that the plan does not declare is `gate_undeclared:<gate>`, so
  `gate_unknown:<gate>` means only a gate whose verdict is unknown.
- The Python lock moves to the newest releases that have been public for at least 24 hours:
  coverage 7.17.1, dnspython 2.9.2, filelock 4.2.8, joserfc 1.8.0, platformdirs 4.14.4,
  python-discovery 1.9.4, uncalled-for 0.4.2 and virtualenv 21.15.5. filelock 4.2.9 and
  platformdirs 4.14.5 were younger than that and wait for the next move.
- The kernel schema identifiers move to `https://ethos.invalid/schemas/<name>`, a name reserved
  never to resolve.
- The `release-sbom` gate catalogs the runtime archive that the install smoke keeps, instead of
  the wheel, and now follows `local-install-smoke`. The wheel-only SBOM, which listed one package
  and no purls, is gone.

### Fixed

- `ethos prove --json` keeps each failed gate's own cause after its class code (GitLab issue #2).
  A gate that times out reports `gate_unknown:<gate>` and then `gate_timeout:<gate>`, and the
  proof's verdict stays `unknown` instead of `block`. The result carries one bounded diagnostic per
  failed gate, with its kind, timeout, elapsed time and the count of codes beyond five that it
  omits, and its next action names the timeout to raise. Before, the cause appeared only in the gate
  events and the proof artifact.
- A gate whose prerequisite is unknown, or whose command is absent, is `unknown`; a failed
  prerequisite still blocks it.
- A refusal reports every gap it found, not only the first, and keeps the verdict class that its
  producer declared: a Git timeout and an unknown Git compare-and-swap outcome are `unknown`.
  Status keeps an unknown OpenSpec resolution `unknown`, and a retirement failure keeps its gap's
  subject and the partial-retirement gap.
- The integrity gate reports a generated artifact or received archive whose bytes differ from its
  native owner or pinned original as `block`, with `source_generated_bytes_mismatch:<path>`,
  `source_upstream_member_mismatch:<path>` or `source_upstream_archive_digest_mismatch:<path>`. A
  member it cannot read or compare stays `unknown` with `source_integrity_unproven:<path>`.
- A locked supply refusal blames jdx/mise#15363 only under mise 2026.11.0 and 2026.11.1, and points
  to mise 2026.11.2 or later, which fixes it. Under 2026.11.2 it names trust or installation, as it
  does for an earlier mise.
- A gate child's mise no longer reads the operator's own configuration. The locked execution
  environment stopped mise's configuration walk only at a temporary directory, so a `mise` run from
  the repository went up to the home directory and loaded `~/.config/mise/config.toml` and its
  `conf.d` files as an ancestor's. archpub's npm test took the operator's npm 12.2.2 that way. The
  walk now also stops at the repository's parent, as resolution already did.
- The release journey upgrades from the latest earlier release that GitHub published, not merely
  from the next changelog entry. 0.2.0-beta.1 was tagged but never published, so beta.2's journey
  failed to download it. The receipt names each skipped version as `skipped_unpublished`, and a
  forge error other than a missing release refuses instead of skipping.
- A beta's journey now has to cover every release that governed adopters still upgrade from.
  beta.2 was qualified only on the upgrade from alpha.30, while 8 of 12 governed repositories
  were still on alpha.29. The `journey_previous` dispatch input names earlier published prereleases,
  comma-separated. The journey upgrades from each one, and rolls back to it, in its own host
  store. The receipt lists every predecessor in `previous`, and keys `upgrade_and_rollback` by
  predecessor tag. A name that is not an earlier published release refuses before any download.
- A release tag that an earlier ETHOS released publishes on the proof its own release effect
  bound, verified as recorded from the copy that effect embeds: its identity, schema, subject,
  tree, artifact custody and recorded policy digest. Before, every publication re-judged it
  against the policy the running runtime compiled for the old source, so after a policy change
  every historical tag refused with `proof_attestation_repository_policy_mismatch`, also when
  every peer already held it. A missing, altered or inconsistent bound proof refuses by name, and
  branches keep the current policy. A request that changes no peer now reports
  `remote_push: already_applied`. DR-0018 records the rule.

### Security

- Commit and tag admission refuse a message that names a private-class network address: an
  RFC 1918 or RFC 4193 literal, a loopback or link-local literal, or a host under `.local`,
  `.internal`, `.lan` or `.home.arpa`. The `commit-msg` hook reads the whole message above Git's
  scissors line, and publication judges every commit and tag that it introduces. The gap names
  the class and the revision, never the address. Documentation addresses, reserved example names
  and `localhost` pass.
- ETHOS's own secret scan refuses the same addresses in tracked and staged content. It never reads
  history, and adopters' Gitleaks configurations are unchanged.

## [0.2.0-beta.2] - 2026-11-05

### Added

- `ethos host run [--wait <seconds>] -- <command...>` runs one heavy local command once the
  host-wide queue admits it, and exits with the command's own status.
  - The queue is one per host. It admits runs in arrival order, up to the slots that `host.toml`
    in ETHOS's host root declares, and a holder that exits frees its place without cleanup.
  - A full proof takes the same host slot after its repository's proof slot, so the proofs of two
    repositories no longer overlap.
  - The child receives `ETHOS_HOST_ADMISSION`, so work that it starts joins the admission instead
    of queueing again. It also receives a worker cap in `ETHOS_HOST_CPU_CAP` and
    `PYTEST_XDIST_AUTO_NUM_WORKERS`: the CPUs that `reserved_cpus` leaves, at least one.
  - A wait that reaches its bound names the holder's repository, executable and start time.
  - Only work that runs through ETHOS joins the queue. Renders, model runs and other test runners
    join it by wrapping their command in `ethos host run`.
- `host.toml` declares the host's `slots` (default 1), `reserved_cpus` (default 0) and
  `load_limit`. An out-of-range value is refused with a named gap and never clamped.

### Changed

- 0.2.0-beta.2 is the first published beta. It upgrades directly from 0.2.0-alpha.30, because
  0.2.0-beta.1 was tagged but never published.
- A full proof's load admission waits for two consecutive 1-minute load samples within the limit,
  instead of one, so a short dip between busy phases no longer admits it. The limit comes from
  `ETHOS_PROOF_HOST_LOAD_LIMIT`, then `host.toml`'s `load_limit`, then half the CPUs. A wait that
  reaches its bound names the load, the limit and where the limit came from.
- Not qualified by this beta:
  - the adopter journey on Windows, which no hosted job runs yet;
  - a repository's exit from ETHOS's hook runtime, which has no native command yet;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - `ethos prove --json` reduces a gate's own cause, such as `gate_timeout:<gate>`, to
    `gate_unknown:<gate>` or `gate_failed:<gate>`, and reports a proof whose gate timed out as
    `block`. The gate events and the proof artifact keep the cause.
  - jdx/mise#15363 upstream, which ETHOS refuses with its cause.

### Fixed

- `ethos lane retire absorbed-ref` previews the deletion with the same predicates that the
  reference-transaction hook applies. A ref that the hook would refuse now blocks the preview with
  the hook's own gap, instead of an apply that the hook then refuses.
- A legacy role ref whose standard successor already holds its exact commit can be retired on its
  own, without renaming any other legacy role.
- The Skill portfolio report names each package directory under the Skills root that no active
  record or retirement routes, as `skill_package_unregistered:<directory>`.
- The generated Windows verification jobs retry their source checkout up to three times. A Windows
  runner can briefly hold the executables of the previous job, which made `git clean` fail on
  back-to-back jobs. Adopters receive the retry when they regenerate their CI projections.

### Security

- The locked npm moves to 12.2.2, which bundles undici 6.29.1 and ip-address 10.7.5. That removes
  six of the eight advisories that the `0.2.0-alpha.22` entry lists from the wheels and installed
  runtimes:
  - undici: GHSA-2m5v-pch6-74hx, GHSA-4qv8-2p9j-2685, GHSA-9fm3-97px-rjf6, GHSA-qrxm-fqhp-jwvm
    and GHSA-xjj6-f33q-929c;
  - ip-address: GHSA-rxp7-6hxx-x8q5.

  The owner took npm 12.2.2 before its 24-hour release age, as an exception to the supply rule,
  because it fixes known vulnerabilities in what ETHOS ships.

- Two advisories remain, because npm 12.2.2 still bundles glob 13.0.6 (GHSA-3g3m-2fjr-6pw4) and
  minimatch 10.2.5 (GHSA-g3hv-75wg-m249). No npm release fixes them, so the release build's audit
  reports them as unfixed upstream. It reports no other advisory.

## [0.2.0-beta.1] - 2026-11-04

### Changed

- Note, 2026-11-05: 0.2.0-beta.1 was tagged (`v0.2.0-beta.1`) but never published. The first
  release run had no macOS runtime, because GitHub cancelled that build without a runner. The
  rerun's dependency audit then refused npm 12.2.1, once npm 12.2.2 fixed six of its advisories.
  The owner chose not to ship it; 0.2.0-beta.2 supersedes it.
- 0.2.0-beta.1 promotes the code of 0.2.0-alpha.30 without product changes.
  - Its tag waited for alpha.30's release run, which proves the adopter journey from the published
    artifacts on macOS and Linux: a cold install, host-store pinning, hook binding, a full proof
    and status, an upgrade from 0.2.0-alpha.29 with its rollback, and uninstall.
  - It also waited for hosted verification of this head on every supported platform.
  - alpha.30 closed the last known defect that could admit a wrong proof: a locked npm that Mise
    reported as missing resolved silently to Node's bundled npm.
- Not qualified by this beta:
  - the adopter journey on Windows, which no hosted job runs yet;
  - GitLab-hosted CI, GitLab publication and the Homebrew channel, which are not 0.2.0
    preconditions.
- Known open defects, none in a blocking class:
  - an absorbed-ref retirement preview that the reference-transaction hook then refuses;
  - no route to retire a legacy role ref that equals its standard successor;
  - unregistered Skill package directories that the portfolio report does not name;
  - jdx/mise#15363 upstream, which ETHOS refuses with its cause.

## [0.2.0-alpha.30] - 2026-11-04

### Changed

- Every ETHOS command now runs inside one invocation scope, which the entry point opens, so a
  command reads each immutable Git object and the running build once. Only `plan`, `status`,
  `adopt`, `land` and `publish` opened one before. The long-running MCP server keeps no invocation
  facts, since one process serves many requests. The 26 tests of
  `tests/unit/cli/test_contracts_land.py` start 9,415 native commands instead of 9,723.
- The Python lock moves Authlib to 1.9.3 and python-discovery to 1.9.2, the releases that had been
  public for 24 hours. `uv lock --upgrade --exclude-newer` applies that age, and a plain `uv lock`
  then removes the cutoff from the lock. filelock 4.2.8, platformdirs 4.14.4, python-discovery
  1.9.4 and virtualenv 21.15.5 were younger and wait for the next release.

### Fixed

- An executable that a declared Mise tool provides under its own name, such as `npm` for a locked
  `npm:npm`, must come from that tool's installed locked version, both from a locked tool and on a
  locked environment's PATH. Before, a locked npm that Mise reported as missing resolved silently
  to Node's bundled npm, so a gate could run the wrong tool and pass. A declared tool that nothing
  resolves yet blocks no other tool, so supply can still be provisioned on first use. A refusal now
  names the step that can help:
  - an earlier Mise, when Mise 2026.11.0 or later cannot use the lock's dependency graph in safe
    mode ([jdx/mise#15363](https://github.com/jdx/mise/issues/15363));
  - `mise trust`, for an untrusted root;
  - otherwise, `mise install --locked`.
- A failed save of the runtime inventory memo removes its temporary file after closing its stream,
  instead of leaving the file beside the memo.

### Security

- ETHOS reads the runtime inventory memo only from a directory and a file that the current user
  owns and that group and others cannot write. Before, another account that shared the data home
  through `XDG_DATA_HOME` could plant entries that made ETHOS reuse a digest for a payload file that
  account had changed. ETHOS creates the memo directory with mode `0700` and tightens an older,
  looser one when it next saves.
- The wheels and installed runtimes still ship npm 12.2.1 with the eight bundled advisories that
  the `0.2.0-alpha.22` entry lists, under the owner's acceptance until 2026-12-13 that the
  `0.2.0-alpha.29` entry describes. The release build's audit reports no other advisory.

## [0.2.0-alpha.29] - 2026-11-04

### Added

- Each release run attests the archives and wheels it publishes with GitHub artifact attestations
  before it creates the release, so `gh attestation verify` and Mise's GitHub backend can check
  that a file came from ETHOS's release workflow at its signed tag.
- A release run qualifies the prerelease it publishes on the adopter journey on macOS and Linux.
  Its `release-journey` job checks the platform archive against the release's checksums and build
  attestation, installs it through Mise, and proves a cold install, host-store pinning, hook
  binding, a full proof and status, an upgrade from the previous release with its rollback, and
  uninstall. A `journey_tag` dispatch runs the journey alone for an already published prerelease.
- A Change archives only after it cites every decision record that names it. When a record names
  an active Change's identifier in inline code, archive readiness, and with it the archive preview
  and the proof of that Change, reports `openspec_decision_uncited:<change>:<identity>` until one
  of the Change's artifacts contains the record's `DR-####` identity or file name.

### Changed

- A full executing proof runs its readiness gates, every gate that is neither a test nor a
  package gate, before it waits for its repository's proof slot and host load, and ends without
  waiting when one fails or when it plans no other gate. Its test and package gates still wait
  for admission, and no gate runs twice.
- The locked supply moves to the latest stable releases that ETHOS's constraints allow and that
  have been public for at least 24 hours, the release age Mise requires of its tools: Mise
  2026.10.25, which ETHOS's own repository now requires and its CI bootstraps with the release's
  official executable digests; Syft 1.56.0 and uv 0.13.7; and Cyclopts 5.3.3, FastMCP 4.1.6,
  filelock 4.2.7, python-discovery 1.9.1 and ty 0.0.96, with ETHOS now requiring Cyclopts 5.3.3,
  FastMCP 4.1.6, filelock 4.2.7 and uv 0.13.7 or later. The newer releases of Authlib, coverage,
  joserfc, python-discovery, uncalled-for and virtualenv were younger than that and wait for the
  next release.
- The shipped adopter CI model pins `jdx/mise-action` 5.2.6 by commit, which no longer hangs when
  a cache restore fails mid-download.
- GitHub runs ETHOS's full verification once for each published commit. A push to `main`, which
  moves only to the accepted commit that `dev`'s run already verifies, now runs only a
  `commit policy` job that admits the pushed range; host conformance, quality gates, external
  links, repository proof and package artifacts stay with `dev`'s run, as GitLab's `main` pipeline
  already leaves them to `dev`'s. A published commit costs about 320 GitHub job-minutes instead of
  about 640.
- A newer push of a proposal ref cancels the hosted run of its earlier push, whose head the ref no
  longer proposes: GitHub groups only proposal pushes by their ref, and GitLab cancels the jobs of
  the superseded proposal pipeline. No run of `dev`, `main`, a release, a manual dispatch or a pull
  or merge request is cancelled or queued, and a new `dev` commit no longer cancels a `dev`
  pipeline that still waits for its GitLab runner.
- The managed Ruff policy selects `docstring-extraneous-parameter` (`DOC102`), a preview rule enabled
  by its exact code, so a docstring that documents an argument its signature lacks fails lint in
  ETHOS and in every governed Python repository; `D417` already reports a missing one.
- Each hosted host conformance job uploads the stage timings of its package acceptance,
  `build/evidence/local-install/smoke.events.jsonl`, with its receipt `smoke.json`, also when the
  job fails.
- ETHOS's hosted CI installs the uv version that `.config/mise/config.toml` declares, read when
  the projections are compiled, instead of a version written into `.config/ci/pipeline.cue`. A uv
  upgrade edits the Mise configuration and its lock only.
- The shipped Vale policy ignores the directive lines of an Archify draft, `*.archify.md`: a line
  that starts with `@` and a directive name, such as `@source` or `@meta`, carries renderer
  arguments like paths and URLs, not prose. The rest of the draft keeps the full Markdown policy.
- ETHOS's module-layout gate refuses an identity forward in its product code: a module-level,
  undecorated function whose one statement returns a call to a function the module defines or
  imports, passing every parameter unchanged and nothing else. `openspec_base_command`, the last
  one, now owns the locked OpenSpec command resolution it used to forward to.
- A push of a proposal ref no longer runs GitHub's Windows on Arm host conformance, the slowest
  job of a proposal run: 71 minutes against 51 for the slowest native pair in run 41713822013.
  `dev`'s run of the landed commit, the proposal's exact commit, still runs it before the commit
  can be tagged, and so do pull requests and manual dispatches.

### Removed

- ETHOS's own docstring checker and its `docstrings` gate, `.config/checks/docstrings/policy.toml`
  and `src/ethos/repository/policy/docstrings/`. The managed Ruff policy's docstring rules check
  every module and package docstring and each docstring's summary and sections, and a CLI surface
  test requires help text for every registered command. Its weak-summary, reStructuredText-marker
  and unknown-section checks have no Ruff rule and are not replaced.
- ETHOS's optional local CI emulation, `tools/ci/ci_templates.py emulator-evidence` with `act` for
  GitHub and `gitlab-ci-local` for GitLab, and its policy fields. Hosted runs remain the only CI
  evidence, and the `ci_templates` gate keeps checking both projections.

### Fixed

- Prewrite no longer refuses a selected Change's write to a file directly in `openspec/changes/`,
  such as a guide or a template, as another Change's path. Only a file inside another Change's
  directory reports `openspec_change_path_mismatch`.
- Prewrite admits the deletion of a tracked file at a location the repository paradigm rejects,
  staged or not, instead of refusing it as a new file there with a repair that asks to move it. A
  path absent from the worktree is a creation only when neither the index nor `HEAD` tracks it, so
  a new file at such a location is still refused.
- The generated reference-transaction hook governs a ref deletion that Git reports without its old
  value, as `git branch -D`, `git update-ref -d` and the `packed-refs` side of every deletion of a
  packed ref do, by the ref's current value. `ethos lane retire absorbed-ref --apply` no longer
  fails for a packed ref, and the accepted branch's rules still refuse its deletion that way.
- Pre-commit admission checks staged Python with the shipped Ruff settings when a repository tracks
  no `.config/checks/ruff/ruff.toml`, as its `format_check` gate already does. It used to skip the
  check, so such a repository could commit Python that its own proof then refused.
- Proof admission reports `gate_runtime_missing:repository-python` when the worktree whose policy
  it compiles has no repository Python environment, with a remediation that runs the repository's
  bootstrap verb there. It used to report `proof_attestation_repository_policy_mismatch`, so a
  closeout whose candidate worktree had lost its `.venv` named no cause.
- The repository's Nox sessions no longer print markdown-it's debug records, which reached Nox's
  debug root logger whenever a session parsed Markdown in process: one local `nox -s prose` run
  printed about 27 MB of them. Warnings and errors from markdown-it still print.
- ETHOS's hosted CI waits up to about 13 seconds for Windows to release the Mise executable it
  has just verified before replacing the cached one with it, instead of failing the job with
  `WinError 32`, as `dev`'s Windows on Arm job did in GitHub run 41728732273.

### Security

- The wheels and installed runtimes ship uv 0.13.7, whose tagged lock builds it with rustls
  0.23.46, which fixes the four advisories that the `0.2.0-alpha.18` entry lists.
- They still ship npm 12.2.1, the latest release, with the eight bundled advisories that the
  `0.2.0-alpha.22` entry lists, and the product npm lock keeps the minimatch and glob overrides
  that it describes. The owner accepted those eight findings on 2026-11-03 for this exact npm
  release until 2026-12-13, or until an earlier npm release bundles the fixes, which then moves
  the pin. ETHOS installs with `npm ci --ignore-scripts`, so its installs never invoke npm's
  bundled `node-gyp`, the only user of the bundled undici, and the bundled `socks` client, the
  only user of ip-address, runs only behind a SOCKS proxy, which ETHOS does not configure. The
  release build's audit reports no other advisory.

## [0.2.0-alpha.28] - 2026-11-02

### Added

- After `ethos publish` moves a peer's accepted branch, its result names that peer's proposal refs
  whose tips the published head preserves (`absorbed_proposals`), and its next action is their exact
  retirement probe, so a landed lane's proposal is retired when its peer absorbs it rather than when
  someone remembers it. A peer whose proposals cannot be listed is named under
  `absorbed_proposals_unobserved`; the publication's own outcome does not change.

### Changed

- A conda package that a repository's Pixi manifest declares owns the executable of its package
  name, as a Mise tool owns its own: prewrite admits a touched carrier that runs it. The manifest is
  `pixi.toml`, or `[tool.pixi]` in `pyproject.toml` without one, and every conda dependency table
  counts, also under `target` and `feature`. PyPI dependencies, constraints and a package's other
  executables own nothing.
- ETHOS publishes with Git's sparse pack walk disabled, so a push of a batch of renamed directories
  sends only the objects its peer lacks.
- The locked supply moves to the latest stable releases that ETHOS's constraints allow: Vale 3.26.0,
  which the wheels carry; anyio 4.16.0, Authlib 1.9.2, FastMCP and fastmcp-slim 4.1.5 and
  platformdirs 4.14.3, with ETHOS now requiring anyio 4.16.0, FastMCP 4.1.5 and platformdirs 4.14.3
  or later; and globals 17.14.0, the minimatch override 11.0.4 and 27 npm packages within their
  declared ranges. The supported Python versions remain 3.12 through 3.14: `cel-expr-python` 0.1.3
  publishes no CPython 3.15 wheel or source distribution.

### Removed

- The source-only system contracts `system/formats.toml`, `system/routing.toml` and
  `system/evidence-boundaries.toml`, which nothing read beyond their presence, and their shipped
  schemas; `system/surfaces.toml` is the one system contract left.
- The repository gate `svg-format` and its `svg_lint` session: the shipped `source-format` gate
  already checks every authored SVG file with the same provider.

### Fixed

- `ethos lane archive-change` previews the archive it would apply: it simulates the archive and
  validates the merged specs strictly, as the proof does, so a requirement that the merge would push
  past OpenSpec's 500-character limit blocks the preview with
  `openspec_archived_requirement_invalid` instead of failing the apply.
- `ethos land` looks up its candidate authority under the Change that its admitted proof carries, so
  a lane that archived several Changes and was proved with an earlier one lands instead of refusing
  `proof_attestation_authority_binding_mismatch`.

### Security

- The wheels and installed runtimes still ship uv 0.13.6 and npm 12.2.1, the latest releases, with
  the bundled advisories that the `0.2.0-alpha.22` entry lists, and the product npm lock keeps the
  minimatch and glob overrides that it describes. The release build's audit reports no other
  advisory.

## [0.2.0-alpha.27] - 2026-11-02

### Changed

- Every wait ETHOS applies is a declared parameter. The paradigm declares each one's default, unit
  and bound: `timeout.gate_seconds` (600), `tool_seconds` (60), `git_seconds` (30),
  `git_history_seconds` (120), `probe_seconds` (15), `lock_seconds` (10), `download_seconds` (180),
  `request_seconds` (180) and `admission_seconds` (3,600), each bounded at ten times its default. A
  governed repository sets its own under `[paradigm.timeout]` in `.ethos/rules.toml`: a stricter
  value applies as given, and a looser one stays within the bound and states its reason in
  `[paradigm.timeout.reasons]` (GitLab issue #2).
- Every gate runs within a deadline: its declared `timeout_seconds`, at most 7,200, or else the
  repository's `timeout.gate_seconds`. The commands a gate runs no longer carry fixed timeouts of
  their own.
- Each `gate_completed` event records the gate's effective timeout and its source (`gate`,
  `repository` or `default`), and the proof summary lists every looser value with its reason under
  `parameter_deviations`.
- **Changed defaults:** Git observations wait 30 seconds instead of 10, a remote probe 30 instead of
  3, a native tool outside a gate 60 instead of 30, the staged-file format check 60 instead of 120,
  a version or identity probe 15 instead of 5 or 10, the ref-intent lock 10 instead of 1, a native
  supply preparation 180 instead of 30, and the custody lock 120 instead of 300.
- ETHOS's own source budget steps to 75,000 product and 95,000 test effective lines, one
  5,000-line step each under DR-0010, after the necessity review that the decision record cites.
- The repository paradigm declares the branch role names (`release`, `accepted`, `candidate`,
  `work_prefix`, `proposal_prefix`) in its `[branch]` table and keys the binding files by role
  (`[binding.files]`). ETHOS builds every binding carrier path, its version file, its changelog and
  every branch name from that declaration, and a newly formed repository starts on the declared
  accepted branch. An architecture check refuses a restated value in `src/`.

### Fixed

- A runner declaration in `.config/ci/runners.toml` now owns its identities in a hosted template
  that the CI projection declaration names as the source of one of that Forge's pipeline files, so
  patch admission and the repository semantic closure no longer refuse them as orphan consumers. A
  template projected into several Forges' pipelines needs each Forge's runner record, and a YAML
  file under `.config/ci/` that no projection names still owns nothing.

### Security

- The wheels and installed runtimes still ship uv 0.13.6 and npm 12.2.1, the latest releases, with
  the bundled advisories that the `0.2.0-alpha.22` entry lists, and the product npm lock keeps the
  minimatch and glob overrides that it describes. The release build's audit reports no other
  advisory.

## [0.2.0-alpha.26] - 2026-11-02

### Changed

- ETHOS proves its Python suite through the behavior probe it ships: `unit-architecture` is a
  provider row of `python_quality:behavior_report` bounded at 7,200 seconds, and the 95 percent
  floor is coverage's own `fail_under` in `.config/checks/coverage/coverage.toml`.
- The behavior probe applies a repository's `.config/checks/pytest/pytest.toml` and
  `.config/checks/coverage/coverage.toml` when they exist, takes its gate's `timeout_seconds`,
  keeps bytecode and Hypothesis storage in the attempt's scratch, and copies its reports to a
  native output root the runner names.
- ETHOS's suite sets its own process environment, loads a derandomized `proof` Hypothesis
  profile, and reports what each case crosses (`ethos.crossed`, `ethos.exceeds` in JUnit).
- Hosted CI sets `PYTEST_XDIST_AUTO_NUM_WORKERS`; hosted verification takes test and coverage
  figures from the probe's evidence and renders the Allure views itself.
- The locked supply moves to the latest stable releases of cachetools 7.2.8, filelock 4.2.6,
  nodeenv 1.12.0, platformdirs 4.14.2 and python-multipart 0.0.33; npm and Mise report nothing newer
  within ETHOS's constraints.
- A repository needs no Prettier, Taplo or Ruff carrier of its own: the formatters run on the
  settings ETHOS ships, and a carrier a repository keeps is still held to them (GitHub issue #20).
  `ethos repair` no longer writes formatter carriers.
- A root `package.json` `version` that equals `VERSION` is a checked projection of the one version
  source, so a repository can publish its npm package from the root.
- **Breaking for adopters:** every governed repository keeps `CONTRIBUTING.md` beside `AGENTS.md`
  and `README.md`, and a repository that tags releases keeps its license grant in `LICENSE`. ETHOS's
  own release-file list now derives from the paradigm. A sole publication peer may keep the remote
  name `git clone` gives it, which the paradigm declares as `origin`; with two or more peers, each
  remote takes its peer id.

### Removed

- **Breaking for contributors:** the `tests` and `coverage_floor` Nox sessions, the
  `coverage-floor` gate, `.config/checks/coverage/policy.toml`, `tools/ci/python_test_gate.py`
  with its ordering and bytecode helpers, and the `ETHOS_TEST_*` and
  `ETHOS_COVERAGE_LOCK_WAIT_SECONDS` runner variables. Run `ethos prove --gate unit-architecture`
  or pytest with `-c .config/checks/pytest/pytest.toml` instead.

### Fixed

- A tracked file that a lane deletes without staging the deletion is no longer quality input, so
  `ethos lane format` and every gate that reads candidate input stop refusing it with
  `authored_text_path_invalid`. A focused proof refused only because axes it did not select are
  unproven names `ethos prove --execute --json`, and a JavaScript test-scope refusal names each file
  that the runner did not enter or entered unselected.
- A failed or timed-out native command keeps its argv, exit status or bound and both whole
  streams: in a provider gate's diagnostic, in a refused Git text classification, which no longer
  reads as unobserved, and in the package acceptance's terminal evidence for a failed Mise call
  (GitHub issues #16 and #19). A provider gate whose deadline expires reports `gate_timeout` as
  unknown with its bound and elapsed seconds instead of `gate_provider_error` (GitLab issue #2).
- Hosted verification passes again on both peers: the Python test probe finds the native tools that
  ETHOS prepares outside mise, such as gitleaks for the staged-secret hook cases, after mise's own
  installs and before the host baseline. Report admission names each Allure result as allure-pytest
  does, so a parametrized case whose id contains `::` no longer refuses the attempt, and pytest
  writes every thread's stack at 540 seconds, before the 600-second bound ends a worker.
- Windows trust anchors and process listing use the operating system's security API and WMI in
  process through pywin32, which is now a direct Windows dependency, so ETHOS starts no PowerShell.
  On Windows a command's stderr is captured in a file, as its stdout already was, so a timed-out
  command no longer waits for a descendant that keeps its pipe open; every hosted Windows host
  proof hung there (GitHub issue #25).

### Security

- The wheels and installed runtimes still ship uv 0.13.6 and npm 12.2.1, the latest releases, with
  the bundled advisories that the `0.2.0-alpha.22` entry lists, and the product npm lock keeps the
  minimatch and glob overrides that it describes. The release build's audit reports no other
  advisory.

## [0.2.0-alpha.25] - 2026-11-01

### Changed

- The managed Ruff policy selects `unspecified-encoding` (`PLW1514`), a preview rule enabled by its
  exact code, so a text read or write without an explicit encoding fails lint in ETHOS and in every
  governed Python repository.

### Fixed

- ETHOS decodes every command's text output and encodes its text input as UTF-8 whatever the host
  locale, and every Python process it starts runs in UTF-8 mode (`-X utf8`). On a Windows host whose
  code page is 936, `ethos prove` stopped with "'gbk' codec can't decode byte 0x94" because Git's
  UTF-8 output was decoded with the locale. The Windows PowerShell observations write UTF-8 too.

### Security

- The wheels and installed runtimes still ship uv 0.13.6 and npm 12.2.1, the latest releases, with
  the bundled advisories that the `0.2.0-alpha.22` entry lists, and the product npm lock keeps the
  minimatch and glob overrides that it describes. The release build's audit reports no other
  advisory.

## [0.2.0-alpha.24] - 2026-10-31

### Fixed

- The release archive names its runtime directory with the first 16 hexadecimal digits of the
  runtime digest, as the host store does, so the Windows interpreter path inside the archive is 48
  characters instead of 96. Windows refused to start the interpreter under a deep install root,
  which GitLab Windows jobs reported as "exit status 6".
- `ethos lane archive-change --compensate` refuses while a recorded publication selects the archived
  head, and names the proposal retirement as the next action, instead of orphaning the proposal.
- The paradigm receives a byte-bound carrier that format selection freezes under a proof gate, as it
  receives vendored and generated files: the code ceiling does not measure it and its name keeps its
  form.

### Security

- The wheels and installed runtimes still ship uv 0.13.6 and npm 12.2.1, the latest releases, with
  the bundled advisories that the `0.2.0-alpha.22` entry lists, and the product npm lock keeps the
  minimatch and glob overrides that it describes. The release build's audit reports no other
  advisory.

## [0.2.0-alpha.23] - 2026-10-31

### Changed

- The code ceiling bounds every authored code file, not only Python: Go, Rust, JavaScript, JSX,
  TypeScript, TSX, CSS, SCSS, HTML, shell, PowerShell, batch and SQL files count too. An effective
  line holds a token that is not whitespace, a comment or documentation; directives, attributes
  and shebangs are code. Python keeps its syntax-tree measure, and every other language is
  measured with its Pygments lexer, now a declared dependency. Files that Git attributes mark
  vendored or generated are not measured. A file above the ceiling is split by semantic ownership
  into a subdirectory of modules.
- One language registry in the paradigm contract names each code language's suffixes and measure,
  the languages whose module file names the names obligation keeps, now including Rust, and the
  script languages. `[names] module_suffixes` and `[scripts] suffixes` are removed.
- The `[paradigm.size]` keys name the class: `code_effective_lines` and `document_nonblank_lines`.
  A declaration of the 0.2.0-alpha.22 keys `python_effective_lines` and `markdown_nonblank_lines`
  is reported with its rename, and the default stays in force. The size gap is now
  `repository_paradigm_code_size:<path>`.

### Security

- The wheels and installed runtimes still ship uv 0.13.6 and npm 12.2.1, the latest releases, with
  the bundled advisories that the `0.2.0-alpha.22` entry lists, and the product npm lock keeps the
  minimatch and glob overrides that it describes. The release build's audit reports no other
  advisory.

## [0.2.0-alpha.22] - 2026-10-31

### Changed

- The per-file ceilings default to 500: 500 effective lines for each tracked Python file and 500
  nonblank lines for each current authored Markdown document. A governed repository may declare
  its own value for its whole tree in `.ethos/rules.toml` `[paradigm.size]`. A lower value
  applies; a higher one applies up to the bound of 1000 when `[paradigm.size.reasons]` states
  why, and the paradigm report lists it as a deviation. A value equal to the default, a higher
  value without a reason, a value above the bound and an unknown key are gaps that leave the
  default in force. The retired `[quality.code_size]` table is still reported.
- The locked supply moves to the latest stable releases that ETHOS's constraints allow: mise
  2026.10.24, which ETHOS's own repository now requires and its CI bootstraps, Node 26.13.0, the
  first Node 26 LTS release, Python 3.14.10, OpenSpec 1.16.0, ESLint 10.14.0 and the latest stable
  releases in the Python lock, among them uv 0.13.6, Ruff 0.17.3, ty 0.0.95, pytest 9.2.0 and
  Pydantic 2.14.2. The supported Python versions remain 3.12 through 3.14. The CI model pins
  setup-uv 10.3.3 and jdx/mise-action 5.2.4 by commit.
- With OpenSpec 1.16.0, `openspec validate --strict`, which ETHOS runs, fails a scenario without a
  WHEN or GIVEN step or without a THEN step, and `openspec validate` fails when
  `openspec/config.yaml` cannot be read or is not valid YAML.

### Fixed

- Deletion admission admits a patch that replaces a vendored Python package with a dependency of
  the same name: when the root `pyproject.toml` declares such a dependency, imports of the deleted
  modules are not reported as `deleted_input` gaps. Deleting the project's own package, or a
  package that only a dependency of another name or a build requirement declares, still blocks.
- On Windows, publishing a native tool that ETHOS has just qualified no longer fails with
  `WinError 32` while Windows still holds the tool's image. The move into the cache is retried
  every 100 ms for up to 5 seconds, and a lasting refusal still fails.
- The dependency audit resolves npm findings through dependency cycles. A peer dependency, such as
  ESLint's on `@eslint-community/eslint-utils`, names each package in the other's `via`, and the
  audit refused every such cycle as `finding_identity_unavailable` instead of naming the advisory.
  A finding that reaches no advisory is still refused.

### Security

- The wheels and installed runtimes ship uv 0.13.6, the latest release, which still embeds rustls
  0.23.45 with the four advisories that the `0.2.0-alpha.18` entry lists.
- They also ship npm 12.2.1, the latest npm release. Its bundled undici 6.29.0 carries
  GHSA-4qv8-2p9j-2685 (medium), GHSA-xjj6-f33q-929c (high), GHSA-2m5v-pch6-74hx (high),
  GHSA-qrxm-fqhp-jwvm (high) and GHSA-9fm3-97px-rjf6 (medium); its bundled ip-address 10.7.2
  carries GHSA-rxp7-6hxx-x8q5 (medium); and its bundled minimatch 10.2.5 and glob 13.0.6 carry
  GHSA-g3hv-75wg-m249 and GHSA-3g3m-2fjr-6pw4 (both medium). undici 6.29.1, ip-address 10.7.4,
  minimatch 11.0.1 and glob 14.0.2 fix them, but no npm release bundles those yet, so the
  dependency gate reports them without blocking, as its policy requires while the bundling package
  is its latest release. The npm launcher package does not contain them.
- The product npm lock overrides minimatch with 11.0.3 and glob with 14.0.3, which fix
  GHSA-g3hv-75wg-m249 and GHSA-3g3m-2fjr-6pw4 outside npm's own bundle. The latest ESLint,
  `@eslint/config-array` and `test-exclude` still declare minimatch 10 and glob 13.

## [0.2.0-alpha.21] - 2026-10-30

### Added

- An adopter's proof reports the repository's semantic reference closure beside the audit reports:
  each latent gap with its carriers, without changing the proof verdict.
- Releases can serve `windows-arm64`. Its release leg builds and qualifies the x64 runtime on a
  Windows ARM64 host, which runs it through Windows on Arm's emulation, and the release declares
  that leg's archive for the platform. No `windows-arm64` wheel is published: `cel-expr-python`
  ships no native build for it. Host conformance and the release add a `windows-11-arm` leg.

### Changed

- Commands that run inside double-quoted `$(…)` and backticks are now read. A patch that touches
  such a carrier must own them, as it owns the carrier's other commands.
- Each release leg declares the host platform it qualifies, and its archive and Mise platform are
  named for that host. Only a host that runs the runtime natively publishes a wheel or counts as a
  required platform.
- The npm launcher under `distributions/npm` is a standalone package, no longer a workspace of the
  root package, so `package-lock.json` records no product version and a release changes no lock.
  The version check refuses a lock that records it.

### Fixed

- Closeout under an `accepted_ff` release mirror creates an absent release branch at the candidate
  head in the same transaction, so a repository formed by `ethos adopt --create` can make its first
  release. It no longer reports the absent branch as `release_mirror_diverged`.
- An x64 interpreter that Windows on Arm emulates now selects its own runtime and builds an
  installable wheel. CPython on Windows reports the native CPU, so ETHOS reads the machine the
  interpreter executes from its build platform. Every native host observes the same values as
  before.
- Prewrite no longer refuses a governed repository's patch for references that no executor runs or
  that a declaration supplies:
  - Shell lines follow POSIX nesting. Quotes pair within each `$(…)`, backtick and `$((…))`,
    arithmetic words are values, and a command word that an expansion forms, such as `$PYTHON`,
    names no executable.
  - In documentation, `<name>` placeholders and `--flag a|b|c` synopses are values.
  - A CI step that the retention record keeps is owned as a whole, whatever shell it is written
    for, until its text changes.
  - Each tool that `.config/mise/config.toml` declares owns its executable: its `rename_exe`,
    otherwise the last segment of its identity. Companions such as `rustup` stay unowned.
  - Each top-level package in the tree, such as `.githooks/_hook`, is first-party.

### Security

- The wheels and installed runtimes still ship uv 0.13.5, whose embedded rustls 0.23.45 carries the
  four advisories that the `0.2.0-alpha.18` entry lists; uv 0.13.6, the latest release, embeds the
  same rustls.
- They also ship npm 12.2.1, the latest npm release. Its bundled undici 6.29.0 carries
  GHSA-4qv8-2p9j-2685 (medium), GHSA-xjj6-f33q-929c (high), GHSA-2m5v-pch6-74hx (high),
  GHSA-qrxm-fqhp-jwvm (high) and GHSA-9fm3-97px-rjf6 (medium), and its bundled ip-address 10.7.2
  carries GHSA-rxp7-6hxx-x8q5 (medium). undici 6.29.1 and ip-address 10.7.4 fix them, but no npm
  release bundles those yet, so the dependency gate reports them without blocking, as its policy
  requires while the bundling package is its latest release. The npm launcher package does not
  contain them.

## [0.2.0-alpha.20] - 2026-10-30

### Fixed

- Prewrite no longer refuses a governed repository's patch for references the repository owns or
  never makes:
  - Only authored command names declare commands. A Cyclopts application's variable name, a
    computed `name=` and another framework's decorators declare none, and a single word in prose
    is a term rather than an invocation.
  - Package-relative imports stay inside their package.
  - The repository's own modules, at its root or under `src/`, are first-party without a
    hard-coded module list, and a governed repository owns the product's import package.
  - Pixi environments map declared distributions to their modules, as `.venv` does.
  - A patch admission now reports every refused reference, not only the first.

### Security

- The wheels and installed runtimes still ship uv 0.13.5, whose embedded rustls 0.23.45 carries the
  four advisories that the `0.2.0-alpha.18` entry lists; uv 0.13.6, the latest release, embeds the
  same rustls.
- They also ship npm 12.2.1, the latest npm release. Its bundled undici 6.29.0 carries
  GHSA-4qv8-2p9j-2685 (medium), GHSA-xjj6-f33q-929c (high), GHSA-2m5v-pch6-74hx (high),
  GHSA-qrxm-fqhp-jwvm (high) and GHSA-9fm3-97px-rjf6 (medium), and its bundled ip-address 10.7.2
  carries GHSA-rxp7-6hxx-x8q5 (medium). undici 6.29.1 and ip-address 10.7.4 fix them, but no npm
  release bundles those yet, so the dependency gate reports them without blocking, as its policy
  requires while the bundling package is its latest release. The npm launcher package does not
  contain them.

## [0.2.0-alpha.19] - 2026-10-29

### Changed

- Git hooks start the ETHOS runtime only for a reference transaction's prepared state. The
  generated launcher exits in `sh` for the preparing, committed and aborted states, which ETHOS
  never governed, so `git update-ref` starts the runtime once instead of three times and a commit
  only for its prepared transactions. A repository gets the new launcher when it reinstalls hooks
  with `ethos hook install`; the launchers of earlier runtimes keep working until then.
- ETHOS judges its own tree by the obligations it ships for every repository. The packaged
  `system/gates.toml` holds only those obligations, declared as every repository runs them, and
  ETHOS declares its own gates in `system/repository-gates.toml`, which its profile names. A
  repository's obligations no longer depend on its registry path or its history.
- The shared Python static floor follows the import-sorting values that a repository's native Ruff
  configuration declares.

### Fixed

- A focused `ethos prove --gate` compiles code obligations only when a selected gate verifies code.
  A gate whose own implementation is repository code, as ETHOS's providers are in its own tree, no
  longer makes a document or link check require the code floor.
- A provider failure reported from a nested command scope ends only that scope's commands. One
  failing gate no longer stops its sibling gates with `process_cancelled`; cancelling the proof
  still ends every gate's commands.
- A gate that declares no native outputs runs without a native output root. Its commands no longer
  inherit `ETHOS_NATIVE_OUTPUT_DIR` and `ETHOS_NATIVE_OBSERVER_REQUIREMENT` from an enclosing
  attempt, such as a tests session that runs gates, so they cannot write into that attempt's root.

### Security

- The product npm lock overrides markdownlint-cli2's re2js 2.8.6, which markdownlint 0.42.0 pins
  exactly, with 2.8.8. re2js before 2.8.7 matches lookbehind assertions in quadratic time
  (GHSA-gg6h-894w-4m9c, high, published on 2026-10-28), and markdownlint 0.42.0 and
  markdownlint-cli2 0.24.0 are their latest releases. `v0.2.0-alpha.18` ships re2js 2.8.6 in the
  Node supply of its markdown lint gate.
- The wheels and installed runtimes still ship uv 0.13.5, whose embedded rustls 0.23.45 carries the
  four advisories that the `0.2.0-alpha.18` entry lists; uv 0.13.6, the latest release, embeds the
  same rustls.
- They also ship npm 12.2.1, the latest npm release. Its bundled undici 6.29.0 carries
  GHSA-4qv8-2p9j-2685 (medium) and GHSA-xjj6-f33q-929c (high), which the `0.2.0-alpha.16` entry
  lists, and GHSA-2m5v-pch6-74hx and GHSA-qrxm-fqhp-jwvm (high) and GHSA-9fm3-97px-rjf6 (medium),
  published on 2026-10-27; its bundled ip-address 10.7.2 carries GHSA-rxp7-6hxx-x8q5 (medium).
  undici 6.29.1 and ip-address 10.7.4 fix them, but no npm release bundles those yet, so the
  dependency gate reports them without blocking, as its policy requires while the bundling package
  is its latest release. The npm launcher package does not contain them. `v0.2.0-alpha.17` and
  `v0.2.0-alpha.18` ship the same npm; their entries do not list the three advisories published on
  2026-10-27.

## [0.2.0-alpha.18] - 2026-10-29

### Changed

- Eleven governance policy documents that no higher owner named give back their statements: the
  covered ones become links to their owners, twelve unique obligations become requirements of the
  repository-governance, distribution, adapters and quality specifications, and two new guides take
  the independent-verification and release procedures. The proof-hosts specification, the rules
  index, the module layout rule, the system contract headers and the documentation metadata no
  longer cite removed behavior.
- A Change needs one complete proof instead of two. `ethos lane archive-change` no longer requires
  a proof of the pre-archive head; the archived head is proved once, and landing requires that
  proof. When that proof fails, `ethos lane archive-change --compensate` returns the unlanded
  archive to its exact pre-archive head.

### Removed

- The hidden `ethos hook pre-push` command is gone; Git's native pre-push hook is the one push
  admission. When a push waits for accepted closeout, the hook's report names the exact
  `ethos land --closeout` command, as the removed command did.
- `ethos prove` no longer accepts `--execution-root`, and its proof execution carrier is gone. The
  archive command commits a staged archive, and the archived head is proved in the Work Lane.
- The wheel no longer ships the five retired policy documents. `ethos context` serves the matching
  sections of the Product Design Contract and the release rules in their place, with the same reader
  roles.

### Fixed

- Host-store retention no longer removes an installation that a repository is about to select. A
  repository now holds its runtime selection lock from the pin that records it as a consumer until
  its selectors name what it pinned, and retention keeps every consumer whose lock is held. It takes
  that lock only in a repository with ETHOS state, so it creates nothing in one without. Before,
  a retention that another repository ran inside that window released the record, and a later one
  removed the installation that the repository's `CURRENT` then named, so its commands failed with
  `hook_runtime_manifest_invalid` or `hook_runtime_current_target_invalid`. Repositories that still
  run an earlier release keep the old window until they rebind.
- Python reference observation follows import aliases, from-imports, lexical scope and program
  point. A local named like a module no longer invents a consumer, a later assignment no longer
  replaces an earlier read, and a command constant that nothing runs is no longer a consumer. A
  sink chosen by dynamic lookup makes its file unknown instead of passing as evaluated.
- Dockerfile and Containerfile `ENV` and `ARG` names, and Compose service environments, declare
  the runtime values that maintained code reads.
- Native tools no longer report a moved configuration carrier as ambiguous while the index still
  lists its deleted previous path.
- Reference admission accepts the executables that the local publication commands in
  `.ethos/release.toml` invoke.
- An active Change's validation repair is no longer refused because another active Change drifted
  from its template.

### Security

- The wheels and installed runtimes ship uv 0.13.5 as a production dependency, which ETHOS runs to
  build runtime environments and Python gates. Its embedded rustls 0.23.45 carries four advisories
  published on 2026-10-27: GHSA-c8m5-c952-6cm4 (medium) and GHSA-vp88-798v-h67f,
  GHSA-w44r-93j7-qv28 and GHSA-h2v8-394m-p7vv (low). rustls 0.23.46 fixes them, but no uv release
  embeds it yet; the latest, 0.13.6, still embeds 0.23.45. The dependency gate audits the locked
  Python and Node packages, not the crates inside a package's binary, so it does not report them.
  `v0.2.0-alpha.17` ships the same uv.

## [0.2.0-alpha.17] - 2026-10-28

### Changed

- The decisions index lists every number from DR-0001 to DR-0016 in order. A deleted record keeps
  one line with its status, its decision date, its successor and a reachable commit that holds its
  last text.
- The product design contract carries the full meaning of 雅 (aesthetic judgment, taste, and
  artistic and cultural refinement, assessed in the rendered whole), and the Docs Registry and the
  terminal plan link to it.
- The terminal plan names the repository paradigm as the owner of per-file limits, and it lets a
  measured iteration cost that every later Change pays be removed ahead of the batches.
- Accepted specs, unshipped documents, research, history, Skills, CONTRIBUTING, README and the
  glossary no longer describe removed behavior or cite deleted files. Pinned commits that a history
  repair rewrote now cite their reachable twins.
- The Work Lane coordination requirements of the repository-governance specification describe the
  current Lease, handoff, refresh, retirement and publication behavior: retirement consumes an exact
  reviewed receipt rather than a preservation package, and handoffs record a package and effect
  Attestation rather than Chronicle.

### Fixed

- Runtime generation reclamation no longer defers when another process deletes a path that a
  running command names while reclamation is observing it. A path deleted after its existence
  check is an observed absence, as if it had been absent from the start; a dangling symbolic link
  still defers reclamation. Concurrent test workers hit this race in a full proof.

## [0.2.0-alpha.16] - 2026-10-27

### Fixed

- A refused commit to a protected branch no longer loses its content. When the
  reference-transaction hook refused, for example, `git commit` on `dev` in the accepted checkout,
  its compensation reset the index and worktree to `dev`, and the edits survived only in an
  unnamed, unreferenced commit. The hook now restores the checkout only when another ref already
  contains the refused commit, as after a refused fast-forward. Otherwise it keeps the staged
  content and names the refused commit.
- Retained adopters can migrate an owned legacy Work Lane name through `ethos lane repair-paradigm`
  without changing its files, index intent, holder or Lease expiry. An interrupted projection
  recovers forward from the attested ref transaction only while the exact current binding remains
  admitted. Worktree binding reads now select only the renamed worktrees and still recheck each
  affected HEAD before writing it.
- Explicit runtime supply is validated against its own manifest and repository scope instead of
  the activation coordinator's lock. Upgrade and rollback keep manifest-bound predecessor
  selection distinct from activation coordination and accepted self-hosted source authority.
- Runtime materialization no longer ignores an interpreter that `uv python list` reports by a
  relative path. It now lists uv's candidates in an explicit working directory and resolves
  relative paths there. Every candidate still passes the same executable, version, ABI,
  architecture, prefix and copyable-image checks.
- On macOS, a command that failed while ETHOS cleaned up its owned processes no longer loses its
  own failure. When a command's leader exited just as cleanup interrupted it, Darwin refused the
  signal to its process group, and cleanup reported `command_scope_cleanup_failed` in place of the
  command's error. Cleanup now leaves such a group to its bounded close, which already waits for
  Darwin to reap exited members. A refusal while the leader still runs still fails cleanup.
- `status` and `prewrite` no longer exceed their execution deadline in a repository whose history
  holds signature repairs. Archive resolution verified the whole repair history for every archive
  commit, including commits that a repair did not affect. It now selects only the repairs in each
  commit's affected history and shares their verification within one observation.
- The commit hook judges both sides of a staged rename. Git's rename detection listed only the
  new path, so moving a file out of a governed path was judged as an addition alone.
- On macOS, lane retirement no longer counts a FIFO that `lsof` reports by inode alone as open
  content inside the worktree. Reviewed retirement content admits only regular files,
  directories and symlinks.

### Security

- The wheels and installed runtimes ship npm 12.2.1 as a production Node module, which runtime
  materialization uses to install the locked Node supply; the development and CI supply use it
  too. npm's bundled undici 6.29.0 (GHSA-4qv8-2p9j-2685, GHSA-xjj6-f33q-929c) and ip-address 10.7.2
  (GHSA-rxp7-6hxx-x8q5) carry known advisories, and no npm release fixes them yet. The dependency
  gate reports them without blocking, as its policy requires for findings with no fixed stable
  release. The npm launcher package does not contain them.

## [0.2.0-alpha.15] - 2026-10-26

### Fixed

- On Windows, repository-declared commands that ETHOS runs in the locked toolchain now find host
  commands such as `git` and `tar`. Their PATH listed the locked tools followed only by Python's
  default search path, which on Windows is `.;C:\bin`: it names no system directory and includes
  the current directory. PATH now ends with the host's command directories. POSIX keeps
  `/bin:/usr/bin`. Windows gets `%SystemRoot%\System32`, `%SystemRoot%` and the directory of Git's
  shell-free launcher; a Git directory that also holds a shell, such as Git for Windows' `bin`,
  never joins.

## [0.2.0-alpha.14] - 2026-10-26

### Changed

- The locked supply moves to the latest stable releases that ETHOS's constraints allow: mise
  2026.10.19, which ETHOS's own repository now requires and its CI bootstraps, Node 26.12.1,
  Python 3.14.9, Go 1.27.3, Syft 1.55.0, Vale 3.25.1, OpenSpec 1.15.0, markdownlint-cli2 0.24.0,
  Allure 3.22.1 and the latest stable releases in the Python lock, among them uv 0.13.5 and ruff
  0.17.2. The supported Python versions remain 3.12 through 3.14. The CI model pins setup-uv
  10.3.2, docker/login-action 4.7.0 and jdx/mise-action 5.2.3 by commit; mise-action 5 delays only
  an unpinned mise release, and the model always names one.

### Removed

- The docs registry, decision records and docs health no longer read metadata wrapped in a
  leading HTML comment; plain front matter is the only carrier. A wrapped document declares no
  metadata, and the repository paradigm reports the wrapper, which
  `ethos lane repair-paradigm --apply` removes. The `docs_title_not_first` gap retires with the
  carrier.

### Fixed

- Locked tools whose installed copy mise selects only for trusted configuration, such as
  aube-locked npm packages, now resolve for repositories that native mise reports as trusted.
  ETHOS resolves in a disposable copy of the declarations, which mise never trusted, so it reported
  those tools missing. Resolution now asks native mise, under the caller's own trust inputs,
  whether the repository is trusted, and carries only that answer to the copy for one invocation,
  in safe mode and with disposable state; it writes no trust record. A refusal for an untrusted
  repository names `mise --cd <root> trust` as the next action. Provisioning a locked tool whose
  archive is not cached carries the same trust, so a source checkout can provision it outside CI.
- On Windows the JavaScript behavior gate now loads Node's test reporter. Node loads reporters as
  module URLs and read the absolute reporter path as the URL scheme `c:`, so every run ended with
  an empty journal. The reporter is now passed as a file URL.
- codespell and Vale now check every selected Markdown file, including one whose name looks like an
  option. Without `--` before the inputs, such a name could be read as an option instead of a file.

## [0.2.0-alpha.13] - 2026-10-25

### Fixed

- Host link checks now include tracked edits and nonignored new authored Markdown instead of
  rejecting changed inputs or silently omitting new ones. A tracked file deleted from the working
  tree without staging the deletion is no longer a candidate member: the other links still pass,
  and a link to that file fails as undelivered. A member that appears or disappears while the check
  runs is refused. Candidate results remain separate from exact committed proof; native input
  ownership, bounded reads and change detection remain enforced.
- Native tool resolution and disposable provisioning keep mise's state in their disposable
  directories. Earlier runtimes left a record in the host's mise state for every resolution, each
  pointing at a deleted temporary configuration; `mise prune --configs` removes those records.
- Repository commands that ETHOS admits can run their own mise tasks again. Their environment no
  longer carries the safe mode that resolution uses, which made `mise run` refuse with "running
  tasks is disabled in safe mode". A caller's explicit `MISE_SAFE` and state directory still apply,
  and trust remains mise's own decision.

## [0.2.0-alpha.12] - 2026-10-24

### Fixed

- `ethos hook install` run by a newer package no longer selects that package manager's
  installation in place when it upgrades a repository or replaces a removed one. Like a first bind,
  it pins the runtime into the sealed host store. A Mise installation stays writable so that
  `mise uninstall` can remove it, and after an upgrade one Python run from it could damage the
  selected runtime, which status then reported as `runtime_payload_mismatch`.
- The published Mise declaration puts only the `ethos` console on `PATH`. Its `bin_path` named the
  runtime's script directory, so `mise exec` and activated shells of an adopter ran ETHOS's own
  `python`, `uv`, `ruff` and other bundled tools ahead of the adopter's, and Python runs from there
  wrote bytecode into the installation. Each runtime archive now carries `ethos/bin`, which holds
  only the console.

## [0.2.0-alpha.11] - 2026-10-24

### Fixed

- A full proof of a repository that declares `[[proof.source_contracts]]` no longer ends with
  `source_contract_invalid` after every gate passed. The proof's transition plan freezes its
  policy, and source-contract decoding rejected the frozen form, which also hid the declared
  artifact classification from the quality floor. The defect was observed on 0.2.0-alpha.7 and was
  still present in 0.2.0-alpha.10.

## [0.2.0-alpha.10] - 2026-10-24

### Changed

- 0.2.0-alpha.9 was tagged but not released: advisories published after its hosted verification
  blocked its release build. This release is the first to publish the changes listed under
  0.2.0-alpha.9 and 0.2.0-alpha.8.

### Security

- The Python lock selects fastmcp and fastmcp-slim 4.1.3, fixing GHSA-7xgj-8392-5q4r and
  GHSA-vqqp-x5qm-5qp4 in 4.1.1, and virtualenv 21.14.13, fixing GHSA-cx6f-vjhg-g3cc in 21.14.11.
  ETHOS requires fastmcp 4.1.3 or later, and fastmcp-slim 4.1.3 adds certifi 2026.10.23 to the
  runtime.

## [0.2.0-alpha.9] - 2026-10-23

### Changed

- 0.2.0-alpha.8 was selected but not published: its source fails every Windows leg of hosted
  conformance on the Taplo false clean fixed below. This release is the first to publish the
  changes listed under 0.2.0-alpha.8.
- Release Governance defines the prerelease stages by evidence on the journeys a release target
  declares: beta needs hosted verification on every supported platform, the adopter journey from the
  published artifacts on macOS and Linux and no known blocking defect; a release candidate and stable
  follow 72 hours and 7 days of adopter use without one. 0.2.0 declares installation through Mise
  from the GitHub release through release on macOS, Linux and Windows. GitLab-hosted CI, GitLab
  publication and the Homebrew channel are not 0.2.0 preconditions.

### Fixed

- The source-format check takes a TOML file as formatted only when Taplo's check run reports
  collecting every file it was given, and renders the file alone otherwise. Taplo exits cleanly when
  it collects no file, so since the check runs were batched a misformatted TOML file that it did not
  collect, such as one whose name holds a backslash, passed unformatted. Every Windows leg of hosted
  conformance failed since then at the installed format journey with
  `installed_source_format_unproven:preview_or_check`.
- `ethos hook retire-supply --apply` measured each planned installation after removing it, so its
  report listed every retired installation with 0 bytes and a retirable total of 0. It now
  measures the plan before removing anything, and the apply reports what the preview showed and
  what it reclaimed.

## [0.2.0-alpha.8] - 2026-10-23

### Added

- `ethos hook retire-supply` previews the host-store installations pinned before consumers were
  recorded: it keeps each one that a repository under the scanned roots selects, holds as rollback
  or cannot read, that a running process uses, or that changed within the grace period, and lists
  the rest with their sizes. `--expect-plan <digest> --apply --authorize` retires exactly the
  previewed plan and records the repositories that still use the installations it keeps.
- Installed CI projection supplies a common CUE verification model and its locked native
  compiler. `ethos lane project` previews, checks and applies one exact admitted patch from
  repository-owned CUE and typed inputs, without an ETHOS checkout or copied `tools.ci`.
  This increment covers source workflows, not offline release acquisition. Local installed
  consumption is qualified; public-archive and hosted adopter execution remain separate
  acceptance boundaries.
- The common verification model composes declared per-runner preparation before locked
  installation, provider-specific native supply checks before proof, and additional evidence
  beside the required report. Runner variables retain full history; platform, trust and
  time bounds remain product-owned. GitLab binds an existing offline-candidate variable and
  retains additive offline jobs without replacing protected request admission; Windows evidence
  preparation uses one native command. Source generation does not replace retained release/offline
  acquisition or establish hosted Windows qualification.
- Repositories can declare runner-provided executables and references in
  `.config/ci/runners.toml`. Ownership applies only to the declared Forge's pipeline files;
  malformed declarations grant no ownership.
- Publication can retire a closed review's unabsorbed proposal when an owned Work Lane or
  that peer's closed-review ref retains its exact tip. Candidate refs cannot retain it;
  without a qualified retainer the proposal remains preserved.

### Changed

- Selecting an installed runtime reuses the payload digests it recorded while each file's exact
  state (device, inode, size, mode, mtime and ctime) is unchanged, instead of hashing every file
  again. A warm selection of the 13,661-file runtime takes 0.17 s instead of 0.67 s; an `ethos`
  command selects its runtime twice and every hook once. Changed bytes or modes and added entries
  are still reported as payload damage, and Windows and small payloads keep hashing every file.
- Proofs compile requirement and scenario names into their Commitment's acceptance identity, so two
  requirements or scenarios with equal bodies stay distinct instead of collapsing into one item.
  Landing hooks and `ethos land` admit a proof carrying either this or the earlier encoding of its
  exact source, so a head proved before the switch still lands, closes out and releases.
- The source-format gate checks the files of each formatter in native check runs, once per
  configuration, instead of rendering every file in its own process; only a file a run reports or
  cannot vouch for is rendered alone, so postimages and diagnostics are unchanged. ETHOS's 1,020
  formatted files take 8.7 s instead of 99.5 s, which also shortens every fixture proof.
- The `bootstrap` task builds the development environment on the Python that
  `.config/mise/config.toml` pins and `mise.lock` locks for every platform, CPython 3.14.8,
  instead of whichever interpreter the host offers first. Python 3.12 remains the compatibility
  floor, and supported versions end at 3.14. A Homebrew patch upgrade had left the
  environment on a framework build that no runtime image can copy, so `hook install` and the
  install smoke failed with `hook_runtime_interpreter_source_unavailable`.
- Reading the Attestation set decodes its members on every read. The set no longer keeps a
  process-wide cache of decoded members, so a repeated read costs what a first read costs;
  a fresh process reads the 2,084-member set in 1.56-1.90 s. Selected membership, custody
  and the file-backed native output capture are unchanged. `cachetools` is no longer declared
  directly; it remains locked as a dependency of `py-key-value-aio`.

### Fixed

- The host runtime store no longer grows by one installation for every activation. A repository
  records itself in each installation it selects or holds as rollback supply, names its preserved
  predecessor in `ethos/runtime/ROLLBACK`, and `hook install` retires each recorded installation that
  no consumer selects or holds and no running process uses. Installations pinned before this release
  have unknown consumers and stay until an explicit, user-approved retirement. Resealing an
  installation no longer rewrites the modes of entries that already hold their seal.
- Generated CI reference admission and repository closure treat a step that the retention
  record keeps, by Forge file, job and text digest, as owned operating-system glue. They had
  read its words as commands: aigw-cli's recorded PowerShell steps yielded 38 unowned
  executables such as `Join-Path` and `Write-Host`, so any patch to its GitLab pipeline was
  refused. A step whose text no longer matches its record is read as commands again.
- Isolated Ruff execution explicitly disables Python bytecode writes. Same-attempt
  evidence with bytecode enabled is refused, and host-store installation pinning and reuse
  reseal runtime directories. Existing damaged installations and failure evidence are
  preserved; these protections do not establish who wrote earlier unexpected files.
- A selected runtime whose readable manifest no longer matches its payload is reported as
  `hook_runtime_payload_mismatch`, and `status` reports `runtime_payload_mismatch`. Bytecode, a
  junction, an unreadable entry or a changed file had been reported as a manifest failure and a
  schema migration, which pointed recovery away from the damaged installation. A missing,
  malformed or mismatched manifest still reports `hook_runtime_manifest_invalid`.
- ETHOS's own dependency audit policy can change through a landing. The landing hook required a
  captured audit to match the policy its own build ships, and for ETHOS's source that is the very
  file being changed, so no renewal, cleanup or new disposition could ever land. For the product's
  own source, a captured audit now binds the policy committed at the exact head, and its raw
  findings are still re-evaluated. Every other repository still refuses a proof captured under a
  different product policy.
- Generated CI reference admission reads GitLab `before_script` and `after_script`, which it
  skipped, including nested script arrays and native array anchors, so an unowned command
  there is refused like one in `script`. A GitHub `${{ … }}`
  expression inside a `run` step is a value, so text after it is never taken as a command name.
- Historical signature-repair records are validated against the release-mirror location their
  source commit declared. Moving the mirror to `.ethos/release.toml` on 2026-10-16 made every
  record whose source declared it in the workspace binding fail
  `signature_repair_source_coordinates_mismatch`, so proposal and absorbed-lane retirement
  raised instead of observing conservation (DR-0013).
- Attestation set updates keep ending members after a ref is deleted. A retirement's deletion
  publication was counted as a selected tip, and its zero object made lifetime reachability
  unobservable, so every later update kept every member and reported
  `attestation_lifetime_reachability_unavailable`. A deletion is now its ref's latest
  publication but selects no commit.
- Authored-text validation runs before formatter selection, covering declared plain-text,
  INI, vocabulary and extensionless carriers as well as formatter inputs. Invalid UTF-8,
  NUL bytes and missing inputs are refused without writes; generated, upstream, archived
  and binary inputs keep their declared boundaries.
- The MIT license floor requires an actual named copyright holder even when a repository
  has no package metadata. A placeholder or empty holder does not establish a valid grant.

### Security

- The npm lock selects npm 12.2.1 and overrides Allure's `dompurify` 3.4.16 with 3.4.17,
  fixing the advisories in those replaced versions. Superseded audit dispositions are
  removed; findings without an official stable fix remain explicitly reported, and
  fixable findings still block. This retires the superseded npm dispositions and reports
  the unfixed braces advisory without accepting risk. The product lock remains the sole
  npm package owner.

## [0.2.0-alpha.7] - 2026-10-22

### Changed

- ETHOS is released under the MIT License instead of the Apache License 2.0. The MIT grant
  applies from 0.2.0-alpha.7; earlier releases keep the Apache-2.0 grant they shipped with.

### Fixed

- The hosted release can build its Windows runtime. The Windows leg of the 0.2.0-alpha.6 release
  stopped at `git_object_trust_anchor_unprotected` while binding the operator's commit trust, so
  that pre-release has no Windows archive: the CI binder restricted the signer file with POSIX
  modes, which leave a Windows ACL unchanged, and the hosted temporary root lets other users
  write. The binder now protects the file and its directory through the host's own protection
  authority, which the trust check observes, and keeps the signer file's LF line endings.
- Formatting, Markdown lint and prose share one judgement of authored text. A file whose content
  Git classifies as binary, such as Markdown that holds a NUL byte, is reported as
  `authored_text_binary:<path>` before any native tool reads it, and `lane format --apply` refuses
  it without writing; such a file used to pass, because the formatters keep its bytes. Git's
  classification of the worktree bytes decides, not a list of characters. The `text` and `eol`
  attributes only govern line-ending conversion, so a valid document marked `-text` passes.
- A command timeout's cleanup no longer fails on macOS when the timed-out process group's members
  have exited but are not yet reaped. `ethos publish` showed a `PermissionError` traceback instead
  of its unavailable remote observation. A member that stays unsignalable past the cleanup bound
  still fails the command.
- An exact `--patch` to a generated CI file admits the references its repository already owns.
  Release peers own their forge provider and Git remote, `mise exec … --` owns the command it
  runs, a governed repository may run the product's own runtime executables, such as `git`, and
  `requires-python` owns the interpreter. A one-line edit to an adopter's GitLab pipeline was
  refused with `product_reference_not_admitted_at_baseline:executable:git`. An executable that no
  declaration owns stays refused in `run` and `script` steps; commands in GitLab `before_script`
  and `after_script` are not yet observed.

## [0.2.0-alpha.6] - 2026-10-22

### Added

- An upstream source contract may name a committed received archive as
  `<path>.zip#sha256:<hex>`, for supplies released as a ZIP rather than an npm package. The
  source-integrity gate checks the archive's pinned SHA-256 and compares each declared member with
  its exact entry in memory, without extracting it; unselected entries stay unread, and a
  missing, unqualified or different entry leaves its members unproven.
- The repository paradigm judges each tracked file's line endings by its effective Git `text` and
  `eol` attributes, which `git check-attr` resolves from every applicable pattern. It checked only
  the last catch-all `*` pattern, so a later or nested pattern could still check a file out with
  CRLF or a host-dependent line ending. Such a file is now a `line-ending` gap; a file marked
  `-text` keeps its exact bytes, and a checkout that Git does not report blocks.
- The repository paradigm judges a tracked license grant. A root `LICENSE` must keep the standard
  text of one license whose SPDX template ETHOS pins by digest (MIT and Apache-2.0, from SPDX
  license-list-data v3.29.0), matched as the SPDX matching guidelines describe, with any
  copyright notice the template requires naming its holder and only the template's own title
  before it. A license outside that list is the repository's own text, which its package
  metadata names by a `LicenseRef-` identifier. `README.md` must link the grant, and every
  root `package.json`, `package-lock.json` or `pyproject.toml` that declares a license must name
  the same identifier. The license is the repository's choice, and a repository without a
  package needs none. The ETHOS README now links its license.

### Removed

- The shipped format-selection policy no longer names the retired
  `integrations/architecture-publisher` capture paths, removed from this repository on
  2026-10-14. Read-only checks no longer consult shipped byte-bound ownership; archived records
  stay excluded by path, and a repository's own carriers still bind only its formatters.

### Fixed

- The hosted release dispatch builds the release wheel on each platform it qualifies. The ETHOS
  wheel carries its platform's Node and Vale, so the one Linux x64 wheel that the 0.2.0-alpha.5
  dispatch built cannot install on Linux arm64, macOS or Windows; that version keeps its signed
  source tag and has no hosted pre-release. Publication also reads a Windows runner's archive
  path, so a qualified Windows leg is published instead of stopping the release.
- An installed console launcher that finds no single entry point for its name now says so on
  stderr before exiting 127; it exited silently. On Windows, shared-supply qualification failed
  at `mise exec -- ethos --version` with no output, so a failed Mise step now reports its exit
  status and output, and the installation takes the product version as its label, as adopters
  declare it, which shortens the path `cmd` must run from about 297 to 214 characters.
- A runtime an earlier ETHOS installed stays preservable. Hook installation pinned the previous
  runtime for rollback, and accepted a selected runtime pinned outside the repository, only if
  its `bin/ethos` equalled the current launcher, so any launcher change blocked every upgrade
  from an older runtime. The manifest still binds every runtime file; only reusing a runtime as
  the current build requires the current launcher.
- A runtime that Mise installs on Windows keeps its identity. Mise extracts archives without their
  file modes on Windows, so the installed files lack the read-only attribute of the sealed
  runtime, and the manifest check refused the installation that had just run `ethos --version`.
  On Windows the runtime identity now binds each file's content and its permissions without the
  write bits, which is what a sealed runtime records, so existing runtime digests are unchanged;
  POSIX modes stay bound in full. Installed-command acceptance also allows each command 600
  seconds instead of 180, because a hosted Windows runner timed out while installing a hook.
- An adopter's `ethos prove --gate` selection of a packaged gate that has no provider, such as
  `ruff` or `dependency-vulnerabilities`, returns `proof_gate_not_importable:<id>`, also when
  another selected gate depends on it. Such a gate runs the product's own Nox session, which
  an adopter does not have. Provider-backed packaged gates, such as the shared floors and
  `external-links`, still run in process.

## [0.2.0-alpha.5] - 2026-10-21

### Added

- A dispatch of the ETHOS CI workflow from accepted `main` with `release_tag` and `release_head`
  builds the release wheel once, qualifies it on Linux x64 and arm64, macOS arm64 and Windows x64,
  and publishes a GitHub pre-release whose archives match their qualification evidence, with
  `SHA256SUMS` and a Mise `http:ethos` declaration. A hosted runner holds no repository proof, so
  `nox -s build` and `nox -s install_smoke` accept `--tag v<version>` beside `--expect-head` and
  admit only the trusted signed tag of that exact source, version and curated entry; an unsigned,
  untrusted, misplaced or mismatched tag is refused before any build effect.
- A repository may declare its own byte-bound carriers in
  `.config/checks/format-selection/policy.toml`. Each `[[ownership]]` record names explicit
  `paths`, `format_owner = "immutable-carrier"`, `mutation_policy = "forbidden"` and a
  `validation_owner` from the repository's full proof set, whose gate verifies those bytes. Every
  formatter and every format check skips a bound file, while Markdown lint, prose, link and
  configuration validation still read it: forbidding a rewrite exempts no file from validation.
  Any other table or field, a gate outside the full proof set, or a linked or unreadable increment
  is refused as `format_selection_increment_invalid`, and a path the product already owns reports
  `multiple primary quality owners`.

### Changed

- A CI step may keep a shell program only as an official installer or operating-system glue that
  `.config/ci/retained-steps.toml` records by Forge file, job and the SHA-256 of the step text,
  with its owner, reason, platforms and target-platform evidence. Every listed job must still
  carry that exact text, so an edited step reports inline shell again and its record as stale.
  Gates and steps that run tracked scripts gain no such record.
- Accepted closeout renames a legacy release branch such as `master` to `main` with its worktree,
  in the same ref transaction as any legacy accepted and candidate names and from the accepted
  root under whichever name its table gives it, instead of refusing with
  `legacy_release_rename_unsupported`. Publication retirement deletes a published legacy release
  ref and refs under a legacy proposal prefix such as `submit/` only when the workspace table
  committed at the ref's head names them; an unreadable table grants no deletion. A peer that still
  serves the legacy release name as its default branch refuses the deletion, so move each peer's
  default branch to `main` first.
- **Breaking:** declared native outputs use tool-neutral formats: `junit-xml`, `cobertura-xml`
  (renamed from `coverage-xml`), `lcov` and `sarif`; `ruff-json` is removed. A Nox report, pytest
  events and a Python runtime report are optional and checked only when declared. `code_quality`
  judges native reports for every language by property and claims only the files they cover, so a
  repository's own tests and analyzers can evidence languages ETHOS does not check itself.
- A full proof waits for its repository's proof slot and until the host's 1- and 5-minute load
  averages are within `ETHOS_PROOF_HOST_LOAD_LIMIT` before any gate runs, so it does not start
  into concurrent proofs or local CI. A Work Lane proof whose candidate moved on ends at admission
  with `candidate_base_stale` instead of running gates for a head that could not land.
- Within one command, ETHOS reads each Git object named by its full ID once and observes the
  running build once; refs, the index, the worktree and failed reads stay fresh.
- Advanced the next product identity to `0.2.0-alpha.5`; local `commit-msg`,
  pre-push, GitHub, and GitLab now consume one repository commit-policy owner
  over the exact introduced commit range.
- Exposed the exact bundled OpenSpec version through the public version surface.
- Upgraded the repository-locked OpenSpec supply to 1.14.0, preserving official
  task source locations and stricter Change-metadata diagnostics. Exact runtime
  and release adoption remain separately verified.
- Converged current Python and npm dependencies, CI images, GitHub Actions,
  downloaded release tools, and the hosted Node LTS/current compatibility
  matrix on verified stable releases.
- Shortened the content-addressed host installation path while retaining
  full-digest ownership, so native Windows runtime modules can load reliably.
- Composed one declared Node test attempt with official c8 coverage reporting,
  retaining preload, concurrency, coverage configuration, failures and warnings.
  Invalid raw evidence is rejected; custody excludes symbolic-link targets.
- Moved locked native tool preparation from CI into the product supply owner.
  Packages include the locked Vale executable, publisher license and common
  prose policy; source and installed consumers use those owned bytes without
  falling back to an ambient executable.
- Active OpenSpec proposals and designs now keep the literal headings of the
  templates that the official CLI resolves, and active Change artifacts share
  the 512-line Markdown ceiling. Proof first archives the selected Change in a
  disposable projection and validates the archived specifications strictly, so
  an over-long MODIFIED requirement fails before any gate runs.
- ETHOS's own gate registry is recognized by Git history shared with the running
  build instead of byte equality with the installed packaged copy, so a product
  registry edit lands ordinarily. Any other repository, including a verbatim
  copy of the product registry, keeps the shared quality floor.
- Repository-authored names may carry a BCP 47 language tag in its canonical case
  as a dot-separated segment, such as `captions.zh-CN.vtt`. Paths that Git
  attributes mark `linguist-vendored` or `linguist-generated` keep their upstream
  names.
- Lane retirement's open-file observation covers the processes the invoking user
  may inspect. On Linux, a process that denies every `/proc` entry `lsof` reads,
  its descriptor links and threads' entries included, is uninspectable rather than
  an incomplete observation, so non-root users can retire reviewed content; each
  admission reports such processes once by PID, UID and command, a recovered
  retirement reports the admission that removed the worktree, and Darwin, whose
  `lsof` omits them, reports the list as unavailable.

### Removed

- Retired the experimental Node coverage collector and unused LCOV interpretation.
- Retired the `python-size` gate; the repository paradigm report measures the
  same 512 effective-line ceiling in the repository audit.

### Fixed

- A new OpenSpec Change bootstraps beside legacy Changes that keep dated names. The official list
  read refused every listed name that broke the logical naming rule; it now refuses only a
  malformed or repeated name, and the new target still meets the rule.
- A package manager can remove the runtime archive it installed. Archive directories open to
  their owner while file modes and bytes stay in the runtime digest, so `mise uninstall` no longer
  fails with Permission denied on a sealed tree. Shared-supply qualification installs the archive
  as a locked Mise `http:` tool, runs its relocated `ethos` console and uninstalls it natively.
- Windows runtimes write relocatable `Scripts/<name>.cmd` console launchers. The rewrite looked
  for console scripts beside the interpreter, where Windows keeps none, and kept the installer's
  launcher, which names the build-time interpreter.
- The configuration quality gate no longer fetches the schema a TOML document declares. Taplo
  still loaded a `$schema` key or a `#:schema` directive under `--no-schema`, so the gate failed
  offline and depended on remote content, such as a knip schema on unpkg. The shipped Taplo
  configuration now disables schemas, and the gate lints with it alone, because a repository
  increment adds nothing to a schema-free lint.
- Patch admission and `lane format --apply` give `git apply` the patch as bytes. A Windows text
  stream writes each newline as CRLF, and Git read each carriage return as trailing whitespace, so
  on Windows patch admission refused every installed format apply as a preimage mismatch.
- Quality script discovery reports `quality_script_discovery_unknown` when `git grep` writes an
  error, such as an unreadable blob, even though another script matched and Git exited 0. The
  unreadable file was dropped from script roles without a gap.
- Accepted closeout of a self-hosted root now names `mise --cd <root> run bootstrap` as its next
  action when the advance leaves the hook runtime, built from the replaced accepted head, stale.
  It named `ethos publish`, while write admission reported `runtime_build_stale` until the lander
  refreshed the environment and reinstalled the hook by hand.
- The prose, Markdown lint, link, source format and configuration quality gates now bind the
  native configuration their tools read, as each gate's `tools` in the gate registry declares,
  Vale's styles and vocabularies included. Changing only one of those files changes the gate's
  bound sources, so a proof made before the change no longer satisfies it. Before, the prose
  gate's Vale configuration was outside its sources and an edited rule could reuse a stale
  result.
- On Windows the link gates decode Lychee's report as the UTF-8 it always writes. Decoding it with
  the ANSI code page failed on the summary's emoji and left both gates unknown.
- The product npm lock overrides markdownlint-cli2's exact `markdown-it` 15.0.1 pin with 15.0.3,
  which fixes GHSA-r7fv-28h4-cvq7; the dependency audit blocked every proof on that finding.
- The locked uv, its CI setup and the Linux supply image base move to uv 0.13.4. Earlier uv
  releases trust a compromised emSign root in their bundled CA store (GHSA-hq85-5cpj-mr62), and
  the dependency audit blocked every proof on that finding.
- Lane retirement on macOS admits the `lsof` record of a revoked descriptor, such as the terminal
  of an ended session, which names `(revoked)` without a type, device or inode and holds no file.
  Any process holding one made the open-file observation unavailable and blocked retirement.
- The repair for an authored-name gap now also names marking the path `linguist-vendored` or
  `linguist-generated` in `.gitattributes`. It named only the kebab-case rename, so adopters were
  told to rename third-party fonts, license and notice files that keep their upstream names once
  marked received.
- The source format, Markdown lint and configuration quality gates read the repository's
  Prettier ignore file at its paradigm carrier, `.config/checks/prettier/prettierignore`, whose
  patterns resolve from that directory. They read only a root `.prettierignore`, so an ignore
  file in its carrier excluded nothing and the immutable records it names reported format drift.
  A root `.prettierignore` is now refused as
  `native_tool_configuration_location_invalid:prettier-ignore`, like any misplaced native
  configuration, and the repository paradigm already reports its move.
- An active proposal or design that lacks a heading of its official template no longer locks
  its repository. Strict validation accepts such a Change, so prewrite previously blocked every
  path on the template gap, including the drifted file and an exact restoring patch. When template
  drift is the only blocking gap, prewrite now admits the selected Change's drifted files, and no
  other path, for repair; any other blocking gap keeps the repair closed.
- Lane retirement no longer counts an empty directory that another process holds open, such as
  an agent's `.claude/.cc-writes`, as content in use; held files and non-empty directories
  still block.
- Limited accepted-source delivery reuse to the current accepted commit;
  other exact push objects retain independent proof and contribution-range
  checks without requiring local accepted-ref equality.
- Validated declared Vale vocabulary with the locked native parser; unconsumed,
  malformed or missing selected vocabulary now fails configuration quality
  without rewriting its source or relying on an ambient executable. Section-only
  vocabulary is compiled while native optional files remain optional.
- Aligned bootstrap and hosted-proof test fixtures with the declared native Vale
  supply, preserving preparation-failure refusal and platform prerequisite checks.
- Refreshed the architecture learning source binding after reviewed continuation
  and retention changes, without changing the authored graph meaning.
- Preserved official OpenSpec apply refusal while admitting repair of its exact
  selected existing task artifact from native schema and tracking observations.
- Allowed planning without an unselected, observably absent local Skill portfolio;
  required, incomplete, dangling and unreadable portfolio state remains blocking.
- Observed the npm dependency audit again, at most three attempts, when npm
  reports that its bulk advisory request itself failed; npm never retries that
  POST. Every attempt stays in the receipt, and findings, malformed reports and
  other native failures are still observed once.
- Stopped Markdown lint from rejecting what Prettier writes: Prettier uses
  underscore emphasis but asterisks inside a word, so an emphasis style is now
  required only in official OpenSpec artifacts, which Prettier does not format.
- Named a Work Lane's worktree family after the canonical checkout that owns the
  Git common directory, so a lane started from an accepted sibling worktree such
  as `<repository>-accepted` lands in `<repository>-worktrees/`.
- Stopped Linux lane retirement from treating a process that exits during the
  open-file scan as an unreadable observation. `lsof` records such a process or
  descriptor only by the `/proc` entry it failed to read, or by the target it read
  before the descriptor's `stat` failed, without a type, device or inode. A scan
  left incomplete by an unreadable record is taken again, at most three times
  within one 30-second timeout, and a record that stays unreadable still blocks
  retirement.
- Stopped Linux lane retirement from treating a netlink socket as an unreadable
  observation. `lsof` prints a socket it finds in the kernel's socket tables by
  its socket inode alone, netlink as unix, and no such socket is a file a
  worktree holds.

## [0.2.0-alpha.2] - 2026-08-30

### Changed

- Repository acceptance, development package builds, and explicit releases now
  have separate identities; accepted source produces a unique PEP 440
  development build instead of silently claiming the release version.
- `proposal/*` is a governed remote review-ref projection; `work/*` remains the
  sole local authoring lane.

### Removed

- Removed the duplicate local `proposal_lane` role and its protected-write
  semantics.
- Removed `channel` and `acceptance_state` from build and runtime manifests.

## [0.2.0-alpha.1] - 2026-08-27

### Added

- The terminal repository trust kernel: canonical Commitment and Attestation
  contracts, deterministic plans, exact Git effects, and post-effect evidence.
- Governed Work Lane and Lease lifecycle, candidate/accepted-root promotion,
  exact object publication, and package-only immutable hook runtimes.
- Repository-native quality, source-budget, evidence, supply-chain, and
  OpenSpec lifecycle gates.

### Changed

- Consolidated the Python implementation into one `ethos` package and removed
  retired compatibility control planes and duplicate lifecycle owners.
- Moved shared mutable runtime state under the Git common directory and made
  generated hooks thin projections over the selected immutable runtime.
- Converged status, plan, proof, mutation, archive, and closeout results on the
  schema-version-2 verdict model.

### Fixed

- Hardened exact-CAS mutation, compensation, ownerless-lane preservation,
  runtime bootstrap, cross-worktree state, and hosted proof execution.

## [0.1.0-alpha.2] - 2026-07-24

### Added

- Release governance files for GitLab visibility: `LICENSE`, `CONTRIBUTING.md`,
  `CHANGELOG.md`, GitLab CI, and GitLab templates.
- Schema validation, gate registry, commit/signature policy, adoption profiles,
  self-evolution ledger, and MCP server descriptor.
- Machine-readable SSH commit signature enforcement for release HEAD checks.
- Secret-scanning gate (gitleaks) and Markdown lint gate (markdownlint-cli2),
  wired into hosted and local CI.

### Changed

- Coverage floor raised to 100% and enforced across
  `coverage.ini`, the test runner, and the coverage policy.
- npm CI jobs install Node from nodejs.org on the cached `python:3.12` image
  instead of pulling the unreachable `node:24` registry image.

### Fixed

- Every CI job auto-retries on infrastructure failures (image-pull timeouts,
  runner faults) while genuine gate breaches still fail immediately.
- Cross-platform coverage: `git_common_dir` and lease-expiry branches are pinned
  so the 100% floor holds on Linux and macOS alike.
- Hardened `coverage.xml` parsing against XXE (defusedxml) and installed Taplo
  from a prebuilt binary to avoid a broken aarch64 source build.
- GitLab verification reclones complete history so replay checks resolve pinned
  commits even when a runner workspace was previously shallow.

## [0.1.0-alpha.1] - 2026-06-30

### Added

- Standalone ETHOS product workspace with six package topology.
- Kernel model, action graph, command plane, evidence/provenance, docs registry,
  claims, local state, assistant projections, and product hardening evidence.
