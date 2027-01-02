# repository-paradigm Specification

## Purpose

Defines the common repository contract that every ETHOS-governed repository, ETHOS included, satisfies, and the uniform conformance verdict that ETHOS derives from it.

## Requirements

### Requirement: One paradigm governs every repository

ETHOS SHALL evaluate every governed repository, ETHOS included, against one repository paradigm that ETHOS owns. The paradigm SHALL contain only obligations shared by every governed repository, plus ecosystem modules that apply exactly when a repository uses that ecosystem. A repository SHALL NOT declare paradigm exceptions; changing an obligation SHALL require an ETHOS Change.

#### Scenario: A repository declares an exception

- **WHEN** a repository binding names a paradigm exception or an unknown paradigm option
- **THEN** strict binding validation fails closed
- **AND** the obligation is still evaluated.

#### Scenario: An ecosystem module is not used

- **WHEN** a repository tracks no `package.json`
- **THEN** no Node module obligation is evaluated for it.

### Requirement: Product layout remains repository-owned

The paradigm SHALL NOT prescribe product or domain structure. Source trees, content, media, test
organization, documentation subject layout and provider shape SHALL remain the repository's
choice, provided they do not occupy a carrier that the paradigm owns and every directory stays
within the declared directory fan-out bound.

#### Scenario: Different product shapes conform

- **WHEN** one repository keeps `cmd/` and `internal/` and another keeps `content/` and `media/`
- **THEN** neither receives a paradigm gap for those trees

### Requirement: The root carries only protocol entries

Every tracked root file and dot-directory SHALL belong to the paradigm root catalog: entry documents, Git and editor protocol files, Forge entries, the ETHOS, OpenSpec and agent roots, and the manifests, locks and runner entry of an applied ecosystem module. Non-dot root directories SHALL remain product-owned.

#### Scenario: Tool configuration sits at the root

- **WHEN** the root tracks `pytest.ini` or `.prettierrc.json`
- **THEN** the paradigm reports a misplaced configuration with its canonical `.config/` path.

#### Scenario: An agent-specific entry is tracked

- **WHEN** the root tracks `CLAUDE.md` or a host projection root such as `.claude/`
- **THEN** the paradigm reports an unadmitted root entry.

### Requirement: Agent and reader entry is singular

Every governed repository SHALL keep `AGENTS.md`, `CONTRIBUTING.md` and `README.md` at its root.
`AGENTS.md` SHALL be the only agent entry; repository-local Skills SHALL live under
`.agents/skills/`.

#### Scenario: A repository lacks the agent entry

- **WHEN** a governed repository has no root `AGENTS.md`
- **THEN** the paradigm reports a missing entry document.

#### Scenario: A repository lacks the contributor guide

- **WHEN** a governed repository that publishes to two forges has no root `CONTRIBUTING.md`
- **THEN** the paradigm reports a missing entry document

### Requirement: Tool configuration lives in the configuration plane

Tool configuration SHALL live under `.config/checks/<owner>/`, `.config/release/<owner>/`, `.config/ci/`, or a toolchain root: `.config/mise/` and the package-manager roots it binds. `<owner>` SHALL name the consuming tool, or the repository check when only repository-owned parameters exist. Native files SHALL keep the tool's canonical basename and repository-owned parameters SHALL be `policy.toml`.

#### Scenario: Configuration is grouped by concern

- **WHEN** Gitleaks configuration is tracked as `.config/checks/secrets/gitleaks.toml`
- **THEN** the paradigm reports its canonical path `.config/checks/gitleaks/gitleaks.toml`.

#### Scenario: Native and repository parameters share an owner

- **WHEN** `.config/checks/coverage/` holds `coverage.toml` and a repository-owned floor in `policy.toml`
- **THEN** both files conform.

### Requirement: Configuration uses TOML where the tool reads TOML

When the consuming tool reads TOML configuration, its tracked configuration SHALL be TOML. Another format SHALL be used only for a tool that cannot read TOML, and then in that tool's native format.

#### Scenario: A TOML-capable tool uses JSON

- **WHEN** Prettier configuration is tracked as JSON
- **THEN** the paradigm reports that the configuration must be TOML.

#### Scenario: A tool without TOML support

- **WHEN** Vale configuration is tracked as `vale.ini`
- **THEN** it conforms.

### Requirement: The configuration plane holds only consumed configuration

Every tracked file under `.config/` SHALL be consumed by a tool or a repository check. Documentation, scripts, plans, inventories, evidence and generated output SHALL NOT live under `.config/`.

#### Scenario: Explanation is placed in the configuration plane

- **WHEN** `.config/README.md` or `.config/checks/secrets/README.md` is tracked
- **THEN** the paradigm reports a non-configuration carrier.

### Requirement: Configuration is bound explicitly

Repository-owned invocations SHALL pass tool configuration paths explicitly. The paradigm SHALL NOT admit a root file whose purpose is to point a tool at `.config/`. Package manifests SHALL carry packaging, dependency and workspace metadata, not the policy of a tool that accepts an explicit configuration file.

#### Scenario: A root pointer remains

- **WHEN** a root `ruff.toml` only extends `.config/checks/ruff/ruff.toml`
- **THEN** the paradigm reports an unadmitted root pointer.

#### Scenario: Tool policy is embedded in a manifest

- **WHEN** `pyproject.toml` declares `[tool.pytest.ini_options]`
- **THEN** the paradigm reports embedded tool policy with its canonical path.

#### Scenario: A TypeScript project is passed explicitly

- **WHEN** a repository keeps its TypeScript project at `.config/checks/typescript/tsconfig.json` and passes it to `tsc --project` and to Knip's `typescript.config`
- **THEN** the carrier conforms in Python, Node and Go repositories
- **AND** a root `tsconfig.json` or `jsconfig.json` is reported with that canonical path.

### Requirement: Staged admission reads canonical configuration

When a repository configures secret scanning or Ruff, native pre-commit admission SHALL use the
configuration at its canonical `.config/` path. Configuration found anywhere else SHALL be reported
as a gap and SHALL NOT silently disable the check. When a repository configures no Ruff,
pre-commit admission SHALL check staged Python with the shipped Ruff settings.

#### Scenario: Secret scanning configuration moves

- **WHEN** Gitleaks configuration exists only at `.config/checks/gitleaks/gitleaks.toml`
- **THEN** pre-commit admission scans the staged content with that configuration.

#### Scenario: A repository keeps no Ruff configuration

- **WHEN** a repository tracks no Ruff configuration and stages a Python file that the shipped Ruff
  settings would reformat
- **THEN** pre-commit admission refuses the commit with `pre_commit_python_format_failed` for that
  path.

### Requirement: The binding uses only ETHOS-defined files

The tracked `.ethos/` binding SHALL contain only `profile.toml`, `workspace.toml`, `release.toml`,
`rules.toml` and `templates.toml`. A repository SHALL declare its own proof gates in `profile.toml`
or in the gate registry file its profile names, and receives the shared obligations its facts
select. `workspace.toml` SHALL declare only `[commit_policy]`, and a repository that declares none
SHALL NOT track it.

#### Scenario: A legacy binding file is tracked

- **WHEN** `.ethos/assistants.toml`, `.ethos/project.toml` or `.ethos/gates.toml` is tracked
- **THEN** the paradigm reports a binding file outside the ETHOS schema set.

#### Scenario: A profile names its own gate registry

- **WHEN** a profile names a tracked registry file outside `.ethos/`, such as
  `system/repository-gates.toml`
- **THEN** the repository's proof gates are that file's gates plus the shared obligations its facts
  select
- **AND** the registry's path does not change which shared obligations apply

#### Scenario: A workspace declares a table no reader consults

- **WHEN** `.ethos/workspace.toml` declares `[[package]]`
- **THEN** the paradigm reports the table and the repair deletes it.

#### Scenario: A workspace binding declares nothing else

- **WHEN** `.ethos/workspace.toml` declares only `[branch_roles]` with `release_mirror =
"independent"`
- **THEN** the repair deletes `.ethos/workspace.toml`.

### Requirement: OpenSpec carries the common rules

Every governed repository that tracks OpenSpec artifacts SHALL select the `spec-driven` schema in
`openspec/config.yaml`, and each artifact's rules SHALL begin with the common rules that the
paradigm contract holds. Repository-specific rules SHALL only follow those common rules. The
paradigm contract's OpenSpec table SHALL also declare `rebuild.toml` as the one Change-local record
that ETHOS reads in a Change's directory beside its official artifacts.

#### Scenario: The common task rule is missing

- **WHEN** a repository configuration omits the common tasks rule
- **THEN** the paradigm reports the missing common rule.

#### Scenario: Repository rules come before the common rules

- **WHEN** a configuration lists only its own proposal rule, in a flow sequence
- **THEN** the repair rewrites the proposal rules as a block sequence that begins with the common
  rules and keeps the repository's rule after them, leaving every other key and comment unchanged.

#### Scenario: A repository selects its own schema

- **WHEN** a configuration selects a schema other than `spec-driven`
- **THEN** the paradigm reports the schema, and the repair leaves that gap report-only.

#### Scenario: A repository tracks no OpenSpec artifact

- **WHEN** a repository tracks no path under `openspec/`
- **THEN** the paradigm reports no OpenSpec gap.

#### Scenario: A Change carries a rebuild record

- **WHEN** a Change's directory holds `rebuild.toml`, whose entries are digests and no markers
- **THEN** ETHOS reads it as that Change's declared record
- **AND** the Change lands and archives without `record_marker_unpaired`

### Requirement: Commits follow one grammar and carry an SSH signature

Every governed repository SHALL use the commit subject grammar of the paradigm contract: the
Conventional Commit types build, chore, ci, docs, feat, fix, perf, refactor, revert, style and
test, an optional lowercase kebab-case scope and an optional breaking marker `!`. Every commit
SHALL carry an SSH signature. `[commit_policy]` MAY restrict scopes and constrain identities; it
SHALL NOT restate the grammar or the signature.

#### Scenario: The binding declares no subject grammar

- **WHEN** `[commit_policy]` declares no `subject_pattern`
- **THEN** commit admission accepts `feat(cli)!: drop the legacy flag` and `style: reformat`, and
  rejects `spec(cli): add`.

#### Scenario: A repository declares no commit policy

- **WHEN** a repository tracks no `[commit_policy]`
- **THEN** commit admission requires the shared grammar and a trusted SSH signature on every
  introduced commit
- **AND** ETHOS signs the commits it creates.

#### Scenario: A repository adds a type

- **WHEN** a repository commit policy declares its own `subject_pattern`, for example one that
  admits a `spec` type
- **THEN** the paradigm reports a restated commit grammar.

#### Scenario: A binding restates the signature

- **WHEN** `[commit_policy]` declares `signing_required` or `signing_format`, with any value
- **THEN** the paradigm reports a restated signature declaration and the repair deletes it
- **AND** commit admission still requires an SSH signature.

#### Scenario: A scope list is declared

- **WHEN** a repository declares the scopes `cli` and `relay`
- **THEN** commit admission rejects `fix(other): repair`.

### Requirement: Each repository keeps its lifecycle signer locally

ETHOS runs Git without global configuration, so every governed repository SHALL keep its lifecycle signer, `user.signingkey` with an optional `gpg.ssh.program`, and its trust anchor `gpg.ssh.allowedSignersFile` in local configuration. Formation SHALL write the creator's reviewed signer and anchor before it signs the initial commit. Status SHALL report the signer and SHALL block without it only in the roles that create lifecycle commits.

#### Scenario: A formed repository starts signed

- **WHEN** `ethos adopt --create` applies a reviewed plan that names the creator's signing key and trust anchor
- **THEN** the initial commit carries an SSH signature that the anchor verifies
- **AND** the new repository's local configuration holds the signer and the anchor.

#### Scenario: Formation names no signer

- **WHEN** a formation request names no signing key or no trust anchor
- **THEN** the preview refuses, and neither the target nor its candidate worktree exists.

#### Scenario: A lifecycle role has no signer

- **WHEN** status observes the accepted root, the candidate or a Work Lane whose local configuration has no valid signing key
- **THEN** commit enforcement is unready, and its next action is the exact local `user.signingkey` setting
- **AND** a detached checkout reports the same signer without blocking.

#### Scenario: The trust anchor is missing

- **WHEN** a repository has no local trust anchor
- **THEN** status and signer authorization name the same local `gpg.ssh.allowedSignersFile` setting.

#### Scenario: Signer authorization reads the lifecycle signer

- **WHEN** `ethos lane trust-commit-signer` authorizes a repository's configured signer
- **THEN** it reads the same local signing key and admits the same key types as lifecycle commit creation
- **AND** a key that commit creation refuses never enters the trust anchor, and the refusal names the local setting.

### Requirement: Branch roles and Work Lanes use the standard names

The repository paradigm SHALL fix the branch role names: release `main`, accepted `dev`, candidate `candidate/dev`, Work Lanes under `work/` and proposals under `proposal/`. ETHOS SHALL read nothing from `[branch_roles]`. A repository whose release branch follows its accepted branch SHALL declare `[release] mirror = "accepted_ff"` in `.ethos/release.toml`; otherwise the release mirror is independent. Every Work Lane worktree SHALL be a sibling at `<repository>-worktrees/<yyyymmdd>-<slug>/`.

#### Scenario: A review prefix differs

- **WHEN** a workspace declares `submit/` as its proposal prefix
- **THEN** the paradigm reports a legacy branch-role name
- **AND** ETHOS still uses `proposal/`.

#### Scenario: A workspace declares a standard name

- **WHEN** `[branch_roles]` declares `accepted_branch = "dev"`
- **THEN** the paradigm reports the declared name and names its removal.

#### Scenario: A Work Lane name already carries a date

- **WHEN** `ethos lane start 20261016-archive-relocation` runs
- **THEN** lane start refuses the name and names `archive-relocation` as the repair
- **AND** no Work Lane path repeats its date.

#### Scenario: A workspace declares the retired sibling-worktree setting

- **WHEN** `[branch_roles]` declares `canonical_sibling_worktrees = false`
- **THEN** `ethos lane start feature` still places the Work Lane at `<repository>-worktrees/<yyyymmdd>-feature/`
- **AND** the paradigm reports the setting and the repair deletes it.

#### Scenario: The release binding declares the mirror

- **WHEN** `.ethos/release.toml` declares `[release] mirror = "accepted_ff"`
- **THEN** accepted closeout, publication and ref admission read the standard names with an accepted fast-forward release mirror.

#### Scenario: A workspace still declares the mirror

- **WHEN** `[branch_roles]` declares `release_mirror = "accepted_ff"` and `.ethos/release.toml` declares no mirror
- **THEN** ETHOS reads an independent release mirror
- **AND** the paradigm reports both carriers and the repair moves the mirror to `[release] mirror`.

### Requirement: Accepted closeout renames legacy role refs

When the committed table declares a legacy name for the accepted, candidate or release role,
accepted closeout SHALL, in one ref transaction, create each standard role ref at the head of the
legacy ref it replaces and delete that legacy ref, and SHALL bind each worktree on a renamed ref
by compare-and-swap in an authorized apply, on Git 2.46 or later. Git
admission SHALL refuse any other move of a legacy role ref, except deleting one whose successor
holds its commit.

#### Scenario: A repository adopted under legacy names

- **WHEN** the committed table names `accepted/train` and `candidate/train` and the accepted root
  is bound to `accepted/train`
- **THEN** closeout leaves `dev` and `candidate/dev` at the heads those refs had and removes the
  legacy refs
- **AND** the accepted and candidate worktrees are bound to `dev` and `candidate/dev`.

#### Scenario: A legacy role ref is moved directly

- **WHEN** a user runs `git branch -m accepted/train dev`
- **THEN** Git admission refuses the update with `legacy_role_ref_protected`.

#### Scenario: A legacy role ref duplicates its successor

- **WHEN** the committed table names `integration/dev` as the legacy candidate name, and
  `candidate/dev` holds the same commit as `integration/dev`
- **THEN** the absorbed-ref retirement deletes `integration/dev`, and Git admission admits that
  deletion
- **AND** no other legacy role ref is renamed or moved.

#### Scenario: An interrupted binding is previewed

- **WHEN** the refs are renamed but the accepted and candidate worktrees still name `accepted/train`
  and `candidate/train`
- **THEN** `ethos land --closeout --json` reports `branch_role_rebinding_pending` for both and
  changes no `HEAD`
- **AND** its next action is the closeout apply with `--expect-head` set to the head of `dev`

#### Scenario: A refused apply binds nothing

- **WHEN** that apply lacks `--authorize` or names another head
- **THEN** it blocks and every `HEAD` still names its legacy ref

#### Scenario: A worktree moves after detection

- **WHEN** a worktree's `HEAD` no longer names its legacy ref when the binder writes
- **THEN** that worktree keeps its `HEAD` and the apply blocks with
  `branch_role_worktree_binding_stale`

#### Scenario: Git lacks symbolic-ref transactions

- **WHEN** Git refuses the `symref-verify` probe of `git update-ref --stdin`
- **THEN** the rename, retained-topic and rebinding applies refuse with
  `branch_role_rename_git_unsupported` and no ref or `HEAD` moves

#### Scenario: Only the release name is legacy

- **WHEN** the committed table names `master` as the release branch and the
  standard names for every other role, and the accepted root is bound to `dev`
- **THEN** closeout renames `master` to `main` and moves no other ref.

### Requirement: Publication retires published legacy role refs

Publication retirement SHALL delete a published ref whose name the table committed at its remote head declares as a legacy accepted or candidate name only when that name has no current role and the accepted head, locally and on the peer, contains the remote head.

#### Scenario: A renamed accepted ref is still published

- **WHEN** a peer still carries `accepted/train` at a head whose table declares `accepted_branch = "accepted/train"` and the peer's `dev` contains that head
- **THEN** `ethos publish --retire --ref refs/heads/accepted/train` deletes it on each peer.

#### Scenario: The table at the head declares another name

- **WHEN** a peer carries `topic` at a head whose table declares no `topic` role name
- **THEN** publication retirement refuses `refs/heads/topic` as not a proposal.

### Requirement: Publication peers name their Git remotes after themselves

With two or more publication peers declared in `.ethos/release.toml`, each SHALL name its Git remote
by its own peer id, so a GitLab peer `gitlab` uses the remote `gitlab` and a GitHub peer `github`
uses `github`, and none SHALL use the clone remote name. A sole publication peer MAY keep the clone
remote name, which the repository paradigm declares as Git's default `origin`, the name `git clone`
gives the one remote it clones from.

#### Scenario: A peer keeps the implicit remote name

- **WHEN** the release binding declares the peers `gitlab` and `github`, and `gitlab` has
  `git_remote = "origin"`
- **THEN** the paradigm reports the peer and the rename to `gitlab`.

#### Scenario: A sole peer keeps the clone's name

- **WHEN** the release binding declares only the peer `gitlab`, with `git_remote = "origin"`
- **THEN** the paradigm reports no remote gap

### Requirement: Documents carry YAML front matter

Documentation under the profile docs root SHALL begin with YAML front matter that carries `subject`, `role`, `state` and `relations`. Metadata SHALL NOT be wrapped in comments or another syntax.

#### Scenario: Metadata is wrapped in a comment

- **WHEN** a document carries its metadata inside an HTML comment
- **THEN** the paradigm reports non-standard front matter.

### Requirement: Decision records use one name grammar

A repository that keeps decision records SHALL name each `dr-NNNN-<topic>.md`, with a four-digit number and a lowercase kebab-case topic. A repository without decision records SHALL NOT need a decisions directory.

#### Scenario: A decision record uses another prefix

- **WHEN** a decision record is named `adr-0004-storage.md` or `DR-0004-storage.md`
- **THEN** the paradigm reports a non-standard decision record name.

### Requirement: Formatter inputs respect declared carrier ownership

A formatter's declared inputs SHALL exclude carriers that already have another declared owner, such as official OpenSpec artifacts. Those carriers SHALL keep their own owner and checks, layout included.

#### Scenario: A carrier has an official owner

- **WHEN** a repository declares its OpenSpec artifacts official-owner-only
- **THEN** the Markdown formatter's inputs exclude them, their own checks still run, and no other rule lays them out.

### Requirement: Text normalization is declared

Every governed repository SHALL keep `.editorconfig` and `.gitattributes` that select UTF-8, LF line endings and a final newline for tracked text. The last `.gitattributes` pattern for every file SHALL be `* text=auto eol=lf`; narrower patterns MAY mark specific carriers as binary or byte-exact, but SHALL NOT give a tracked file CRLF or host-dependent line endings under the attributes that Git resolves.

#### Scenario: Line endings are undeclared

- **WHEN** a governed repository has no `.gitattributes`
- **THEN** the paradigm reports missing text normalization.

#### Scenario: A narrower pattern selects another line ending

- **WHEN** a conforming `.gitattributes` is followed by `run.cmd eol=crlf`, or a nested `.gitattributes` gives `docs/*.md` no `eol`
- **THEN** the paradigm reports each file whose effective attributes select that line ending, with a repair that drops the override or marks the file `-text`
- **AND** a file marked `-text`, `binary` or byte-exact keeps its bytes without a gap.

### Requirement: Configured formatters share one width

Every configured formatter SHALL use a line width of 100, including Prettier, Taplo and Ruff. A
repository that configures Ruff SHALL declare its own `target-version` in its Ruff carrier. The
format check SHALL render a repository's Python at that target, and at the paradigm's declared
default where the repository declares none. The target of the shipped settings, which is ETHOS's
own, SHALL decide no other repository's layout.

#### Scenario: A formatter keeps its default width

- **WHEN** a repository's Ruff configuration sets or defaults to a line length of 88
- **THEN** the paradigm reports a non-common formatter width.

#### Scenario: A repository's Ruff target decides its Python layout

- **WHEN** a repository's Ruff carrier declares `target-version = "py314"` and a file holds
  `except (ValueError, TypeError):`
- **THEN** the format check renders it as `except ValueError, TypeError:`, the form Ruff writes from
  Python 3.14 on.

#### Scenario: A target below the shipped one keeps its layout

- **WHEN** a repository's Ruff carrier declares `target-version = "py312"` and a file holds
  `except (ValueError, TypeError):`
- **THEN** the format check keeps that form, although the shipped settings target Python 3.14

#### Scenario: A repository declares no target

- **WHEN** a repository's Ruff carrier declares no `target-version`, or the repository has no Ruff
  carrier, and a file holds `except (ValueError, TypeError):`
- **THEN** the format check keeps that form, the layout of the paradigm's declared default

### Requirement: Code files stay within the common size ceiling

Every tracked file of a registry language SHALL have at most `code_effective_lines` effective lines,
the lines that hold a token that is not whitespace, a comment or documentation, unless Git
attributes mark it vendored or generated or it is a declared byte-bound carrier. The contract SHALL
hold a default of 500 and a bound of 1000 for both per-file ceilings. A binding MAY declare one
whole-tree value in `.ethos/rules.toml` `[paradigm.size]`; an invalid one SHALL leave the default in
force.

#### Scenario: A Python file outgrows the ceiling

- **WHEN** a governed repository that declares no code ceiling tracks a Python file with 501
  effective lines
- **THEN** the paradigm reports the file and the 500-line ceiling.

#### Scenario: A file in another language outgrows the ceiling

- **WHEN** a governed repository that declares no code ceiling tracks a Go, Rust or JavaScript file
  with 501 effective lines
- **THEN** the paradigm reports the file and the 500-line ceiling.

#### Scenario: Comments and documentation do not count

- **WHEN** a tracked Rust file holds 450 lines of code, 20 attribute lines and 100 lines of `///`
  documentation and `//` comments
- **THEN** it has 470 effective lines and passes the default ceiling.

#### Scenario: The registry decides what is code

- **WHEN** a repository tracks TOML, JSON, YAML, CUE and Markdown files with 800 lines each
- **THEN** the code ceiling measures none of them.

#### Scenario: A received file is not measured

- **WHEN** the repository's `.gitattributes` marks a tracked JavaScript file with 900 effective
  lines `linguist-generated`
- **THEN** the paradigm reports no code size gap for it.

#### Scenario: A byte-bound carrier is not measured

- **WHEN** the repository's format selection declares a tracked JavaScript file with 900 effective
  lines an immutable carrier whose bytes one of its proof gates verifies
- **THEN** the paradigm reports no code size gap for it
- **AND** an invalid carrier declaration leaves the file measured.

#### Scenario: A repository declares a lower ceiling

- **WHEN** `[paradigm.size]` declares `code_effective_lines = 400` and a tracked Go file has 450
  effective lines
- **THEN** the paradigm reports the file and the 400-line ceiling.

#### Scenario: A repository declares a higher ceiling with its reason

- **WHEN** `[paradigm.size]` declares `code_effective_lines = 700` and `[paradigm.size.reasons]`
  states why
- **THEN** a tracked code file with 650 effective lines passes
- **AND** the paradigm report lists the declared value and its reason as a deviation from the
  default.

#### Scenario: An invalid declaration leaves the default in force

- **WHEN** `[paradigm.size]` declares `code_effective_lines = 700` without a reason, declares
  `1200`, declares a value that is not a positive integer or names an unknown key
- **THEN** the paradigm reports the declaration
- **AND** a tracked code file with 650 effective lines is reported against the 500-line ceiling.

#### Scenario: A binding restates a ceiling

- **WHEN** `[paradigm.size]` declares `code_effective_lines = 500`
- **THEN** the paradigm reports a binding that restates a paradigm value.

#### Scenario: A binding declares a retired key

- **WHEN** `[paradigm.size]` declares `python_effective_lines` or `markdown_nonblank_lines`
- **THEN** the paradigm reports the declaration with the repair to rename it `code_effective_lines`
  or `document_nonblank_lines`
- **AND** the default stays in force.

#### Scenario: A binding keeps the retired table

- **WHEN** `.ethos/rules.toml` declares `[quality.code_size]`
- **THEN** the paradigm reports the table with the repair to declare `[paradigm.size]`.

### Requirement: JavaScript execution environments are declared and validated

A repository MAY declare in `.config/checks/eslint/policy.toml` that named tracked JavaScript files run in a browser, worker or service worker, with a stated reason. The native static gate SHALL admit only those standard global sets, for exactly those files, and SHALL NOT read repository ESLint configuration or inline directives.

#### Scenario: A browser callback is declared

- **WHEN** `render.mjs` evaluates `() => window.innerWidth` in a page and declares the browser set with a reason
- **THEN** the static gate passes for that file, and the same code in an undeclared file still fails.

#### Scenario: A declaration is not admissible

- **WHEN** a declaration names the node set, omits its reason or names an untracked file
- **THEN** the static gate fails closed.

### Requirement: Native Python behavior runs on a declared interpreter

When a Python project selects no mise toolchain, the native behavior gate SHALL run its tests on an interpreter its `requires-python` admits: the runtime interpreter when the declaration admits it, otherwise an installed interpreter that uv selects from the project's declaration.

#### Scenario: A project pins an older interpreter

- **WHEN** a project declares `requires-python = "==3.12.*"` and the runtime interpreter is 3.14
- **THEN** the gate does not pin the runtime interpreter, and uv selects an installed 3.12 interpreter.

### Requirement: Ecosystem modules lock their manifests

A repository that tracks `pyproject.toml` SHALL lock it with `uv.lock` and SHALL declare its Python
lower bound as one `>=` clause of `requires-python` that names a version. A repository that declares
npm dependencies SHALL lock them with `package-lock.json`, and a repository whose `go.mod` requires
modules SHALL track `go.sum`. Tool and runtime versions remain repository-owned under the version
policy.

#### Scenario: A Python manifest is unlocked

- **WHEN** a repository tracks `pyproject.toml` without `uv.lock`
- **THEN** the paradigm reports an unlocked Python module.

#### Scenario: A manifest without dependencies

- **WHEN** a repository's `package.json` declares only scripts, or its `go.mod` requires no modules
- **THEN** no lock is required for that module.

#### Scenario: A repository declares its own Python version

- **WHEN** a repository's `pyproject.toml` declares `requires-python = ">=3.14"` and its Ruff
  carrier declares `target-version = "py314"`
- **THEN** the paradigm reports no gap for either.

### Requirement: One locked toolchain owner exposes the common verbs

A repository SHALL select its toolchain through one locked owner: `.config/mise/` with locked
resolution when it needs tools beyond its package manager, otherwise its package manager and
lockfile. That owner SHALL expose `bootstrap`, `fix` and `check` as tasks. A mise configuration that
selects no tool needs no lock, since mise writes none for it.

#### Scenario: Toolchain configuration sits at the root

- **WHEN** a repository tracks a root `mise.toml`
- **THEN** the paradigm reports its canonical path `.config/mise/config.toml`.

#### Scenario: A verb is missing

- **WHEN** the toolchain owner exposes no `fix` task
- **THEN** the paradigm reports a missing common verb.

#### Scenario: A configuration selects no tool

- **WHEN** `.config/mise/config.toml` sets `locked = true` and declares the three verbs but selects
  no tool, through `[tools]`, idiomatic version files or `.tool-versions`
- **THEN** the paradigm requires no `.config/mise/mise.lock`
- **AND** a configuration that selects a tool still requires the tracked lock.

### Requirement: Repository orchestration is native

Repository-owned orchestration, including the common verbs, gates, CI steps and release steps, SHALL
run through native tool commands or tasks of the toolchain owner, so that the same invocation works
on every platform the repository supports. Each CI step SHALL invoke one such command unless a
complete, current retention record names it as official installer or operating-system glue by exact
text, owner, reason, platforms and evidence; review judges the evidence.

#### Scenario: A gate runs through a repository script

- **WHEN** a repository gate or CI step runs `tools/ci/run-secrets-scan.sh`
- **THEN** the paradigm reports repository-owned shell orchestration, with a native command or
  toolchain-owner task as the canonical repair.

#### Scenario: A CI step embeds a shell program

- **WHEN** a CI step contains a shell conditional or loop
- **THEN** the paradigm reports inline shell orchestration.

#### Scenario: Necessary glue is retained with a complete record

- **WHEN** the retention record names a CI step's Forge file, job and the digest of its exact text,
  with a catalogued class, owner, reason, platforms and evidence
- **THEN** the step conforms, whatever YAML quoting or block style carries that text.

#### Scenario: Retained glue changes

- **WHEN** the text of a recorded step changes, or a job that the record lists no longer carries it
- **THEN** the paradigm reports the step as inline shell and the record as stale.

#### Scenario: A record is incomplete

- **WHEN** a record lacks its evidence or names an uncatalogued class
- **THEN** the paradigm reports the record and admits no step through it.

#### Scenario: A gate cannot be retained

- **WHEN** a gate hands a shell program to an interpreter
- **THEN** the paradigm reports inline shell orchestration, whatever the retention record lists.

#### Scenario: A record names a platform that left the catalogue

- **WHEN** an otherwise complete record names a platform that the paradigm lists as leaving
- **THEN** the record still admits its step
- **AND** the paradigm reports `repository_paradigm_retained_step_platform` for the entry, with the
  removal of that platform as its repair, among the gaps that do not block.

### Requirement: Tracked scripts are official generator output

A tracked shell or PowerShell script SHALL exist only as the output of an official generator that the packaged tool catalog names, with its generator version and output digest recorded for `check` to verify. Any other script class SHALL require an ETHOS Change that records its owner, necessity, scope and target-platform evidence.

#### Scenario: Official generator output is tracked

- **WHEN** a repository tracks the output of `mise generate bootstrap` with its recorded generator version and digest
- **THEN** it conforms.

#### Scenario: A hand-written script is tracked

- **WHEN** a repository tracks a hand-written `build.sh` that no catalogued generator produces
- **THEN** the paradigm reports an unadmitted script.

### Requirement: CI for several Forges is one model

A repository that runs CI on more than one Forge SHALL define its pipelines once as a CUE model under `.config/ci/` and generate each Forge file from that model. `check` SHALL fail when a generated Forge file differs from the model.

#### Scenario: Two Forge files are maintained by hand

- **WHEN** a repository tracks `.gitlab-ci.yml` and `.github/workflows/` without a model under `.config/ci/`
- **THEN** the paradigm reports an unmodeled multi-Forge pipeline.

#### Scenario: One Forge needs no model

- **WHEN** a repository runs CI only on GitLab
- **THEN** no pipeline model is required.

### Requirement: Repository-authored names use lowercase kebab-case

Repository-authored file and directory names SHALL use lowercase kebab-case, unless an ecosystem
or tool fixes the name: module files of a language whose toolchain fixes module names, their
directories, entry documents and tool-required basenames. A name that a tracked manifest evidences
for a declared identifier source SHALL be admitted and reported; a source without evidence SHALL
be a gap. A leading `.` or `_` and dotted suffixes separate no words; immutable record roots keep
their names.

#### Scenario: A rule file uses snake_case

- **WHEN** a repository tracks `rules/module_layout.md`
- **THEN** the paradigm reports a non-standard name with its kebab-case form.

#### Scenario: An ecosystem or tool fixes the name

- **WHEN** a repository tracks `src/sample_package/module_name.py`,
  `crates/channel_solver/src/flow_graph.rs`, `.github/PULL_REQUEST_TEMPLATE.md` and
  `docs/_meta/taxonomy.toml`
- **THEN** no name is reported.

#### Scenario: A new snake_case file is requested

- **WHEN** a Work Lane requests prewrite admission for a new `rules/module_layout.md`
- **THEN** admission refuses the path and names `rules/module-layout.md`.

#### Scenario: A directory repeats a declared identifier

- **WHEN** a profile declares an identifier source with `manifests = "**/product.toml"` and
  `keys = ["product.id"]`, and a tracked `resources/Daily_Close/product.toml` declares
  `id = "Daily_Close"` under `[product]`
- **THEN** the paradigm reports no name gap for `resources/Daily_Close`
- **AND** its report lists that directory under `name_admissions` with
  `resources/Daily_Close/product.toml`.

#### Scenario: A file stem repeats a declared identifier

- **WHEN** a tracked `resources/catalog.toml` matches a declared source whose key
  `products.*.query_name` holds `used_sql`, and the repository tracks
  `resources/sql/used_sql.mysql.sql`
- **THEN** no name is reported for the file
- **AND** prewrite admits a new `resources/sql/used_sql.mssql.sql`.

#### Scenario: A value is read as its source declares

- **WHEN** one source reads `namespace = "core.a_index"` with `values = "dotted"` and another reads
  `mssql = "Shared_Sql/pre_start.mssql.sql"` with `values = "path"`
- **THEN** the names `a_index`, `Shared_Sql` and `pre_start.mssql.sql` are admitted
- **AND** with the default `values = "whole"` none of them is.

#### Scenario: An array of strings holds several identifiers

- **WHEN** a matched manifest declares `spare_queries = ["spare_sql", "probe_sql"]` under a
  declared key that is read whole
- **THEN** `resources/sql/spare_sql.mysql.sql` and `resources/sql/probe_sql.sql` are admitted, each
  by its stem.

#### Scenario: A name outside the declared identifiers is still refused

- **WHEN** the same repository tracks `resources/sql/unused_sql.mysql.sql` and no matched manifest
  names `unused_sql`
- **THEN** the paradigm reports the name with its kebab-case form.

#### Scenario: A declaration without evidence admits nothing

- **WHEN** a declared key is carried by no matched manifest, a declared glob matches no tracked
  file, or a matched manifest does not parse
- **THEN** the paradigm reports `repository_paradigm_identifier_source` with the declared key or
  the unparsable manifest
- **AND** every name that the source would evidence stays reported.

### Requirement: Language tags and received names keep their form

A dot-separated name segment MAY be a BCP 47 language tag in its canonical case. A path that the repository's Git attributes mark `linguist-vendored` or `linguist-generated` is received rather than authored and SHALL keep its name, and so SHALL a directory that holds only such paths. The repair for a name outside kebab-case SHALL name both ways out: renaming it to its kebab-case form, and marking it received when a third party or a generator authored it.

#### Scenario: A localized carrier names its language

- **WHEN** a repository tracks `media/captions.zh-CN.vtt` and `media/transcript.zh-Hans-CN.md`
- **THEN** no name is reported
- **AND** `media/captions.ZH-CN.vtt` is reported, because its language subtag is not lowercase.

#### Scenario: A vendored font keeps its upstream name

- **WHEN** the repository's `.gitattributes` marks `assets/fonts/**` as `linguist-vendored` and the repository tracks `assets/fonts/NotoSansCJKsc-Bold.otf`
- **THEN** no name is reported, and prewrite admits a new file there under its upstream name
- **AND** without that attribute the same name is reported, with a repair that names its kebab-case form and the `linguist-vendored` or `linguist-generated` marking.

### Requirement: Paradigm conformance is a blocking verdict

The repository audit SHALL report every paradigm gap with its carrier, obligation and repair. The
paradigm SHALL declare the obligations that report and do not block; their gaps SHALL be listed
apart from the required gaps and SHALL NOT change the verdict or the next action. While any other
gap remains, prove, land and publish SHALL be blocked. Prewrite admission SHALL refuse a write that
would create a path the paradigm rejects, and SHALL admit the deletion of a tracked one.

#### Scenario: A repository conforms

- **WHEN** a governed repository has no paradigm gap
- **THEN** the audit reports a passing paradigm report and does not block.

#### Scenario: A non-conforming path is requested

- **WHEN** a Work Lane requests prewrite admission for a new root `pytest.ini`
- **THEN** admission refuses the path and names `.config/checks/pytest/pytest.toml`.

#### Scenario: A tracked non-conforming carrier is retired

- **WHEN** a Work Lane requests prewrite admission for a tracked root `pytest.ini` that it has
  deleted from the worktree, staged or not
- **THEN** admission reports no paradigm gap for the path.

#### Scenario: Only a reporting obligation has gaps

- **WHEN** a governed repository's only paradigm gaps belong to an obligation that the paradigm
  declares as reporting
- **THEN** the paradigm report passes, lists each gap with its repair under its reported gaps and
  names no required gap
- **AND** prove, land and publish are not blocked by them.

### Requirement: Deterministic paradigm gaps carry a native repair

ETHOS SHALL derive a repair for every paradigm gap whose fix follows from the gap's obligation and the carrier's current text alone, and SHALL apply it only inside a Work Lane after exact-path prewrite admission. Each new obligation SHALL ship with its repair or SHALL declare its gaps report-only. A gap that needs judgment, such as a Python file over the size ceiling, a changelog, a version source or a decision record rename, SHALL stay report-only. Repeating a repair SHALL change nothing.

#### Scenario: A repair is previewed

- **WHEN** a repository lacks `.editorconfig` and wraps a document's front matter in `<!--` and `-->`
- **THEN** the repair preview names both carriers and their repaired text, and writes nothing.

#### Scenario: A repair is applied in a Work Lane

- **WHEN** the repair is applied in a Work Lane whose prewrite admits every repaired path
- **THEN** each carrier holds its repaired text and the paradigm report no longer names those gaps.

#### Scenario: Prewrite refuses a repaired path

- **WHEN** the repair is applied where prewrite admission refuses a repaired path
- **THEN** the repair writes nothing and reports the admission gaps.

#### Scenario: A repair is repeated

- **WHEN** the repair is applied a second time to the repaired tree
- **THEN** it plans no edit.

#### Scenario: A gap needs judgment

- **WHEN** a tracked Python file exceeds the size ceiling
- **THEN** the repair reports the gap with its canonical repair and plans no edit for it.

#### Scenario: A remote follows a peer rename

- **WHEN** the `gitlab` peer declares `git_remote = "origin"`
- **THEN** the repair sets `git_remote = "gitlab"` and names `git remote rename origin gitlab` as the next action without running it.

#### Scenario: A restated paradigm value is deleted

- **WHEN** a workspace binding declares a standard branch-role name at the name the paradigm fixes, or a commit subject pattern equal to the shared grammar
- **THEN** the repair deletes that field and keeps every comment and other key, while a legacy role name or a repository's own grammar stays report-only.

### Requirement: A license grant is declared

A governed repository that tracks a root `LICENSE` SHALL keep it non-empty and SHALL declare its
license as one SPDX expression of SPDX License List or `LicenseRef-` identifiers: the `license` of
`[project]` in the root `pyproject.toml`, else of the root `package.json`, else `license` under
`[release]` in `.ethos/release.toml`, which SHALL NOT declare one beside a manifest. The
declaration SHALL be the reporting obligation `license-declaration`. The paradigm SHALL NOT judge
the text.

#### Scenario: A grant departs from its license

- **WHEN** a repository's `LICENSE` edits or retitles the MIT text, or keeps the template
  placeholder instead of a copyright holder, and its `pyproject.toml` declares `license = "MIT"`
- **THEN** no license gap is reported.

#### Scenario: A grant is not declared

- **WHEN** a repository tracks the standard MIT text and neither a root manifest nor
  `.ethos/release.toml` declares a license
- **THEN** the paradigm reports `repository_paradigm_license_declaration:LICENSE` among its
  reported gaps and not among its required gaps, and its repair names `license` in `[project]` of
  `pyproject.toml`, `license` in `package.json` and `license` under `[release]` in
  `.ethos/release.toml`.

#### Scenario: A declaration is not an SPDX expression

- **WHEN** a repository tracks `LICENSE` and `.ethos/release.toml` declares
  `license = "MIT License"` under `[release]`, or its `pyproject.toml` declares
  `license = { text = "MIT" }`
- **THEN** the paradigm reports the declaration among its reported gaps.

#### Scenario: The release binding restates a manifest's license

- **WHEN** a repository's `pyproject.toml` declares `license = "MIT"` and `.ethos/release.toml` also
  declares `license` under `[release]`
- **THEN** the paradigm reports the key in `.ethos/release.toml` among its reported gaps for
  deletion, whatever value it holds.

#### Scenario: A grant is empty

- **WHEN** a repository tracks an empty `LICENSE` and its `pyproject.toml` declares
  `license = "MIT"`
- **THEN** the paradigm reports the grant among its required gaps.

#### Scenario: A license outside the SPDX list is declared

- **WHEN** a repository's `LICENSE` holds its own proprietary terms and its `pyproject.toml`
  declares `LicenseRef-Proprietary`
- **THEN** the grant conforms, and a `package.json` that declares `MIT` is reported.

### Requirement: A license grant is linked and consistently declared

A repository that tracks a root `LICENSE` SHALL link it from its `README.md`. Every root
`pyproject.toml`, `package.json` or `package-lock.json` that states a license SHALL state the
declared expression; npm's `SEE LICENSE IN LICENSE` agrees with any declaration without being one,
and `package-lock.json` never gives the declaration. These checks SHALL apply whether or not the
repository has a package manifest.

#### Scenario: Metadata names another license

- **WHEN** a repository's `pyproject.toml` declares `MIT` and its `package.json` declares
  `Apache-2.0`
- **THEN** the paradigm reports `package.json`, while a `package-lock.json` that states `MIT`
  conforms.

#### Scenario: A grant stands without a package

- **WHEN** a documentation repository tracks the CC BY 4.0 legal code, declares
  `license = "CC-BY-4.0"` under `[release]` in `.ethos/release.toml`, has no package manifest
  and its `README.md` links `LICENSE`
- **THEN** no license gap is reported
- **AND** removing the link reports the public entry.

### Requirement: Link observation distinguishes authored candidates from committed proof

Shared host link observation SHALL check current authored Markdown, including tracked edits and nonignored new files, without changing source, index or HEAD. The shared source owner SHALL preserve bounded regular reads, internal alias safety, ownership exclusions and freshness. Committed proof and provenance SHALL keep exact committed membership and bytes; candidate results SHALL NOT claim committed source-tree coverage.

#### Scenario: Pending authored Markdown has a local link

- **WHEN** a tracked edit or nonignored new Markdown file links to a present candidate member or a missing target
- **THEN** ordinary host observation checks that input and reports its actual link outcome
- **AND** exact-HEAD execution refuses the dirty source instead of issuing proof.

#### Scenario: Candidate inputs change during native execution

- **WHEN** observed source bytes, aliases, input membership or HEAD change while the checker runs
- **THEN** the observation is unproved rather than a passing check of the final input
- **AND** ignored incidental files never qualify as candidate delivery targets.

### Requirement: Authored text is valid text

Authored text SHALL be complete UTF-8 without NUL. One shared judgement SHALL validate the complete authored-text selection before formatter narrowing. Source-format, Markdown lint and prose SHALL use it; the format fix SHALL refuse malformed bytes without writing. Native checkout attributes SHALL NOT decide text validity. Binary, generated-projection, dependency and archived evidence bytes SHALL retain their existing verification owner.

#### Scenario: Authored Markdown holds a NUL byte

- **WHEN** an authored Markdown file contains a NUL byte, including after Git's initial binary-detection window
- **THEN** source-format, Markdown lint and prose each report `authored_text_binary` for that file, and `lane format --apply` refuses without writing.

#### Scenario: An authored carrier has malformed UTF-8

- **WHEN** a declared plain-text, INI, vocabulary or canonical extensionless carrier contains malformed UTF-8
- **THEN** source-format reports `authored_text_encoding` with its path before preparing any formatter postimage, and the format fix leaves all source bytes and the index unchanged.

#### Scenario: A valid document is marked -text

- **WHEN** `.gitattributes` marks a valid UTF-8 Markdown document `-text`
- **THEN** none of the three checks reports it as binary, and it passes.

#### Scenario: Non-authored bytes retain their owner

- **WHEN** binary, generated-projection, dependency or archived evidence bytes are present
- **THEN** their existing owner controls verification and the authored-text judgement does not reinterpret or rewrite them.

### Requirement: Text formatting uses the shipped common formatters

Markdown and YAML SHALL be formatted by Prettier, TOML by Taplo and Python by Ruff through the
repository's `fix` and `check` verbs. ETHOS SHALL ship their common settings; a repository's own
configuration under `.config/checks/` SHALL be optional and SHALL keep those settings. Blank lines
SHALL be what the formatters write, except where the Markdown list rule decides them.

#### Scenario: No local formatter configuration

- **WHEN** a repository tracks Markdown, TOML and Python and keeps no Prettier, Taplo or Ruff
  configuration in the configuration plane
- **THEN** the paradigm reports no formatter gap and the formatters run on the shipped settings

#### Scenario: Blank lines pad a document

- **WHEN** a Markdown document separates two paragraphs with two blank lines
- **THEN** the `check` verb fails, and `fix` leaves one blank line.

#### Scenario: The formatter keeps a loose list

- **WHEN** a Markdown list separates its one-paragraph items with blank lines
- **THEN** Prettier alone keeps the lines, and the Markdown list rule refuses the list and removes
  them.

#### Scenario: A formatter setting differs

- **WHEN** a repository's Prettier configuration sets `proseWrap` to `always`
- **THEN** the paradigm reports the carrier and the common setting it must declare.

#### Scenario: Only archived files use a carrier class

- **WHEN** a repository's only Python files sit under its immutable OpenSpec archive and it keeps a
  Ruff configuration that differs from the common settings
- **THEN** the paradigm reports no Ruff setting gap.

### Requirement: Released products grant a license

A repository that tags releases SHALL keep its license grant in a root `LICENSE`, beside `VERSION`
and `CHANGELOG.md`. A repository that tags no release MAY omit it.

#### Scenario: A releasing repository has no license grant

- **WHEN** the release binding declares release tags and the repository tracks no root `LICENSE`
- **THEN** the paradigm reports the missing license grant

#### Scenario: A repository that never releases has no license grant

- **WHEN** a governed repository declares no release tags and tracks no root `LICENSE`
- **THEN** the paradigm reports no license gap

### Requirement: Tunable values are declared parameters

Every value ETHOS applies that a repository may change SHALL be declared once in the paradigm with
its default, unit and bound. A binding MAY declare its own value in `rules.toml`
`[paradigm.<group>]`: a lower value applies, and a higher one within the bound with a reason in
`[paradigm.<group>.reasons]`; a floor row applies only higher values, without a reason. Any other
declaration SHALL be a gap that leaves the default in force. Product code SHALL read each value
through the declaration.

#### Scenario: A repository needs a longer gate budget

- **WHEN** a binding declares `timeout.gate_seconds = 1200` with a reason
- **THEN** each of the repository's gates without its own timeout runs under 1,200 seconds
- **AND** its proofs list that value with the reason.

#### Scenario: A higher value has no reason or exceeds the bound

- **WHEN** a binding declares a higher `timeout` value without a reason, or one beyond its bound
- **THEN** the paradigm reports the declaration and the default stays in force.

#### Scenario: A lower value

- **WHEN** a binding declares a lower `timeout.git_seconds`
- **THEN** it applies without a reason.

#### Scenario: Product code restates a timeout

- **WHEN** product code binds a numeric literal to a wait, as a timeout argument or a duration
  constant
- **THEN** ETHOS's architecture check reports the file and line.

#### Scenario: A retention floor

- **WHEN** a binding declares a higher `retention.record_seconds` without a reason, or a lower one
- **THEN** the higher value applies, and the lower one is a gap that leaves the default in force

#### Scenario: A floor row starts at 0

- **WHEN** the paradigm declares a parameter row with a default of 0
- **THEN** a floor row reads 0 as no floor, and any other row's declaration is refused, since every
  other default is positive

#### Scenario: ETHOS's own release waits for nothing by default

- **WHEN** a binding declares no `supply.ethos_release_age_seconds`
- **THEN** the value resolves to 0, and `ethos lane repair-paradigm` shows it.

### Requirement: Declared names and carrier paths have one source

The paradigm SHALL be the one source of the branch role names, the binding root and files, the
version source and the changelog. Product code SHALL build each from the declaration, and an
architecture check SHALL report any other string constant in `src/` or `tools/`, docstrings aside,
that contains a binding carrier path or file name or equals the version source, the changelog or a
multi-segment branch role value.

#### Scenario: Product code restates a binding carrier

- **WHEN** a product module passes `.ethos/release.toml` as a string constant
- **THEN** the architecture check reports the file and line.

#### Scenario: A gap code names a binding carrier

- **WHEN** a gap code names `.ethos/profile.toml`
- **THEN** its value is built from the declaration and is unchanged.

#### Scenario: A branch role is read without arguments

- **WHEN** a branch role policy is built without arguments
- **THEN** it carries the names that the paradigm's `[branch]` table declares.

### Requirement: Tracked content and commit and tag messages carry no private-class network address

The paradigm SHALL declare one pattern of private-class network addresses: RFC 1918 and RFC 4193
literals, and names under `.local`, `.internal`, `.lan` or `.home.arpa` in host position. Commit and
tag admission SHALL refuse a message that matches it, and ETHOS's content scans SHALL refuse a match
in tracked or staged content. No scan SHALL read history, and no gap SHALL repeat the address.

#### Scenario: A commit message names a private forge

- **WHEN** a commit message body carries a remote URL whose host is an RFC 1918 address with a port
- **THEN** commit admission refuses the commit with `commit_message_private_address`
- **AND** the gap does not repeat the address.

#### Scenario: Documentation forms and the public identity pass

- **WHEN** content or a message uses `192.0.2.1`, `2001:db8::1`, `example.invalid` or the public
  distribution identity `github.com/HengYangDS/<repo>`
- **THEN** the content scans and message admission pass.

#### Scenario: A merge message names only a project path

- **WHEN** a merge message ends with `See merge request <group>/<project>!7` and names no host
- **THEN** commit admission accepts it, because the pattern judges address structure, not names.

#### Scenario: A tag message names a private host

- **WHEN** a signed tag's message names a host under `.internal` with a port
- **THEN** tag admission refuses the tag with `release_tag_message_private_address`.

#### Scenario: Only history holds an address

- **WHEN** a repository's history holds a private-class address and neither its tracked files nor
  its staged change do
- **THEN** both content scans pass.

#### Scenario: A code attribute shares a private suffix

- **WHEN** content names `threading.local` or `version.local` outside host position
- **THEN** the content scans pass.

#### Scenario: An immutable record is redacted

- **WHEN** a record replaces a private literal with a peer marker
  `<32 lowercase hex>.<32 lowercase hex>.private-peer.invalid`
- **THEN** the content scans pass.

#### Scenario: Loopback and link-local literals pass

- **WHEN** content or a message names a loopback or link-local literal, such as a port bound to the
  loopback interface
- **THEN** the content scans and message admission pass, because such a literal discloses no peer

### Requirement: Retired publication fields are repaired, never ignored

The paradigm SHALL report `forge_repository`, `local_verification_command` and
`local_installation_command` in the publication declaration as retired. The report SHALL block
prove, land and publish, and SHALL NOT block `status`, `lane start`, prewrite,
`lane repair-paradigm` or commit. The repair SHALL derive from the carrier text alone, SHALL remove
the fields without echoing their values, and SHALL admit a declaration left without publication
fields as zero peers.

#### Scenario: A declaration still carries a retired field

- **WHEN** a repository's `release.toml` carries `forge_repository` or a local command field
- **THEN** the paradigm reports the retired field and names `ethos lane repair-paradigm --apply`
- **AND** `status` and prewrite still run

#### Scenario: The repair removes the fields without echoing values

- **WHEN** `lane repair-paradigm --apply` removes a retired `forge_repository`
- **THEN** its report names the field and the peer and never the value
- **AND** a second run changes nothing

### Requirement: The per-file code ceiling is admitted at commit time

`pre-commit` SHALL measure each staged authored regular file of a registered language on its index
blob with the same measure and the same resolved ceiling as the paradigm report, and SHALL refuse
the commit when a file exceeds the ceiling, naming the file, its effective lines and the ceiling, or
when its blob cannot be measured. The paradigm report SHALL keep its whole-tree check.

#### Scenario: A staged file exceeds the ceiling

- **WHEN** a commit stages a source file whose index blob exceeds the per-file code ceiling
- **THEN** `pre-commit` refuses with `pre_commit_code_size_exceeded:<path>:<lines>><ceiling>`

#### Scenario: Only the worktree copy exceeds the ceiling

- **WHEN** the worktree copy of a file exceeds the ceiling but its staged blob does not
- **THEN** `pre-commit` admits the commit

#### Scenario: A staged entry holds no source

- **WHEN** a commit stages a symlink or a gitlink whose path has a registered suffix
- **THEN** `pre-commit` measures no object for it

### Requirement: Peer identity markers are keyed, canonical and shared

ETHOS SHALL define one grammar for protected peer identity: the occurrence kinds `url`, `scp`,
`authority` and bare `host`; the marker `<hex32>.<hex32>.private-peer.invalid`, one HMAC-SHA-256 of
a NUL-joined pre-image of version, kind, host, port and path that never hashes scheme or userinfo;
and keyed replacement of project IDs and ports in named closed contexts. Every reader of markers and
every rebuild SHALL use its one left-to-right scan, which a rebuild record extends only as data.

#### Scenario: A URL becomes one marker

- **WHEN** a fed host with a port and a namespace path appears after `//` with userinfo
- **THEN** the host, port and whole leading segments become one marker
- **AND** the scheme, the userinfo and the rest of the line stay byte-identical

#### Scenario: An scp form keeps its colon

- **WHEN** a fed host appears as `git@<H1>:<F1>`
- **THEN** it becomes `git@<marker>:<marker>`, the path a standalone `path` marker
- **AND** the `scp` and `url` markers of the same parts differ

#### Scenario: A key that cannot key refuses

- **WHEN** the key is not 64 lowercase hex characters with at most one trailing newline, or is all
  zero
- **THEN** the reader refuses with `redaction_key_invalid` and nothing is written

#### Scenario: A number in a closed context is replaced

- **WHEN** a fed project ID or port appears in a closed context
- **THEN** it is replaced by a keyed number in its range that differs from the original, every other
  replacement and every fed value and is absent from the domain
- **AND** more than 4,096 probes refuses with `numeric_replacement_exhausted`

#### Scenario: A rebuild record adds data, not grammar

- **WHEN** a rebuild record declares typed spans and merge-request citations, and IDs whose contexts
  it names from the named context set
- **THEN** the shared grammar matches them as data
- **AND** the rebuild matches no occurrence through a grammar of its own, and the record declares no
  context frame

#### Scenario: Every reader uses the one scan

- **WHEN** the redaction verb, the push check, the keyless verifier or a rebuild reads a line
- **THEN** each uses the one left-to-right scan, which takes the longest declared entry of the
  applicable form at each position and never rescans its output
- **AND** each named context pattern matches what it matched before it was named

#### Scenario: A context an adopter needs joins the named set

- **WHEN** an adopter's ID occurs in a context that no named pattern matches
- **THEN** that context joins the named set as data with its own test, so every keyless reader and
  the push check match it

#### Scenario: An occurrence gives one result

- **WHEN** an occurrence matches one declared entry, or declared entries cross inside it
- **THEN** the occurrence gives exactly one result

#### Scenario: An encoded path is replaced

- **WHEN** a path that the record declares occurs percent-encoded
- **THEN** that occurrence is replaced as the declared path

#### Scenario: A merge-request citation is one span

- **WHEN** a commit message cites `<path>!<n>` and the record declares that citation
- **THEN** the citation, its `!<n>` included, is replaced as one span

#### Scenario: Digits inside a digest stay

- **WHEN** a declared ID's digits occur inside a hexadecimal digest, or outside every context that
  the record names for that ID
- **THEN** those digits stay unchanged

### Requirement: Marker edits in record roots reproduce what they replace

Commit validation SHALL judge, without a key, each changed line under an effective record root that
introduces a peer marker: the line SHALL pair one to one with a removed line of the same hunk whose
literal pieces it keeps in order, each marker over one admitted span and each closed-context number
over a digit run that differs only by a number in its range. A marker line without a pair, a
malformed marker and a marker equal to the plain or empty-key digest of its pre-image SHALL refuse.

#### Scenario: A redaction pairs

- **WHEN** a commit replaces the peer identity in a record line with markers and keyed numbers
- **THEN** commit validation admits it

#### Scenario: A marker line has nothing to pair

- **WHEN** a commit adds a marker line in a new file, or changes the words around a marker
- **THEN** commit validation refuses with `record_marker_unpaired`

#### Scenario: A marker is not keyed or not well formed

- **WHEN** a marker equals the plain SHA-256 or the empty-key HMAC of its pre-image, or a run of
  hexadecimal labels ends like a marker but is none
- **THEN** commit validation refuses with `record_marker_unkeyed` or `record_marker_malformed`

#### Scenario: No profile of the range reads

- **WHEN** neither the incumbent baseline's profile nor the proposed head's can be read
- **THEN** commit validation refuses with `record_roots_unread`

#### Scenario: A record describes the marker

- **WHEN** a record names the marker's form by placeholder labels, or names its suffix alone
- **THEN** commit validation admits the line

#### Scenario: A marker over an encoded path or a citation pairs

- **WHEN** a commit replaces a percent-encoded path, or a `<path>!<n>` citation, in a record line
  with a marker
- **THEN** commit validation pairs that marker with the removed line and admits the line

### Requirement: The rules binding declares only the tables its readers consult

`rules.toml` SHALL declare only `[paradigm]`, `[profiles]` and `[[rule]]`, apart from an
`[artifacts]` table that retires into the profile's `record_roots` and a `[quality]` table whose
`code_size` becomes a `[paradigm.size]` value. The paradigm SHALL report every other top-level key
as `rules-binding`, and the repair SHALL delete such a table, or the binding once it declares
nothing, and SHALL leave a bare value reported.

#### Scenario: A rules binding declares a table no reader consults

- **WHEN** `.ethos/rules.toml` declares `[formats]` or `[gates]`
- **THEN** the paradigm reports the table and the repair deletes it
- **AND** a rules binding left with no table is deleted

#### Scenario: A rules table with its own move is kept

- **WHEN** `.ethos/rules.toml` declares `[artifacts]`, or a `[quality]` table that holds
  `code_size`, alone or beside another key
- **THEN** the paradigm reports neither as `rules-binding`, and the repair deletes neither

#### Scenario: A bare value stays reported

- **WHEN** `.ethos/rules.toml` declares a top-level key that is not a table, such as
  `formats = "TOML"`
- **THEN** the paradigm reports it as `rules-binding` and the repair leaves it

### Requirement: The release table declares only what its readers consult

The release binding's `[release]` table SHALL declare only the keys that a reader consults,
whether or not the binding protects release tags: `mirror`, `upgrade_from`, the releases that a
release upgrades from, and `rehearsal`, the peer that rehearses its releases. The paradigm SHALL
report every other key as `release-binding`, and the repair SHALL delete such a key when it sits
on a line of its own, and the table once it declares nothing.

#### Scenario: A release table restates the version source

- **WHEN** `.ethos/release.toml` declares `[release]` with `version_source`, `tag_pattern` and
  `mirror`, and no protected release tags
- **THEN** the paradigm reports `version_source` and `tag_pattern`, and the repair deletes them and
  keeps `mirror`
- **AND** a `[release]` table left with no key is removed with the comments above it

#### Scenario: A multi-line value beside the mirror stays reported

- **WHEN** an unread `[release]` key holds a value that spans several lines beside `mirror`
- **THEN** the paradigm reports the key and the repair leaves it

#### Scenario: A release table records what the release upgrades from

- **WHEN** `.ethos/release.toml` declares `[release.upgrade_from]` and an unread key in `[release]`
- **THEN** the paradigm reports the unread key alone
- **AND** the repair deletes that key and keeps the recorded releases

### Requirement: A verified retained original is not an authored document

An original that the docs registry verifies against the declared retained origins is not an
authored document: the front-matter, decision-record-name, authored-name and formatter rules
SHALL NOT apply to it, and the repair SHALL plan no edit of it. An original whose observation has a
gap, differs from its declaration or is missing SHALL keep every one of those rules.

#### Scenario: A verified original

- **WHEN** the native observer verifies a declared original's bytes and mode
- **THEN** the paradigm reports no front-matter, decision-record, authored-name or formatter gap
  for it, and `ethos lane repair-paradigm` plans no edit of it

#### Scenario: An original that does not verify

- **WHEN** a declared original's bytes changed, its mode does not verify, its origin commit does not
  exist, the taxonomy is malformed, or the original is declared without an observation
- **THEN** the paradigm judges it as an authored document

#### Scenario: An authored document

- **WHEN** a tracked document under the docs root is no declared original and has no front matter
- **THEN** the paradigm reports its front-matter gap

### Requirement: Governed repositories keep a version identity

Every governed repository SHALL keep `VERSION` as its only version source and `CHANGELOG.md` in
the Keep a Changelog form that ETHOS declares, with an `[Unreleased]` section and bracketed version
headings. A root `package.json` `version` or `pyproject.toml` `project.version` equal to `VERSION`
SHALL count as its projection. No repair SHALL choose a version; the license grant SHALL stay a
duty of released repositories.

#### Scenario: A second version source exists

- **WHEN** a governed repository keeps a literal version in `package.json` that differs from
  `VERSION`
- **THEN** the paradigm reports two version sources.

#### Scenario: The Python manifest projects VERSION

- **WHEN** a governed repository's `pyproject.toml` declares the `project.version` that `VERSION`
  holds
- **THEN** the paradigm reports no version-source gap
- **AND** a different literal version reports two version sources.

#### Scenario: The npm manifest projects VERSION

- **WHEN** a governed repository's root `package.json` declares the version that `VERSION` holds
- **THEN** the paradigm reports no version-source gap
- **AND** the same manifest without `VERSION` reports the missing source once, naming its version.

#### Scenario: An absent changelog is repaired with the blueprint

- **WHEN** a governed repository tracks no `CHANGELOG.md`
- **THEN** the paradigm's repair seeds the blueprint: title, the declared sentence and an
  `[Unreleased]` section
- **AND** the repaired repository reports no preamble gap

#### Scenario: A version heading is unbracketed

- **WHEN** `CHANGELOG.md` contains `## 1.2.0 - 2026-10-14`
- **THEN** the paradigm reports a non-standard version heading.

#### Scenario: An untagged repository has no version

- **WHEN** a governed repository declares no release tags and tracks no `VERSION`
- **THEN** the paradigm reports the missing version source
- **AND** it reports no license gap for a missing `LICENSE`

### Requirement: Released products tag their version

A repository that publishes releases SHALL protect release tags as `v` followed by a Semantic
Versioning version, and each tag SHALL name the `VERSION` that its version identity keeps.

#### Scenario: A release tag pattern differs

- **WHEN** the release binding protects tags other than `v*`
- **THEN** the paradigm reports the release tag pattern

### Requirement: Markdown list items have one blank-line rule

Inside a Markdown list item, a paragraph that follows another block, and a block that follows a
non-paragraph block, SHALL be preceded by one blank line; a block that follows its introducing
paragraph SHALL follow it directly. An item holding such a separator SHALL be followed by one blank
line; any other item SHALL be followed directly by the next. The Markdown fix, check, gate and
`pre-commit` SHALL apply this rule to every authored Markdown file.

#### Scenario: A stray blank line follows a one-paragraph item

- **WHEN** a Markdown list separates its one-paragraph items with blank lines
- **THEN** `check` and the Markdown gate fail with the file and line, `fix` removes the lines, and a
  second `fix` changes nothing.

#### Scenario: A blank line separates a paragraph from the block it introduces

- **WHEN** a list item's paragraph is followed by a blank line and then a nested list or code block
- **THEN** `check` fails, and `fix` joins the block to its paragraph.

#### Scenario: An item holds two paragraphs

- **WHEN** a list item holds two paragraphs and the next item follows it directly
- **THEN** `fix` writes one blank line after the item, and `check` then passes.

#### Scenario: A violation is staged

- **WHEN** a commit stages an authored Markdown file that breaks the list rule
- **THEN** `pre-commit` refuses with the file's path and the line of the first violation.

### Requirement: Text without a native formatter has one canonical layout

Authored text whose format owner is `repository-canonical-text` SHALL have no blank line at its
start or end, at most one blank line in a row and one final newline, with whitespace-only lines
empty; an empty file SHALL stay empty, and content lines SHALL keep their bytes. `lane format`, the
source-format gate and `pre-commit` SHALL apply this layout in every governed repository.

#### Scenario: A hygiene file holds a doubled blank line

- **WHEN** a tracked `.gitignore` separates two patterns with two blank lines
- **THEN** `ethos lane format --check` and the source-format gate fail, and `--apply` leaves one
  blank line.

#### Scenario: A canonical-text file ends without a newline

- **WHEN** `VERSION` holds its version with no final newline
- **THEN** the check fails, and the fix adds the newline.

#### Scenario: A violation is staged

- **WHEN** a commit stages a canonical-text file with a blank line at its start
- **THEN** `pre-commit` refuses with the file's path and the line that differs.

### Requirement: Python packages state their purpose

Every tracked `__init__.py` that a repository authors SHALL open with a docstring that names its
package's purpose; an empty marker or one without a docstring SHALL be a paradigm gap. The paradigm
report SHALL name each one. The obligation SHALL be a reporting obligation: its gaps SHALL NOT
block, and `pre-commit` SHALL admit a staged marker without a docstring.

#### Scenario: A package marker is empty

- **WHEN** a repository tracks an empty `src/app/__init__.py`
- **THEN** the paradigm reports `repository_paradigm_package_docstring:src/app/__init__.py` among
  its reported gaps and not among its required gaps.

#### Scenario: A package marker states its purpose

- **WHEN** `src/app/__init__.py` opens with `"""Application commands."""`
- **THEN** the paradigm reports no package gap.

#### Scenario: An empty marker is staged

- **WHEN** a commit stages an empty `__init__.py`
- **THEN** `pre-commit` admits it.

### Requirement: The paradigm routes a repairable gap to its repair

When `ethos lane repair-paradigm` would edit a carrier for any reported paradigm gap, the paradigm
report's next action, and so that of a proof, landing or publication refused only for paradigm
gaps, SHALL be the repair preview `ethos lane repair-paradigm --json`. Otherwise it SHALL be the
repair's first follow-up command, else the canonical repair of the first gap left to judgment, in
which a gap that blocks SHALL come before one that is only reported. Each gap SHALL keep its
canonical repair.

#### Scenario: A repairable gap names the repair preview

- **WHEN** the only paradigm gap is a missing `.editorconfig`
- **THEN** the paradigm report's next action is `ethos lane repair-paradigm --json`
- **AND** the gap keeps its canonical repair

#### Scenario: A gap that needs judgment names its own repair

- **WHEN** the only paradigm gap is an `__init__.py` without a docstring
- **THEN** the paradigm report's next action is that gap's canonical repair

#### Scenario: A gap that blocks leads one that is only reported

- **WHEN** `ethos lane repair-paradigm` finds a `pipeline-proof` gap, which is only reported, before
  an `inline-shell` gap, which blocks, and neither has a deterministic repair
- **THEN** its next action is the `inline-shell` gap's canonical repair, and that gap comes first
  under `report_only`

### Requirement: Received paths are not authored inputs

A path that a `.gitattributes` file which Git tracks or would add marks `linguist-vendored` or
`linguist-generated` is received and SHALL NOT be an authored input; no other attribute source
SHALL take a path out. `lane format`, in its check and apply forms, and the source-format,
Markdown, prose and configuration gates SHALL neither report nor rewrite it. A format request that
names one SHALL be refused with `source_format_other_owner`, as for any path with another owner.

#### Scenario: An upstream license sits in a vendored tree

- **WHEN** `.gitattributes` marks `vendor/**` `linguist-vendored`, and that tree holds an upstream
  `LICENSE` with a doubled blank line and a Markdown file with trailing spaces, beside an authored
  Markdown file that drifts
- **THEN** `ethos lane format --check` and the source-format gate report `source_format_drift` for
  the authored file only
- **AND** `--apply` rewrites the authored file and leaves the received bytes unchanged.

#### Scenario: A received path is named

- **WHEN** `ethos lane format vendor/font/LICENSE --check` names that license
- **THEN** it refuses with `source_format_other_owner:vendor/font/LICENSE`.

#### Scenario: Received files hold what authored ones may not

- **WHEN** a vendored tree holds a Markdown file with a doubled blank line and a misspelling, and a
  JSON file outside the formatter's layout
- **THEN** the Markdown, prose and configuration gates report nothing for them.

#### Scenario: A local line marks a committed document

- **WHEN** the `info/attributes` file of the Git directory marks a committed Markdown document
  `linguist-generated`, and no `.gitattributes` file that Git tracks or would add marks it
- **THEN** the prose gate reads the document and blocks on a misspelling in it, as it does without
  that line.

#### Scenario: A hidden attributes file marks a committed document

- **WHEN** a `.gitattributes` file beside a committed Markdown document marks it
  `linguist-generated`, and the Git directory's exclude file hides that attributes file
- **THEN** the prose gate reads the document and blocks on a misspelling in it, as it does without
  that file.

### Requirement: A new obligation enters as reporting

An obligation that a release ships for the first time SHALL be declared as reporting in that
release, and SHALL leave the declaration only in a later release that ships its repair. An
obligation shipped through 0.2.0-beta.10 and absent from the declaration is armed. The semantic
closure, which the audit reports beside its verdict, is the one other finding that does not
block, and it keeps its own carrier until rules have rows.

#### Scenario: A release ships an obligation for the first time

- **WHEN** a release adds an obligation that no earlier release reported
- **THEN** the paradigm declares it as reporting, and its gaps appear among the reported gaps.

#### Scenario: An obligation shipped earlier is absent from the declaration

- **WHEN** an obligation shipped through 0.2.0-beta.10 is not declared as reporting
- **THEN** its gaps are required and block.

### Requirement: The paradigm repair declares the ETHOS selection on request

With `--pin`, `ethos lane repair-paradigm` SHALL plan first, in the same admitted patch as its
other repairs, the bare entry of the release that runs it as the ETHOS selection in
`.config/mise/config.toml`: it replaces an older bare pin or the `http:ethos` table and adds a
first pin. It SHALL block a tree that selects a newer release. After an apply that wrote the
selection the next action SHALL be `mise --cd <root> lock`. Without `--pin` the command SHALL read
no selection.

#### Scenario: An older bare pin is moved

- **WHEN** the configuration holds the bare pin of an older release and a release runs the
  command with `--pin`
- **THEN** the preview shows the pin line of the invoking release and writes nothing
- **AND** the apply writes that line and `locked_verify_provenance = true`, keeps every other key
  and names `mise --cd <root> lock` as the next action

#### Scenario: The older table is replaced

- **WHEN** the configuration holds the `http:ethos` table of the same or an older release
- **THEN** the plan removes the table with its sub-tables and adds the release's bare entry
- **AND** every other key of the configuration keeps its value

#### Scenario: A tree without a selection gets its first pin

- **WHEN** the configuration holds no ETHOS entry, or the tree holds no Mise configuration
- **THEN** the plan adds the release's bare entry, creating the configuration where none exists
- **AND** a second preview plans no edit and names no step

#### Scenario: The move shares one admitted patch with another repair

- **WHEN** the plan also repairs the common OpenSpec rules of the repository
- **THEN** the apply asks one prewrite admission that names both carriers, and writes both

#### Scenario: The apply names the projection step after the relock

- **WHEN** the repository tracks a projection declaration and an apply wrote the selection
- **THEN** the result's actions name `mise --cd <root> lock` and then
  `ethos lane project --root <root> --json`
- **AND** ETHOS runs neither

#### Scenario: A repeated upgrade plans nothing

- **WHEN** the command runs again with `--pin` on the written configuration
- **THEN** it plans no edit and names no step

#### Scenario: A newer selection blocks the request

- **WHEN** the configuration selects a release newer than the invoking one, in either form
- **THEN** the preview and the apply block with `runtime_pin_ahead:<version>` and plan no edit of
  any carrier
- **AND** the next action is
  `mise --cd <root> exec --locked -- ethos lane repair-paradigm --pin --root <root> --json`
- **AND** the same tree's plan without `--pin` is what it was

#### Scenario: Another selection stays reported

- **WHEN** the configuration holds both forms or a pin with options
- **THEN** the result reports `runtime-pin` with its repair and plans no edit of the configuration

#### Scenario: The configuration cannot be read

- **WHEN** the configuration exists and cannot be read as UTF-8 text
- **THEN** the result reports `runtime-pin` with a repair that names the file, compares no
  release and plans no edit of the configuration

#### Scenario: A retained topic's rename continues to the request

- **WHEN** the command runs with `--pin` in a lane whose retained topic awaits its rename
- **THEN** the rename's result names `ethos lane repair-paradigm --pin --apply --json` as its
  next action until the rename is done
- **AND** the result of the applied rename names `ethos lane repair-paradigm --pin --json`
- **AND** a rename that stopped part way names the apply with `--pin` again

#### Scenario: A development build names no target

- **WHEN** a development build runs the command with `--pin` on an older bare pin
- **THEN** the result reports `runtime-pin` and plans no edit of the configuration

#### Scenario: The selection is read only on request

- **WHEN** the command runs without `--pin` on a conforming repository that holds no pin
- **THEN** the result is conforming and names no step

#### Scenario: Adoption's conflict names the move

- **WHEN** a release's adoption refuses a Mise configuration that holds an older bare pin or the
  `http:ethos` table of the same or an older release
- **THEN** the conflict's next action names
  `ethos lane repair-paradigm --pin --root <root> --json` and says that it runs in a Work Lane
- **AND** a conflict for a newer selection or a pin with options does not name it

### Requirement: Record roots have one definition

A repository's record set SHALL be its effective record roots: the paradigm's immutable roots
plus the profile's `record_roots`. Redaction, the marker verifier, the source budget and the
format repair SHALL read that set and no other. The paradigm SHALL declare its retained roots,
`docs/archive/` and `evidence/`, which with the immutable roots are never authored input and
which enter the record set only when a profile declares them. No product module SHALL restate a
retained root.

#### Scenario: A retained root is not a record root

- **WHEN** a repository tracks `evidence/decision.py` and declares no record root
- **THEN** no format selection, list rule or gate composition reads the file as authored input
- **AND** the source budget counts it as source.

#### Scenario: A declared root leaves the source budget

- **WHEN** a profile declares `record_roots = ["kept/"]` and tracks `kept/decision.py`
- **THEN** the source budget counts the file under `record_total`.

#### Scenario: The format policy still holds the retired key

- **WHEN** a format policy holds `immutable_record_roots`, whatever it names, or holds no such key
- **THEN** the source budget accepts the policy and the key decides no record.

#### Scenario: The profile is invalid

- **WHEN** the source budget measures a repository whose profile is invalid
- **THEN** it blocks with `repository_profile_invalid`.

### Requirement: The format repair keeps older declared records

A gate's verdict SHALL NOT depend on a base that one plane resolves and another does not: the
format gates and the format check SHALL judge every file under a declared record root. The format
apply SHALL NOT rewrite a declared record file that the merge base with the local accepted branch
holds unchanged, and without that base SHALL rewrite none; a named record SHALL be repaired.
Format reports SHALL name the base as `record_base`, `unresolved` without one, and the kept files
as `record_paths`.

#### Scenario: A gate judges an older record in every checkout

- **WHEN** a profile declares `docs/decisions/` and a record with trailing spaces and a loose list
  is unchanged since the accepted branch
- **THEN** the source-format gate and `ethos lane format --check` report `source_format_drift` for
  it, and the Markdown gate reports `markdown_list_spacing` for it
- **AND** they report the same in a checkout with a local accepted branch, in one that holds the
  accepted branch only as a tracking ref of `origin`, and in one that holds no such ref.

#### Scenario: The apply keeps an older record

- **WHEN** `ethos lane format --apply` runs in a Work Lane whose accepted branch holds that record
  unchanged, beside a new record and a changed one with the same faults
- **THEN** it rewrites the new and the changed record and leaves the older record's bytes
- **AND** its result names the older record under `record_paths`.

#### Scenario: The base does not resolve

- **WHEN** the checkout has no local accepted branch, or the base's tree cannot be read
- **THEN** `record_base` is `unresolved`, `record_paths` names every file under the declared root
  and the repair would rewrite none of them
- **AND** the format gates and the format check report the drift they report with a base.

#### Scenario: A record is named

- **WHEN** a format request names `docs/decisions/old.md`
- **THEN** the repair would rewrite it, `record_base` is empty and `record_paths` is empty.

#### Scenario: A record is staged

- **WHEN** a commit stages a Markdown file under a declared record root that breaks the list rule
- **THEN** `pre-commit` refuses with `pre_commit_markdown_spacing`
- **AND** a staged file under `docs/archive/` or `evidence/` is not read.

### Requirement: A format drift refusal names its ways out

When `ethos lane format --check` refuses with `source_format_drift`, its next action SHALL name
the apply, the naming of a path under `record_paths` that rewrites a kept record, and the two Git
attributes, `linguist-vendored` and `linguist-generated`, that mark a third-party or generated
path received. The gap registry SHALL hold that text as the repair of the code.

#### Scenario: An authored file drifts

- **WHEN** `ethos lane format --check` reports `source_format_drift:docs/new.md`
- **THEN** its next action names `ethos lane format --apply`, `record_paths` and both attributes
- **AND** a check that passes names no next action.

### Requirement: A refused record of predecessors is reported and kept

The paradigm SHALL report a record of predecessors that its reader refuses as `release-binding`,
and the repair SHALL leave it.

#### Scenario: A recorded release is misnamed or has another class

- **WHEN** `.ethos/release.toml` declares `upgrade_from` as something other than a table of exact
  releases, each with the class that release has
- **THEN** the paradigm reports `release.upgrade_from` as `release-binding`
- **AND** the repair plans no edit for it

### Requirement: An unrelated legacy role ref is never renamed

Git admission SHALL NOT rename a legacy role ref whose history carries no repository profile
and that the accepted head does not descend from; the refusal names the branch.

#### Scenario: A legacy role ref without shared history

- **WHEN** the committed table names `master` as the release branch, no commit in
  `master`'s history carries a profile, and the accepted head does not descend
  from `master`
- **THEN** closeout blocks with `legacy_role_rename_history_unshared:master`
- **AND** no ref moves.

### Requirement: A changelog preamble links no versioned format page

A governed changelog's preamble, the text before its first entry heading, SHALL carry the one
sentence ETHOS declares, naming Keep a Changelog and Semantic Versioning with unversioned links,
and SHALL link no versioned Keep a Changelog or Semantic Versioning page. Local sentences around it
SHALL remain allowed. Released entries SHALL stay as written; the rule judges the preamble alone.

#### Scenario: A preamble links a versioned page

- **WHEN** a governed changelog's preamble links a versioned Keep a Changelog or Semantic Versioning
  page
- **THEN** the paradigm reports the preamble gap
- **AND** its repair names the sentence ETHOS declares

#### Scenario: A preamble carries no sentence naming both conventions

- **WHEN** a governed changelog's preamble does not carry the declared sentence after whitespace
  normalization
- **THEN** the paradigm reports the preamble gap

#### Scenario: A compliant preamble keeps its local sentences

- **WHEN** a governed changelog's preamble carries the declared sentence and further sentences
  about that repository's own release rules
- **THEN** the paradigm reports no preamble gap

#### Scenario: A formed repository carries the blueprint

- **WHEN** `ethos adopt create` forms a repository under the product profile
- **THEN** the changelog it writes holds the declared sentence and an `[Unreleased]` section
- **AND** the formed repository reports no preamble gap

### Requirement: The agent entry opens with the declared operating contract

A governed repository's root `AGENTS.md` SHALL carry the one paragraph ETHOS declares in its
opening, after whitespace normalization. The opening follows a leading level-one title and ends at
the entry's first section heading; an entry with no heading opens at its first paragraph. The entry
SHALL keep its heading and local sections and SHALL remain the repository's only agent entry. An
absent `AGENTS.md` SHALL remain the missing-document obligation's.

#### Scenario: The opening lacks the declared paragraph

- **WHEN** a governed entry's opening does not carry the declared paragraph after whitespace
  normalization
- **THEN** the paradigm reports the `agents-entry` gap
- **AND** its repair names the paragraph ETHOS declares

#### Scenario: A compliant opening keeps its local sections

- **WHEN** a governed entry opens with the declared paragraph and continues with that repository's
  own sections
- **THEN** the paradigm reports no `agents-entry` gap

#### Scenario: The paragraph follows the first local section

- **WHEN** a governed entry carries the declared paragraph only after its first section heading
- **THEN** the paradigm reports the `agents-entry` gap

#### Scenario: A headingless entry adds text above the paragraph

- **WHEN** a governed entry has no heading and the declared paragraph follows other text, whether
  a paragraph, a list or a fence
- **THEN** the paradigm reports the `agents-entry` gap

#### Scenario: The paragraph is wrapped across lines

- **WHEN** a governed entry wraps the declared paragraph across several lines
- **THEN** the paradigm reports no `agents-entry` gap

### Requirement: A formed repository carries the declared paragraph

`ethos adopt create` SHALL write the entry document the paradigm declares, opening with the
declared paragraph.

#### Scenario: A formed repository carries the blueprint

- **WHEN** `ethos adopt create` forms a repository under the product profile
- **THEN** the entry document it writes opens with the declared paragraph
- **AND** the formed repository reports no `agents-entry` gap

### Requirement: The common rules state where they take effect

The common rules SHALL take effect through the native instructions command, which injects an
artifact's declared rules into the instructions it returns. ETHOS SHALL keep them consistent and
parseable: each artifact's declared rules SHALL begin with the paradigm's common rules and hold
text items only, and the native validator SHALL keep the structure legal. What ETHOS does not prove
SHALL be stated where the rules are declared: that an author loads the instructions, and that the
prose is good.

#### Scenario: The boundary is stated with the rules

- **WHEN** the paradigm contract's OpenSpec rules are read
- **THEN** they state that the native instructions command injects them, and that loading the
  instructions and the prose's quality are outside what ETHOS proves

#### Scenario: A declared rule set departs from the common rules

- **WHEN** an artifact's declared rules do not begin with the paradigm's common rules for it, or
  hold an item that is not text
- **THEN** the paradigm reports the `openspec-rules` gap for that artifact
- **AND** its repair names the common prefix and the text-only condition

### Requirement: A retained original's mode verifies by its write and execute bits

The docs registry SHALL accept a declared original's mode when it grants no write to group or
others, carries no setuid, setgid or sticky bit, and carries an execute bit exactly when the origin
commit records the file executable; the read bits and the owner's write bit SHALL NOT decide it.
Any other mode SHALL be refused with the same retained-origin gap as changed bytes.

#### Scenario: A checkout under a strict umask

- **WHEN** a declared original that its commit records as not executable has mode 600 or 644, or
  one that its commit records as executable has mode 700 or 755, and its bytes equal its commit's
- **THEN** the docs registry verifies it

#### Scenario: A mode that others can write

- **WHEN** a declared original has mode 664, 646 or 666
- **THEN** the docs registry reports the retained-origin gap

#### Scenario: A special bit

- **WHEN** a declared original carries a setuid, setgid or sticky bit, such as mode 4755 or 1644
- **THEN** the docs registry reports the retained-origin gap

#### Scenario: Execute bits that contradict the commit

- **WHEN** a declared original that its commit records as not executable has mode 755, or one that
  its commit records as executable has mode 644
- **THEN** the docs registry reports the retained-origin gap

### Requirement: The paradigm declares the documentation role homes and required documents

The paradigm's `[documents]` table SHALL declare the seven first-level documentation role homes of
every governed repository, the place of each role, the documents a repository is required to hold,
the design owner with the anchors it owns, the projections that link to it with their anchor, and
each reader role with the whole page that role reads. The audit, design-integrity and docs-health
checks SHALL read these from the declaration and SHALL hold no second list of them.

#### Scenario: A gate checks the required documents

- **WHEN** repository audit checks for the required documents
- **THEN** it reads the paths from the paradigm's `[documents]` declaration
- **AND** a required path that is absent is reported as missing, as before

#### Scenario: Design integrity checks the owner and its projections

- **WHEN** design integrity checks the design owner's anchors and the projections that link to it
- **THEN** the owner path, its anchors, the projection paths and the projection anchor come from the
  paradigm's `[documents]` declaration

#### Scenario: The agent guidance reads whole declared pages

- **WHEN** the product emits the governed repository context
- **THEN** each source row carries the declared role, its whole page's path and digest, and that
  page's nonblank-line count
- **AND** a heading renamed on the page changes no role's content

#### Scenario: A reader row is incomplete

- **WHEN** a declared reader row lacks a role or a path, or two rows share one role
- **THEN** the paradigm refuses to load

#### Scenario: The declared values reproduce the earlier constants

- **WHEN** the paradigm is loaded
- **THEN** its required documents, design owner, owner anchors, projections and projection anchor
  equal the values the gates held before this requirement
- **AND** each declared reader role names the whole page that role read by heading before this
  requirement
- **AND** no gate changes its verdict on any repository

#### Scenario: Role homes are declared and not yet enforced

- **WHEN** the paradigm is loaded
- **THEN** its role homes are `governance`, `architecture`, `reference`, `guides`, `decisions`,
  `research` and `plans`
- **AND** a first-level directory outside them is reported by no gate under this requirement

#### Scenario: Each role has one home or is attached

- **WHEN** the paradigm is loaded
- **THEN** `policy` has the home `governance`, `explanation` has `architecture`, `reference` has
  `reference`, `how-to` and `tutorial` have `guides`, `decision` has `decisions`, `research`,
  `findings` and `evidence` have `research`, and `plan` and `progress` have `plans`
- **AND** `index`, `template` and `history` are attached roles
- **AND** no gate reports a page whose directory differs from its role's home under this
  requirement

#### Scenario: A role is left without a place or given two

- **WHEN** a declared role is in neither `role_home` nor `attached_roles`, is in both, or is
  attached twice; a role that is not declared is given a home or attached; a home is not one of the
  seven role homes; or a role home holds no role
- **THEN** the paradigm refuses to load with `paradigm_role_place_invalid`

### Requirement: The paradigm declares the document metadata and the vocabulary

The paradigm's `[documents]` table SHALL declare the metadata fields a page carries, the states and
roles the docs gates accept, and the states the state model reserves. The docs registry, docs
health and the repository audit SHALL read them from the declaration. A repository's taxonomy SHALL
replace the declared states and extend the declared roles as before, and a reserved state SHALL
stay refused. The declaration SHALL keep `subject`, `role`, `state` and `relations`.

#### Scenario: A page lacks a declared field

- **WHEN** docs health checks a page that lacks a metadata field the paradigm declares
- **THEN** it reports the page as missing metadata
- **AND** the repository audit reports a required document without that field

#### Scenario: A taxonomy narrows the declared states

- **WHEN** a repository's taxonomy declares `[states].allowed`
- **THEN** only those states, less the reserved ones, are accepted as before

#### Scenario: A declared role needs no taxonomy row

- **WHEN** a page declares a role the paradigm lists
- **THEN** the registry accepts it without an extension row in the taxonomy

#### Scenario: A declaration that drops an interpreted field does not load

- **WHEN** the declared metadata fields omit `subject`, `role`, `state` or `relations`, or a
  reserved state is also a declared state
- **THEN** the paradigm refuses to load

### Requirement: The page state vocabulary is the lifecycle

The declared page states SHALL be the lifecycle `canonical` and `archived`. The `[documents]` table
SHALL name each state that departs with the lifecycle state its page takes on, the docs gates SHALL
admit them while a reporting obligation names every page that still uses one, and SHALL stop
admitting them when that obligation is armed and the rows are removed. A page's state SHALL
describe its lifecycle only.

#### Scenario: A page still uses a departing state

- **WHEN** a page declares a state the declaration names as departing
- **THEN** the docs gates still accept it and the paradigm report names the page with a repair that
  writes the lifecycle state its declared row names
- **AND** its visible `Status:` paragraph follows in the same repair
- **AND** no gate's verdict changes while the obligation is reported

#### Scenario: A departing state names the state it becomes

- **WHEN** a declared departing row names a state that is not a declared lifecycle state, repeats
  another row's state, or names a declared or reserved state
- **THEN** the paradigm refuses to load

#### Scenario: The departing values are removed

- **WHEN** the departing rows are removed and its obligation armed
- **THEN** a page that still declares a departing state is refused

### Requirement: The design contract's links own which page is normative

Which page is normative for a subject SHALL be claimed by the design contract's links alone. A
document's front matter SHALL NOT claim subject ownership, and the design-owner and projection
checks SHALL read each page's state and its link to the owner, never a retired relation.

#### Scenario: A page still claims a subject

- **WHEN** a page carries the retired `relations.canonical_for` key
- **THEN** the paradigm report names the page with a repair that removes the key, leaving `relations`
  empty and valid when the key was its only relation
- **AND** the page's state and links are otherwise unchanged

#### Scenario: Design integrity reads state and links

- **WHEN** design integrity checks the design owner and its projections
- **THEN** the owner's front matter is `state: canonical` and each projection's is `state: canonical`
  with its `projects` relation
- **AND** no check requires or refuses the retired key

### Requirement: Status carries the paradigm report

`ethos status` SHALL evaluate the repository paradigm when the repository has a valid profile, and
SHALL carry that report's verdict, required gaps, reported gaps and next action in its payload. A
gap of a reporting obligation SHALL change neither the status verdict nor its next action.

#### Scenario: A required paradigm gap is visible in status

- **WHEN** `ethos status --json` runs in a governed repository whose paradigm report holds one
  required gap, such as an absent `.gitattributes`
- **THEN** the payload names that gap among its required gaps and its verdict is not a pass
- **AND** the payload's paradigm section holds the same verdict and next action as the repository
  audit's paradigm report

#### Scenario: A status blocked by the paradigm names its repair

- **WHEN** the only required gaps of a governed accepted root are the paradigm's, such as a
  `[branch_roles]` table left after closeout renamed its legacy refs
- **THEN** the status next action is the paradigm report's next action

#### Scenario: A reporting gap changes no status verdict

- **WHEN** the only paradigm gaps of a governed repository belong to an obligation the paradigm
  declares as reporting
- **THEN** the payload lists each of them among its reported gaps
- **AND** the status verdict and next action are what they are for the same repository with no
  paradigm gap

#### Scenario: A checkout without a valid profile is not evaluated

- **WHEN** `ethos status --json` runs in a directory with no `.ethos/profile.toml`, or with an
  invalid one
- **THEN** the payload carries no paradigm report
- **AND** the status verdict is decided by the gaps it reports today

### Requirement: The code ceiling decides from physical lines first

The per-file code ceiling SHALL compare a file's physical line count with the ceiling before it
measures effective lines, because a file at or below that count cannot hold more effective lines.

#### Scenario: A file below the ceiling is not measured

- **WHEN** a tracked Python file of 400 physical lines holds a token on every one of them
- **THEN** the ceiling reports no gap for it, and its source is not measured

#### Scenario: A file above the ceiling is measured

- **WHEN** a tracked Python file holds 501 effective lines among more than 501 physical lines
- **THEN** the ceiling reports that file with the 500-line ceiling

#### Scenario: An unreadable source is reported at any size

- **WHEN** a tracked Python file of 20 physical lines does not parse
- **THEN** the ceiling reports `repository_paradigm_code_size` for it

#### Scenario: A lexer language keeps its measure

- **WHEN** a tracked Go file of 501 effective lines among 560 physical lines is measured
- **THEN** the ceiling reports it, because its effective lines exceed 500

### Requirement: A release binding may name the peer that rehearses its releases

The release binding MAY declare `[release.rehearsal]` with the one key `peer`, whose value SHALL
be the identity of a declared publication peer with the `ci_cd` capability. The paradigm SHALL
report a table with another key, or a peer that the binding does not declare so, as
`release-binding`, and the repair SHALL leave it. A binding without the table SHALL be read for
no rehearsal and SHALL meet no gap for one.

#### Scenario: The table names a declared CI peer

- **WHEN** `.ethos/release.toml` declares `[release.rehearsal]` with `peer` naming a declared peer
  that has the `ci_cd` capability
- **THEN** the paradigm reports no gap for the table
- **AND** the repair of another unread `[release]` key keeps the table.

#### Scenario: The table names no declared CI peer

- **WHEN** the table's `peer` names no declared peer, or one without the `ci_cd` capability, or
  the table holds another key
- **THEN** the paradigm reports `release.rehearsal` as `release-binding`
- **AND** the repair plans no edit for it.

#### Scenario: A binding declares no table

- **WHEN** a release binding that protects release tags declares no `[release.rehearsal]`
- **THEN** the paradigm reports nothing for a rehearsal
- **AND** no command reads a forge for one.

### Requirement: Each resolver in use holds the repository's release age

A repository's release age SHALL be its Mise configuration's `minimum_release_age`, written as
whole hours, or the paradigm's default where it writes none. The audit SHALL report, as a reporting
obligation, each resolver the repository uses whose own setting does not hold that age where the
resolver reads it, and a carrier it cannot read. A repository that declares zero hours SHALL owe no
other line.

#### Scenario: A resolver holds another age

- **WHEN** a repository tracks a uv lock and its uv setting holds an age other than the
  repository's
- **THEN** the audit reports the setting with the age it should hold, and the verdict does not
  change

#### Scenario: A resolver's settings file is present and untracked

- **WHEN** the file a resolver reads its age from is present in the working tree and not tracked
- **THEN** the audit names the file to be tracked, and no reader shows or edits its text

#### Scenario: A value in another form

- **WHEN** a resolver's setting holds the age in a form other than the one the paradigm compares
- **THEN** the audit reports the setting without a value, and no repair overwrites it

#### Scenario: A repository declares a wait for ETHOS's own release

- **WHEN** a binding declares `supply.ethos_release_age_seconds` above 0
- **THEN** the paradigm report shows the value, the audit reports as a reporting obligation that
  the value is shown and holds no release of ETHOS, and the verdict does not change

### Requirement: A resolver's native exemption list is admitted and shown

An entry of a resolver's own exemption list, written in the repository's tracked configuration,
SHALL be no gap. The paradigm report SHALL show those entries by resolver, read where the age is
compared, and the paradigm SHALL hold no entry of its own.

#### Scenario: A uv exemption is written

- **WHEN** a repository's uv settings exempt one package from the age
- **THEN** the report shows that entry under uv, and the verdict and the gaps do not change

#### Scenario: The Mise configuration cannot be read

- **WHEN** the repository's Mise configuration is present and not tracked, or does not parse
- **THEN** the report shows no exemption of any resolver

### Requirement: A reporting obligation's repair is planned on request

`ethos lane repair-paradigm --fill <obligation>` SHALL add to the plan the repair that a reporting
obligation offers only on request, and the next action SHALL repeat the request. Without it the
command SHALL plan none of those repairs. A request that names an obligation offering none SHALL
block before any plan.

#### Scenario: The release age is filled on request

- **WHEN** a repository's uv setting holds no age and the command runs with `--fill release-age`
- **THEN** the plan writes the setting, names uv's relock as its follow-up, and its next action
  carries `--fill release-age`

#### Scenario: The fill is not asked for

- **WHEN** the same repository runs the command without `--fill`
- **THEN** the plan holds no release-age edit and the gap stays reported

#### Scenario: An obligation offers no repair on request

- **WHEN** the command runs with `--fill` naming an obligation that offers none
- **THEN** it blocks with the obligation named, and writes nothing

### Requirement: A governed repository proves its CI with ETHOS

A governed repository SHALL run CI on at least one Forge, and on each Forge it runs CI on, a job
SHALL run ETHOS's full proof. The audit SHALL report each Forge without such a job, and a
repository with no pipeline file, as the reporting obligation `pipeline-proof`, without changing
the verdict; its repair SHALL name the common verification model `.config/ci/verification.cue`.

#### Scenario: The common verification model holds it

- **WHEN** a repository's GitHub and GitLab pipeline files are generated from
  `.config/ci/verification.cue`
- **THEN** no `pipeline-proof` gap is reported.

#### Scenario: A pipeline without the proof is reported

- **WHEN** a repository's GitHub workflow runs its tests and no ETHOS proof
- **THEN** the audit reports a `pipeline-proof` gap on `.github/workflows/`, and the verdict does
  not change.

#### Scenario: A repository with no CI is reported

- **WHEN** a repository tracks no pipeline file
- **THEN** the audit reports a `pipeline-proof` gap on `.config/ci/`.

### Requirement: Only a job's own full proof counts

A job SHALL count when one of its steps runs ETHOS's `prove` with `--execute` and `--full` and no
other argument than `--host` or `--json`; a redirection and its target are no argument. A GitHub
`run` step and a line of the `script` a GitLab job runs, its own or the one it inherits, are its
steps; `before_script` and `after_script` SHALL NOT count.

#### Scenario: A focused proof does not count

- **WHEN** the only ETHOS proof a GitLab job runs is
  `ethos prove --host --execute --full --gate <gate>`
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

#### Scenario: Another argument does not count

- **WHEN** the only ETHOS proof a GitLab job runs is
  `ethos prove --host --execute --full --scope docs`, or the same with `--full=false`
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

#### Scenario: A proof before the script does not count

- **WHEN** a GitLab job runs the full proof only in its `before_script`
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

### Requirement: A proof step counts only when written in plain words

A step SHALL count as a proof only when it is one line of plain words (ASCII letters, digits and
`_./=-`) and redirections to plain targets; a Forge expression that closes on its line SHALL read
as part of a word and SHALL NOT make a word or target alone, a line continuation SHALL join its
lines, and a comment MAY end the step. A step with any other shell
syntax, such as a quote, an escape, an expansion or an operator, SHALL NOT count.

#### Scenario: The model's proof step counts

- **WHEN** a GitLab job runs `mise exec --locked -- ethos prove --host --execute --full --json`,
  its report redirected by `> build/evidence/ci/verification.json`
- **THEN** no `pipeline-proof` gap is reported for GitLab.

#### Scenario: Shell syntax does not count

- **WHEN** the only ETHOS proof a GitLab job runs is
  `ethos prove --host --execute --full > "report.json"`, which quotes its target
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

### Requirement: A GitLab job runs the script it inherits

A GitLab job without its own `script` SHALL run the `script` of the last parent it extends that
declares one, and a parent that the pipeline file does not hold SHALL end that search with no
`script` read. A key that starts with `.`, and a key that configures the whole pipeline
(`after_script`, `before_script`, `cache`, `default`, `image`, `include`, `services`, `stages`,
`variables`, `workflow`), SHALL NOT count as a job.

#### Scenario: A template's script counts for the job that extends it

- **WHEN** a GitLab job without its own `script` extends a template whose `script` runs the full
  proof
- **THEN** no `pipeline-proof` gap is reported for GitLab.

#### Scenario: A parent outside the file stands in for no other

- **WHEN** a GitLab job extends a template whose `script` runs the full proof and, after it, a
  template that the pipeline file does not hold
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

#### Scenario: A template alone is no job

- **WHEN** the only GitLab key whose `script` runs the full proof starts with `.` and no job extends
  it
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

### Requirement: The paradigm declares the decision fields

The paradigm's `[documents]` table SHALL declare the fields a decision record carries beside the
metadata fields, in the order its front matter writes them. The declaration SHALL keep
`decision_id` and `decision_status`, which the docs registry and the decision validator read by
name, and `date`, which the record form reads, and SHALL NOT repeat a field or name a
metadata field.

#### Scenario: The decision fields are declared

- **WHEN** the paradigm is loaded
- **THEN** its decision fields are `decision_id`, `decision_status` and `date`, in that order
- **AND** the docs registry and the decision validator judge a record as before

#### Scenario: A declaration that drops a read decision field does not load

- **WHEN** the declared decision fields omit `decision_id`, `decision_status` or `date`, repeat a
  field, or name a metadata field
- **THEN** the paradigm refuses to load

### Requirement: A page's front matter holds only the declared keys

The paradigm report SHALL report, as the reporting obligation `document-metadata-keys`, a page under
the docs root whose front matter holds a key that is neither a declared metadata field nor, on a
decision record, a declared decision field, or whose declared keys are not in the declared order
with `relations` last. The gap SHALL name the page and the keys to remove or the order to write, and
SHALL change no verdict.

#### Scenario: A page carries a key the paradigm does not declare

- **WHEN** a page's front matter holds `owner`, or a capitalised `Status`, beside the declared
  fields
- **THEN** the report names the page under `document-metadata-keys` with a repair that removes the
  key
- **AND** the verdict stays `pass`

#### Scenario: A decision record carries the decision fields

- **WHEN** a decision record holds `decision_id`, `decision_status` and `date` in the declared order
- **THEN** no `document-metadata-keys` gap names it
- **AND** a page whose role is not `decision` that holds `date` is named

#### Scenario: A record is the role's page or a numbered record's name

- **WHEN** a page declares `role: decision` under a name that is not `dr-NNNN-<topic>.md`
- **THEN** no `document-metadata-keys` gap names it, and the docs registry requires the
  record's name
- **AND** a page whose name is a numbered record's — `adr-3-x.md` or `DR-0004-storage.md` as well
  as a grammar name — keeps its decision fields whatever its role says
- **AND** a page that neither declares `role: decision` nor bears a numbered record's name,
  holding `date`, is named by `document-metadata-keys`

#### Scenario: The keys are out of order

- **WHEN** a record's front matter writes `relations` before `decision_id`
- **THEN** the report names the page with a repair that states the declared order

#### Scenario: A page without readable front matter

- **WHEN** a page has no front matter, or front matter that does not parse
- **THEN** no `document-metadata-keys` gap names it, and the obligations that already read it name
  it

#### Scenario: A page opens with a byte-order mark

- **WHEN** a page's file opens with a UTF-8 byte-order mark before its front matter
- **THEN** the docs registry, docs health and design integrity read the metadata its author wrote,
  and the report judges its keys like any page's
- **AND** the paradigm repair edits such a page as it edits any other, and the written page still
  opens with the mark

### Requirement: The decisions directory follows the decision-record form

The paradigm report SHALL report, as the reporting obligation `decision-record-form`, each deviation
of a repository's decisions directory from the Docs Registry's form that its front matter and file
name do not already show, a removed record that is due to return included. Each gap SHALL name its
record or path with a repair, and SHALL change no verdict.

#### Scenario: A record's role is not decision

- **WHEN** a record-named page in the decisions directory does not declare `role: decision`
- **THEN** the report names it under `decision-record-form` with a repair that writes the role and,
  where they are absent, the `decision_id` of its number and `decision_status`

#### Scenario: A record lacks its date or writes it in the body

- **WHEN** a record has no `date`, a `date` that is not a `YYYY-MM-DD` day, or a body line that
  begins with `Status:` or `Date:`
- **THEN** the report names the record under `decision-record-form` with the edit that moves the
  value into the front matter or writes the day

#### Scenario: A body line in a code block is an example

- **WHEN** a record's body holds a `Status:` or `Date:` line inside a fenced or indented code block
- **THEN** no `decision-record-form` gap names it
- **AND** a page with a departing state whose body holds a `Status:` line inside such a block keeps
  the example as written under the departing-state repair

#### Scenario: The directory holds something other than its records and README

- **WHEN** the decisions directory holds a second index page, a template or a subdirectory
- **THEN** the report names each path with a repair: a record-named file below the directory moves
  to it, a direct child that is not a record is removed or renamed to a record's name, and any
  other path below the directory is removed

#### Scenario: A number has no index row

- **WHEN** a number from 1 to the highest record number has no row whose first cell begins with
  `DR-NNNN` in the README's table
- **THEN** the report names the README and that number with a repair that adds the row and, for a
  number without a file, says why
- **AND** a number named only in a later cell of another row does not count as its row

#### Scenario: A removed record's row says that it returns

- **WHEN** the README's table has a row for a number without a record file, and the row says that
  the record returns with the engine that reads its status
- **THEN** the report names the README and that number with a repair that returns the record with
  the form's front matter, `restored_from` and its banner

#### Scenario: A row owes no record

- **WHEN** a row says only why its number has no record, or a record file under any name holds the
  number
- **THEN** the report asks for no return of that number

#### Scenario: A conforming directory

- **WHEN** every record has its date in its front matter, no body status or date line, the directory
  holds only records and its README, the README has a row for every number, and no row of a number
  without a file says that its record returns
- **THEN** no `decision-record-form` gap is reported

### Requirement: Tests state positive contracts

The paradigm report SHALL name, as one gap per file, each tracked test file in which a negated
assertion names a quoted value that no other line of that file holds and that no tracked file
outside the tests and the history holds. The gap's repair SHALL name each such line and value. The
obligation SHALL be a reporting obligation: its gaps SHALL NOT block, and `pre-commit` SHALL admit
a staged test file that has one.

#### Scenario: A test denies a retired file

- **WHEN** `tests/test_layout.py` holds `assert not (ROOT / "tools/old.py").exists()` and no other
  tracked file outside the tests and the history names `tools/old.py`
- **THEN** the paradigm reports `repository_paradigm_positive_contract:tests/test_layout.py` among
  its reported gaps and not among its required gaps, and its repair names the line and
  `tools/old.py`.

#### Scenario: A test checks a value that the product still states

- **WHEN** a test asserts `"--offline" not in command` and a tracked source file holds `--offline`
- **THEN** the paradigm reports no positive-contract gap for that test.

#### Scenario: A test denies a value that it created

- **WHEN** a test writes `docs/draft.md` into a fixture and later asserts `"docs/draft.md" not in
report`
- **THEN** the paradigm reports no positive-contract gap for that test.

#### Scenario: A retired value survives only in the history

- **WHEN** a test asserts `"registry" not in gates` and `registry` appears only in the changelog and
  in a decision record
- **THEN** the paradigm reports the test's file as a positive-contract gap.

#### Scenario: A denied value is spelled from joined literals

- **WHEN** a test holds `assert not hasattr(module, "set_" + "mode")` and no other tracked file
  outside the tests and the history holds `set_mode`
- **THEN** the paradigm reports the test's file as a positive-contract gap, and its repair names
  `set_mode`.

#### Scenario: A Go test fails when output holds a retired word

- **WHEN** `cmd/app/main_test.go` holds `if strings.Contains(out, "legacy mode") {` and no other
  tracked file outside the tests and the history holds `legacy mode`
- **THEN** the paradigm reports `repository_paradigm_positive_contract:cmd/app/main_test.go` among
  its reported gaps.

### Requirement: The positive-contract obligation reads declared tests and history

A test file SHALL be one that a code language's own test convention names, and a negated
assertion one that the language declares. The history SHALL be the effective record roots, the
retained roots, the changelog and the decision records.

#### Scenario: A helper module beside the tests

- **WHEN** `tests/helpers.py`, which no test convention names, holds the only other occurrence of a
  value that a test denies
- **THEN** the value counts as held outside the tests, and the paradigm reports no gap for it.

### Requirement: A repository declares its screen surface

A repository profile MAY declare `[screen] modules`: a list of exact tracked file paths or
directory roots ending in `/`, the complete set of modules that may write standard output or
standard error. A repository that declares none has an empty set. When the profile is valid, the
paradigm report SHALL name, as `repository_paradigm_screen_output:.ethos/profile.toml`, each entry
that names no tracked path.

#### Scenario: A declared module names a tracked file

- **WHEN** `.ethos/profile.toml` holds `[screen] modules = ["src/app/presentation.py"]` and
  `src/app/presentation.py` is tracked
- **THEN** the paradigm reports no screen gap for that entry.

#### Scenario: A declared module names no tracked path

- **WHEN** `.ethos/profile.toml` holds `[screen] modules = ["src/app/gone.py"]` and no tracked
  file has that path
- **THEN** the paradigm reports `repository_paradigm_screen_output:.ethos/profile.toml` among its
  reported gaps and not among its required gaps.

#### Scenario: A directory root covers the files below it

- **WHEN** `.ethos/profile.toml` holds `[screen] modules = ["internal/terminal/"]` and
  `internal/terminal/render.go` writes to standard output
- **THEN** the paradigm reports no `screen-output` gap for `internal/terminal/render.go`.

### Requirement: Output to the screen goes through the declared modules

The paradigm report SHALL name, as `repository_paradigm_screen_output:<path>`, each authored
non-test source file that writes to standard output outside the declared screen modules, and each
file that writes a compact JSON document to standard output, declared module or not. The
obligation SHALL be reporting: its gaps SHALL NOT block, and `pre-commit` SHALL admit a staged
file that has one. The repair SHALL name the contract section and the reference implementation.

#### Scenario: A file outside the declared modules prints to standard output

- **WHEN** `src/app/cli.py` holds `print(result)` and no `[screen].modules` entry covers it
- **THEN** the paradigm reports `repository_paradigm_screen_output:src/app/cli.py` among its
  reported gaps and not among its required gaps.

#### Scenario: A declared module prints to standard output

- **WHEN** `src/app/presentation.py` holds `print(result)` and `[screen].modules` names it
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A declared module prints compact JSON

- **WHEN** `src/app/presentation.py` is a declared module and holds
  `print(json.dumps({"ok": True}, sort_keys=True))`
- **THEN** the paradigm reports `repository_paradigm_screen_output:src/app/presentation.py`.

#### Scenario: A declared module prints an indented JSON document

- **WHEN** `src/app/presentation.py` is a declared module and holds
  `print(json.dumps({"ok": True}, indent=2))`
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A write inside a string literal or a comment

- **WHEN** `src/app/probe.py` holds a triple-quoted script whose text contains `print(x)` and no
  statement writes to standard output
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A test file writes to standard output

- **WHEN** `tests/test_cli.py` holds `print(captured)` and the Python test convention names it
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A Go command prints a value

- **WHEN** `cmd/app/main.go` holds `fmt.Println(result)` and no `[screen].modules` entry covers it
- **THEN** the paradigm reports `repository_paradigm_screen_output:cmd/app/main.go`.

#### Scenario: A JavaScript module logs compact JSON

- **WHEN** `src/report.mjs` holds `console.log(JSON.stringify(result))` and no `[screen].modules`
  entry covers it
- **THEN** the paradigm reports `repository_paradigm_screen_output:src/report.mjs`.

### Requirement: Diagnostics go through the structured logger

The paradigm report SHALL name, as `repository_paradigm_structured_logging:<path>`, each authored
non-test source file that writes directly to standard error outside the declared screen modules.
A JSON line on standard error SHALL be a gap only under the same condition. The obligation SHALL
be reporting: its gaps SHALL NOT block, and `pre-commit` SHALL admit a staged file that has one.

#### Scenario: A file outside the declared modules writes to standard error

- **WHEN** `src/app/cli.py` holds `print(error, file=sys.stderr)` and no `[screen].modules` entry
  covers it
- **THEN** the paradigm reports `repository_paradigm_structured_logging:src/app/cli.py` among its
  reported gaps and not among its required gaps.

#### Scenario: A declared module writes a JSON log line to standard error

- **WHEN** `internal/admission/events.py` is a declared module and holds
  `sys.stderr.write(json.dumps(event, sort_keys=True) + "\n")`
- **THEN** the paradigm reports no `structured-logging` gap and no `screen-output` gap for it.

#### Scenario: A file outside the declared modules writes a JSON log line

- **WHEN** `src/app/runner.py` holds `print(json.dumps(event), file=sys.stderr)` and no
  `[screen].modules` entry covers it
- **THEN** the paradigm reports `repository_paradigm_structured_logging:src/app/runner.py` and no
  `screen-output` gap for that file.

### Requirement: The screen obligations read declared forms per language

Each code language row SHALL declare the forms for standard-output writes, standard-error writes
and compact JSON on standard output as regular expressions; each SHALL compile when the
declaration loads. The scan SHALL blank comments and string literals before the forms match, SHALL
read only authored files that the language's own test convention does not name, and SHALL skip
received paths and languages that declare no form.

#### Scenario: A comment mentions a print

- **WHEN** `src/app/notes.go` holds only the comment `// fmt.Println(x)` and no statement writes
  to standard output
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A language declares no screen forms

- **WHEN** `tools/setup.sh` holds `echo done` and the shell language row declares no screen form
- **THEN** the paradigm reports no screen gap for that file.

#### Scenario: A received file writes to standard output

- **WHEN** `vendor/lib/print.go` is marked vendored and holds `fmt.Println(result)`
- **THEN** the paradigm reports no `screen-output` gap for that file.

### Requirement: The repair preview states the size of its plan

The result of `ethos lane repair-paradigm` SHALL state in its summary how many edits it plans or
wrote, how many gaps they repair and how many gaps it leaves to judgment.

#### Scenario: A plan larger than the result's bound

- **WHEN** the plan's edits are moved out of the bounded result into the file that it names
- **THEN** the summary on the screen still states the three counts
- **AND** each count equals the length of its list in that file

### Requirement: External link checking stays hosted

The `external-links` gate SHALL be hosted-only: it SHALL run in its hosted CI job and SHALL NOT
be a member of any repository's default or full proof set. A local proof SHALL neither run
`external-links` nor claim anything about external link reachability, and a hosted
`external-links` result SHALL remain hosted observation rather than repository proof.

#### Scenario: A proof set is resolved

- **WHEN** a repository's default or full proof set is resolved
- **THEN** `external-links` is absent from both sets
- **AND** the hosted CI projection carries an `external-links` job of its own.

#### Scenario: An external link is unreachable

- **WHEN** tracked Markdown links to an external address that does not resolve
- **THEN** the hosted `external-links` job reports the link
- **AND** the local full proof's verdict is the same whether or not that address resolves.

### Requirement: The scc gate reports complexity and has one owner

The size and complexity capability SHALL run through one ETHOS adapter fed by the
repository's `.config/checks/scc/scc.toml`, and a repository SHALL NOT run its own script that
invokes `scc` as a gate. The adapter's complexity output SHALL be a report item: it SHALL list
the reported files with their complexity scores and SHALL NOT refuse a repository on complexity
alone until a later Change declares a complexity threshold from a measured baseline.

#### Scenario: Complexity is recorded in the report

- **WHEN** the scc gate runs on a repository's tracked files
- **THEN** the gate's result lists each reported file's complexity score as a report item
- **AND** the gate's verdict does not refuse the repository on complexity.

#### Scenario: A repository runs its own scc gate

- **WHEN** a repository script invokes `scc` as a gate
- **THEN** the size and complexity capability is still the ETHOS adapter
- **AND** the repository's `.config/checks/scc/scc.toml` remains its only policy input.

### Requirement: The documentation check reports a page outside its role's home

The documentation check SHALL compare each governed page under a documentation root with the home
of its declared role, read with the homes and the table from the paradigm's `[documents]`
declaration, and SHALL report a page whose first-level directory below that root differs from that
home, naming the page, its role and the expected home. A page directly in the documentation root
whose role has a home SHALL be reported the same way.

#### Scenario: A how-to page in a directory its role does not own

- **WHEN** a governed page declares role `how-to` and sits in a first-level directory other than
  `guides`
- **THEN** the check reports the page, its role and the home `guides`

#### Scenario: An evidence page outside the research home

- **WHEN** a page declares role `evidence` and sits outside `research`
- **THEN** the check reports the page, its role and the home `research`

#### Scenario: A page directly in the documentation root

- **WHEN** a page that declares a role with a home sits directly in the documentation root
- **THEN** the check reports it with its role and that home

#### Scenario: A conforming page

- **WHEN** a page's first-level directory is the home of its declared role
- **THEN** the check reports nothing for it

#### Scenario: An attached-role page

- **WHEN** a page declares `index`, `template` or `history`
- **THEN** the check compares no directory for it, under a role home or directly in the
  documentation root

#### Scenario: A page the declaration names by its path

- **WHEN** a page's path is one the declaration requires, the design owner, a reader page or a
  projection, and its directory differs from its role's home
- **THEN** the check reports nothing for it

#### Scenario: A role that a taxonomy adds with no home

- **WHEN** a page declares a role that the repository's taxonomy adds and the declaration gives
  that role no home
- **THEN** the check reports nothing for it

#### Scenario: The gap reports before it refuses

- **WHEN** a page is outside its role's home and the check's obligation is declared a reporting
  obligation
- **THEN** the status and proof results pass and name the gap under the reported gaps with its
  repair
- **AND** when the obligation is no longer a reporting one, the same gap is required and blocks
  the verdict

### Requirement: ETHOS ships one default forge template set

ETHOS SHALL ship one default template set: GitHub `.github/PULL_REQUEST_TEMPLATE.md`,
`.github/ISSUE_TEMPLATE/bug_report.yml`, `feature_request.yml`, `task.yml`, `config.yml`;
GitLab `.gitlab/merge_request_templates/default.md`, `.gitlab/issue_templates/bug.md`,
`feature.md`, `task.md`. A repository SHALL receive the files of each forge its publication
peers name, carrying the default set's provenance marker. Default issue forms SHALL declare
no labels. The obligation SHALL be reporting.

#### Scenario: A repository with both forge peers receives the default set

- **WHEN** a repository's publication peers name GitHub and GitLab
- **THEN** the paradigm expects every default file of both forges, each carrying the
  provenance marker
- **AND** reports no gap when each holds the shipped default.

#### Scenario: A repository with one forge peer receives that forge's files only

- **WHEN** a repository's publication peers name only GitLab
- **THEN** the paradigm expects only the GitLab default files
- **AND** reports no gap for the absent GitHub files.

#### Scenario: A repository with no forge peer receives no template

- **WHEN** no publication peer names a forge
- **THEN** the paradigm expects no template file and reports no gap.

#### Scenario: Default issue forms declare no labels

- **WHEN** the shipped issue forms are read
- **THEN** none declares `labels`.

### Requirement: The GitLab issue templates mirror the GitHub issue forms

An issue kind SHALL have one source, its GitHub issue form, and its GitLab Markdown template
SHALL be its mirror: the same field headings in the same order, each field's hint as an HTML
comment, and a required checkbox as a checklist item. The pull request and merge request
templates SHALL be one Markdown text on both forges. GitLab SHALL have no issue `default.md`.
The GitHub chooser SHALL disable blank issues and link security reporting and discussions.

#### Scenario: A default issue kind mirrors its form on GitLab

- **WHEN** the GitHub form and the GitLab Markdown template of a default issue kind are
  compared
- **THEN** the GitLab headings are the form's field labels in the same order
- **AND** each hint is an HTML comment and each required checkbox a checklist item.

#### Scenario: The change template is one text on both forges

- **WHEN** the GitHub pull request template and the GitLab merge request template are compared
- **THEN** both hold the same Markdown text.

#### Scenario: The GitHub chooser is GitHub-only

- **WHEN** the default set is materialised for a repository with both forge peers
- **THEN** `config.yml` is written on GitHub and no chooser file exists on GitLab.

### Requirement: A default template carries a provenance marker and an unmarked file is the repository's own

The first line of a Markdown default template SHALL be `<!-- ethos:template default v1 -->`
and of a YAML issue form `# ethos:template default v1`, naming the default set version. For
a kind whose choice is `default`, a missing marked file, or a marked file differing from the
shipped default, SHALL be reported and restored to the shipped default. A file at a default
template path without the marker SHALL be the repository's own: ETHOS SHALL NOT overwrite it.

#### Scenario: A missing default file is restored

- **WHEN** a repository with the kind's forge peer lacks a default template file
- **THEN** the paradigm reports the gap
- **AND** the repair writes the shipped default with its marker.

#### Scenario: An altered marked default is restored

- **WHEN** a marked default file differs from the shipped default
- **THEN** the paradigm reports the gap
- **AND** the repair restores the shipped default.

#### Scenario: An unmarked file is the repository's own

- **WHEN** a default template path holds a file without the marker
- **THEN** the paradigm never overwrites it
- **AND** reports no gap for the kind.

### Requirement: A repository declares a template choice in `.ethos/templates.toml`

`.ethos/templates.toml` SHALL declare a `[templates]` table mapping a template kind to
`default`, `own` or `none`; an undeclared kind SHALL be `default`. `default` expects the
shipped default with its marker. `own` leaves the file to the repository, written by nobody
else. `none` writes no file and removes a marked default. An unmarked file at a default path
SHALL be read as `own`.

#### Scenario: A kind declared own is never written

- **WHEN** `.ethos/templates.toml` declares `bug = "own"` under `[templates]` and the
  repository holds its own bug template
- **THEN** the paradigm reports no gap for the kind and writes no file.

#### Scenario: A kind declared none removes the marked default

- **WHEN** `.ethos/templates.toml` declares `feature = "none"` under `[templates]` and a
  marked default exists at the path
- **THEN** the paradigm reports the gap and the repair removes that file.

#### Scenario: An undeclared kind is default

- **WHEN** `.ethos/templates.toml` declares no entry for a kind
- **THEN** the kind is `default`.

#### Scenario: An unmarked file is read as own

- **WHEN** a default path holds an unmarked file and the kind is undeclared
- **THEN** the kind is read as `own` and the file is never overwritten.

### Requirement: The paradigm bounds a directory's direct files

The paradigm SHALL declare a ceiling on the authored tracked files a directory holds directly,
and SHALL report every directory whose direct files exceed it with its count, the ceiling and a
repair that asks for a split by capability into subdirectories.

#### Scenario: A flat directory

- **WHEN** an authored directory holds more tracked files directly than the ceiling
- **THEN** the report names the directory, its count, the ceiling and the split repair

#### Scenario: A directory at the ceiling

- **WHEN** an authored directory holds exactly the ceiling's files directly
- **THEN** the report names no gap for it

#### Scenario: The gap reports before it refuses

- **WHEN** a directory is over the ceiling and the obligation is declared a reporting obligation
- **THEN** the status and proof results pass and name the gap under the reported gaps with its repair
- **AND** when the obligation is no longer a reporting one, the same gap is required and blocks the verdict

### Requirement: The directory ceiling is a parameter with exemptions

Files under received paths, under an effective record root and under a retained root SHALL NOT be
counted toward the ceiling. The ceiling SHALL be a declared parameter, defaulting to 50 files
within a bound of 200, which a repository binding may lower, or raise with its reason, in
`.ethos/rules.toml` `[paradigm.structure]`.

#### Scenario: Received files are not counted

- **WHEN** a directory holds files that Git attributes mark vendored or generated
- **THEN** those files are not counted toward the ceiling

#### Scenario: A record root is not counted

- **WHEN** a directory is under an effective record root or a retained root
- **THEN** its files are not counted toward the ceiling

#### Scenario: A repository tightens the ceiling

- **WHEN** a repository declares a lower value in `[paradigm.structure]`
- **THEN** the lower value is the ceiling for that repository

#### Scenario: A repository raises the ceiling with its reason

- **WHEN** a repository declares a higher value within the bound with its reason
- **THEN** the higher value is the ceiling, and without its reason the declaration is reported and the default stays in force
