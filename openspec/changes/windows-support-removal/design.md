# Design

## Context

ETHOS built and tested for Windows without ever requiring it. Its two release legs were optional,
its suite leg was allowed to fail, and no adopter journey ran there. The cost was a second path in
the product wherever the host shows: access-control lists beside permission bits for a trust anchor
(the file that names the keys a repository trusts for commit signatures), a process listing through
the Windows management interface beside `ps`, a `cmd` launcher beside the shell one, zip archives
beside tar archives, a read path for hosts that cannot open a file through a chain of directory
descriptors, junction checks beside symlink checks, and a second set of kept environment names. Four
hosted legs, supply digests for two platforms and a host simulation in the tests followed from it.

The owner ended the support on 2026-11-25 for ETHOS and for every governed repository.

The fleet, read over the fifteen governed checkouts on the owner's host on 2026-11-25, and by the
archive URLs again on 2026-11-26: one repository tracks a retention record, and 2 of its 13 entries
name the platform `windows`; four repositories pin ETHOS's archives with rows for `windows-arm64`
and `windows-x64` (`architecture-publications`, `ddwg-essentials-film`, `ddwg-film`, `ethos-film`),
and none lists Windows in `lockfile_platforms`; five repositories' own CI files name Windows; seven
compile their pipeline declaration against the common CI model, and none of the seven names a
Windows runner. The census reads tracked text on one host; it reads no run and no repository
elsewhere.

Words used below. A governed repository **binds** a release when it moves its pin of ETHOS to that
release and runs `ethos hook install`, which selects the release's runtime and installs its hooks.
The **common CI model** is `.config/ci/verification.cue`, which ETHOS ships and against which a
governed repository's pipeline declaration is compiled. A **retention record**,
`.config/ci/retained-steps.toml`, names the CI steps that a repository keeps as shell programs. A
**self-landing** is ETHOS landing a change of itself, where the installed predecessor's hooks judge
the successor's tree. **This release** is the one that carries this Change: the release of
2026-12-05 if the lane lands by that cut, else that of 2026-12-12, both before 0.2.0 (the owner's
decision of 2026-11-26); **the next release** is the weekly release after it. A report that this
Change adds turns into a refusal only in a release after 0.2.0, as the freeze requires (DR-0029,
DR-0035).

## Goals / Non-Goals

**Goals:**

- One path in the product, the POSIX one, with no branch that selects a Windows form.
- Releases for `linux-x64`, `linux-arm64` and `macos-arm64`, each required.
- Accepted specifications, the contract, the guides and the tests state no Windows support and
  describe no behaviour that only a Windows host shows.
- Every governed tree that the copies run of DR-0029 reads at the tag passes under this release as
  it passed under 0.2.0-beta.12. Where a tree still holds a Windows declaration that this release
  would refuse, the tree is changed in its own repository before the tag; the release does not
  tolerate it. The two such effects are named in "What a passing tree meets" and put to the owner by
  name (task 1.3).

**Non-Goals:**

- Removing the detection of PowerShell and `cmd` scripts in a governed tree. It classifies files; it
  supports no platform.
- An arm macOS job in ETHOS's GitLab pipeline, and the rule for what each Forge runs (the owner's
  direction of 2026-11-25 that each Forge stands alone and their shared parts mirror each other).
  Both belong to a later Change on what each Forge runs; none is open yet. Until it lands, ETHOS's
  GitLab pipeline runs arm Linux alone.
- The governed repositories' own pipelines and pins.

## Decisions

- **The product keeps no branch that selects a Windows form.** Every `os.name`, `sys.platform` and
  platform-name parameter that selected one leaves with the code that only it reached, among it the
  `strict` mode of the process listing and the `cmd` console launcher. A function that took the
  platform's name as a parameter for tests (`process_commands`, `load_hook_contract`, the Node and
  native supply readers) loses the parameter. Branches between macOS and Linux stay.
  - *Rests on:* the inventory; `rg -i 'windows|win32|os\.name' src/ethos` in the clone.
  - *Considered:* keeping the branches unreached behind one constant. Rejected: the owner asked for
    no residue, and an unreached branch is tested by nothing.
- **Scenarios leave accepted requirements by a retiring edit.** The Change edits the accepted
  specifications directly: its commits delete exactly the 32 scenarios listed below from 22
  requirements and change nothing else in them (no line added, statements untouched, every
  requirement keeps at least one scenario). The delta specifications then carry only what is
  reworded or new.
  - *Rests on:* OpenSpec 2.0.0 refuses a `MODIFIED` block that omits a scenario of the current
    specification and has no operation that removes one (its validator's message: "archive refuses
    to drop them"). The specification-governance resolution of 2026-11-16 names the retiring edit as
    the route "until OpenSpec ships an operation for it" (2.3, 2.5); the open Change
    `specification-governance` records that the owner confirmed on 2026-11-16 that ETHOS implements
    the resolution.
  - *How each clause of 2.5 is met here, since the product builds none of them yet:*
    - The list: the tables below, by requirement title and scenario name, each with its reason.
    - The comparison of base and head: no product reader exists. The author's script derives the
      retired pairs from the two trees; the lane's independent review runs it again on the commit
      and compares its output with the tables. The product's present signal for a removed step,
      `openspec_spec_obligation_removed`, does not see a step written as a list item, which is every
      step of these specifications: fed the edit's 82 removed step lines as first drafted, it names
      none, and the 16 added on 2026-11-28 are list items too. That defect is a known-defect entry
      on `dev` (`defects/removed-spec-steps-in-list-form-not-reported.md`).
    - The owner's acceptance: the product's acceptance covers delta entries only, so the retired
      names and texts go to the owner in person, with the reworded and the added text, before the
      landing; the lane does not land without his answer.
    - The review question, "does the product still do this, or which title now states it?": the
      tables give the author's answer for each scenario. The independent review answers it again for
      each of the 38, and the section "Review of the retirements" below records the reviewer, the
      commit and each answer that differs, resolved before the archive.
    - A commit of its own: not kept. The deletions sit in two commits with other work (febefa7fe and
      40dda38e1, which added the five that the model review of 2026-11-28 found), so the comparison
      runs over the lane's base and the last commit that touches the accepted specifications
      (18f14d9e8). The cost: one revert no longer restores them; each comes back by its own edit.
      The owner approved it with the acceptance text on 2026-11-28 (task 1.3).
    - Open deltas: no open Change's delta names one of the 20 titles or a retired scenario (searched
      at `3c6260017`); the search is repeated at the lane's base and before the landing.
    - Arrival under 1.4: the edit refuses nothing.
  - *Considered:* keeping each scenario's name and rewriting its body, as the Change
    `ci-emulation-retirement` did on 2026-11-02 (its design: "keeps its name"). Rejected: a scenario
    that is named for Windows and says that Windows is not supported is residue and retirement
    vocabulary (resolution 5.2). *Considered:* `REMOVED` and `ADDED` under a new title for all 22
    requirements. Rejected: it changes 22 identities that keep their promise.
- **A requirement that would keep no scenario leaves by `REMOVED` and names its successor.** Three
  leave, with 6 scenarios. "Native metadata comparisons preserve observation semantics" (one
  scenario, on a Windows difference in change times) and "Runtime cleanup uses native host process
  authority" (three, on the management interface and PowerShell) each return as an `ADDED`
  requirement that states the same promise without a platform: "A read compares file metadata within
  one observation channel" and "Runtime cleanup observes consumers through the host's process
  lister". Their scenarios are verified by the existing tests of the merge observation and by two
  new tests of a failing and of a missing process lister. "Generated Windows verification jobs retry
  their source checkout" (two scenarios) leaves with the successor `none`. "Windows runtime archives
  fit the Windows path limit" is renamed to "A runtime archive names its runtime by a digest prefix"
  and keeps its one remaining scenario.
- **One requirement loses a step, not a scenario.** "Locked execution keeps native mise policy"
  keeps its scenarios; its scenario "An admitted command runs a host command" loses the step that
  described the Windows command baseline. No verdict changes.
- **The hook declaration and the launcher keep their bytes.** The shipped declaration keeps the
  entry `nt`, the launcher keeps the alternative of its path pattern that admits a drive-letter
  runtime path, and the reader takes the `posix` entry and accepts `nt` as the only other key.
  - *Rests on, run on 2026-11-25:* an activation writes the launchers of the build that runs it and
    judges them against the declaration of the runtime that it selects. With the running build's
    launchers changed by exactly this alternative, the activation of a runtime that holds the
    present declaration ended with `hook_runtime_activation_invalid`, a `launcher_drift` gap for
    each of the four hooks and `hook_generation_digest`, and the selection went back to the earlier
    runtime. The product's one supported rollback, the current runtime activating the held one, is
    such an activation.
  - *Rests on, read and not run:* the reader of every release through 0.2.0-beta.12 requires exactly
    the keys `posix` and `nt`, and a predecessor's reader meets a successor's declaration at a
    self-landing.
  - *So:* the hook generation of this release equals that of `dev` today and of every release from
    0.2.0-alpha.19 to 0.2.0-beta.11 (one declaration, one digest, pinned by a test), and no
    activation between this release and one of them meets a difference in launchers or generation.
    0.2.0-beta.12 is tagged from `dev`.
  - *Considered:* removing the alternative now. Rejected by the run above: the rollback from this
    release to its predecessor would be refused.
- **A retention record that names `windows` is read one release longer and reported.** The
  paradigm's platforms are `darwin` and `linux`; `windows` stands under `leaving_platforms`. An
  entry that names it stays complete, its step stays retained, and the audit reports
  `repository_paradigm_retained_step_platform` with its repair. The obligation
  `retained-step-platform` enters in the reporting state.
  - *Rests on:* resolution 1.4, "Each new refusal reports for one release before it refuses", and
    R14 of DR-0029; the obligation `retained-step` is armed, so without this an entry naming
    `windows` would refuse a tree that passes today (one repository, two entries).
  - *Follows:* the entry becomes incomplete no earlier than the next release, by the owner's
    decision recorded in the Change that arms it, which cites this release's reports.
- **Three gap codes leave with their only producers.**
  `git_object_trust_anchor_observation_unavailable` (raised only by the access-control reading),
  `hook_launcher_platform_invalid` (raised only for a platform without a declared entry) and
  `native_node_archive_members_invalid` (raised only for the zip archive of Node).
  - *Rests on:* the registry is read from the package for a code's repair text; nothing in
    `src/ethos` or `tools` asks whether a code is registered (`rg '\bregistered\('` finds the
    definition alone), so no governed tree, stored receipt or entry is validated against it.
- **Protections that leave, each with its reach on a POSIX host.**
  - Junction checks (`is_junction` and `require_no_junctions`, with every call of them): a junction
    exists on Windows alone; every site keeps its symlink check.
  - Backslash and drive-letter checks in resource names and Git attribute names: on POSIX a
    backslash is an ordinary name character and no name is drive-anchored; the absolute-path and
    `..` checks stay.
  - The read path without descriptor chains: macOS and Linux always provide the chain, so the path
    was reached on no supported host. The flags `O_NOFOLLOW`, `O_NONBLOCK` and `O_DIRECTORY` are
    read directly, at every open that used them, rather than tolerated as absent: a host without
    them is refused at the command entry.
  - Zip member checks of Node and native tools: ETHOS reads no zip archive any more; the tar member
    checks stay.
  - The access-control reading of a trust anchor: the permission bits decide alone, as they did on
    POSIX, where ownership was never read. A refused permission change now carries
    `git_object_trust_anchor_protection_failed:<reason>`, which only the Windows path did before.
- **Release assembly takes one list of hosts.** `--hosts` replaces the required and optional lists;
  the record of legs left out and its sentence in the notes leave, as does the dispatch input that
  added the Windows legs to a push. A leg that carries another machine's runtime is refused with
  `release_assets_distribution_mismatch`, where the emulated leg was once admitted by declaration.
  Only ETHOS's own pipeline calls release assembly. With no optional leg left, the requirement that
  named the platforms a release leaves out is renamed "A release publishes every declared platform",
  and an archive without both inventories is refused like any other. The inventory owner no longer
  declares a Node that the catalog misses: the catalog missed only a Windows `node.exe`.
- **One refusal at each entry stands for every host that is not macOS or Linux.** The `ethos`
  console, `python -m ethos.cli` and the Git hook entry that the hook launcher runs refuse such a
  host with `host_platform_unsupported:<platform>` before they read the repository; the MCP server
  starts through the CLI. The check has one owner, `ethos.adapters.host`, beneath all three. The
  modules whose Windows branch left keep no host check of their own. The Nox child
  `python -m ethos.domain.quality.nox` keeps none either: it reaches no removed branch (it runs Ruff
  through the standard library and writes one record), and the domain layer imports no adapters.
  - *Rests on:* the lane's model review of 2026-11-28 found nine paths where, with the branch gone,
    a host without POSIX process groups, permission bits, `ps` or `lsof` would continue rather than
    refuse (its comments F50, F60 to F62, F65, F69 to F71). One owner refuses them all, and a test
    drives each entry. An independent reader of the files that review left unfinished found the
    hook entry outside the CLI's check (2026-11-28).
  - *Considered:* a guard in each of the nine modules. Rejected: nine copies of one fact, each
    reached by no supported host and tested by nothing.
  - *Follows:* ETHOS's own CI tools refuse such a host before an operator's Mise is used, since they
    start no `ethos` command first.
- **The locks resolve for macOS and Linux.** The Python lock declares its two environments; the
  constraint `uv<0.13.9` leaves with its reason, a Windows defect of that resolver; the Mise lock
  loses its Windows platform records.
- **The supply image is rebuilt inside the lane.** The Mise lock, the Python lock and the CI
  projection policy are inputs of ETHOS's supply image, so the projection check reports
  `supply_image_stale` until the image is rebuilt on the lane's GitHub proposal ref and its digest
  and source commit are bound in the pipeline declaration. The lane therefore publishes its proposal
  twice: once to build the image, and once after the commit that binds it.
- **Research records keep their dated observations.** Documents under `docs/research` state what was
  observed on a date about ETHOS and about other tools, Windows included; they claim no support. Two
  passages leave because they exist to steer Windows work in ETHOS: the section on native Windows
  security metadata and the items on Windows on Arm runners.
  - *Considered:* removing every sentence that names Windows there. Rejected: it would rewrite what
    a dated record found about other tools.
- **Two known-defect entries name Windows.** The entry on a finished queue run that reports
  `host_admission_unavailable` is wholly a Windows defect and is closed; the release that first
  ships without Windows fills its `fixed_in`. The entry on a slot bound to its holder keeps its
  second reach, the place a proof takes for itself, and is reworded and renamed to that reach.
- **The contract's two sentences.** In `docs/governance/product-design-contract.md`: "Native macOS
  and Linux are required supported platforms; Windows support is desirable and claimed only after
  native qualification." becomes "Native macOS and Linux are the supported platforms."; and
  "Supported modern Python and native macOS/Linux/Windows behavior retain their declared floor."
  loses "/Windows".
- **The common CI model declares no Windows runner system.** A pipeline declaration that names the
  system `windows` no longer compiles against the model that this release ships.
  - *Rests on:* the census: seven governed repositories name the common model in their tracked
    configuration, and none of them names Windows in a CI file. Within that reading, no tree that
    passes today is refused.
  - *Considered:* keeping the system in the model for one release. Rejected: the model cannot
    report, only compile or not, and no declaration that the census read uses the value.

### What stays, and until when

A remainder leaves once the condition that ends it holds, and that condition is established before
the deletion; a kept piece has a stated end. Four pieces that exist only for Windows stay in this
release.

| Piece                                            | Why it stays                                                                                         | It leaves when                                                                                                                                                                               |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The launcher's drive-letter alternative          | A changed launcher makes the product refuse its own rollback across the change (run)                 | The activation writes the launchers of the runtime that it selects; that repair is a Change of its own, not yet open, and the alternative leaves in the release that ships it or a later one |
| The entry `nt` of the shipped declaration        | The reader of 0.2.0-beta.12 and of `dev` refuses a declaration without it (read)                     | No earlier than the next release, once ETHOS's own root and every governed repository that the releasing host can read select this release or a later one                                    |
| The reader's acceptance of `nt`                  | A later reader meets the declarations of releases through this one when it activates a held rollback | Once no governed repository that the releasing host can read selects, or holds as its rollback, a runtime whose declaration has the entry                                                    |
| `leaving_platforms = ["windows"]` and its report | A tree that passes today is not refused without a report                                             | No earlier than the next release, by the owner's decision in the Change that arms it                                                                                                         |

The reading for the second and third rows is each repository's `ethos/runtime/CURRENT` and
`ethos/runtime/ROLLBACK` under its Git common directory, read on the releasing host by the
maintainer of the governed repositories.

Not counted among them: the detection of PowerShell and `cmd` scripts, which classifies the files of
a governed tree, and the dated observations of the research records.

### Retired scenarios

Each leaves because it describes behaviour that only a Windows host shows, and ETHOS supports no
Windows host (the owner's decision of 2026-11-25). The last column answers the review question: does
the product still do this, or which title now states it? "No" means that the product has no such
path any more. A scenario name in that column is the reworded successor in the same requirement's
`MODIFIED` block, for a promise that holds on every host.

`command-plane`

| Requirement                                               | Retired scenario                                         | Still done, or stated by                  |
| --------------------------------------------------------- | -------------------------------------------------------- | ----------------------------------------- |
| Git signature trust observations are line-ending portable | Windows emits a valid CRLF signature status              | Git emits a valid CRLF signature status   |
| Git trust anchors use native host protection              | Windows anchor is ACL-protected                          | No                                        |
| Git trust anchors use native host protection              | Windows parent shell exports an incompatible module path | No                                        |
| Git trust anchors use native host protection              | Windows anchor is foreign-writable                       | An anchor is writable by another identity |
| Git trust anchors use native host protection              | Windows security facts are unavailable                   | No                                        |
| Git trust anchors use native host protection              | Windows protection operation fails                       | Protection cannot be established          |

`distribution`

| Requirement                                                          | Retired scenario                                 | Still done, or stated by                                     |
| -------------------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------ |
| Content-addressed package publication is host portable               | Windows publishes an immutable package           | No                                                           |
| Native trust preflight preserves identity and failure meaning        | A foreign SID has no resolvable account name     | No                                                           |
| Platform support is established by native delivered behavior         | An emulating host qualifies an x64 runtime       | No                                                           |
| Platform support is established by native delivered behavior         | An emulated interpreter selects its runtime      | No                                                           |
| Hosted package construction uses runner supply and one Node resolver | Windows build resolves the installed Node layout | No                                                           |
| A published runtime archive declares what it ships                   | An optional archive's declaration is incomplete  | No; refused instead: An archive lacks one of its inventories |
| A published runtime archive declares what it ships                   | The catalog misses a locked executable           | No                                                           |
| A published runtime archive declares what it ships                   | A declared executable differs from its supply    | No                                                           |
| A release names each declared platform that it does not publish      | An optional leg fails before it uploads          | No                                                           |
| A release names each declared platform that it does not publish      | The workflow tolerates only optional failures    | The workflow tolerates no failed leg                         |
| Release platforms catalog their archives on every hosted commit run  | A commit's Windows leg catalogs its archive      | The requirement's statement; no scenario                     |
| One owner gives every journey child a fresh environment              | A Windows host runs a stage                      | No                                                           |
| Windows runtime archives fit the Windows path limit                  | A deep install root runs the interpreter         | No                                                           |
| Windows runtime archives fit the Windows path limit                  | The archive layout outgrows the budget           | No                                                           |

`proof-hosts`

| Requirement                                      | Retired scenario                                           | Still done, or stated by                                   |
| ------------------------------------------------ | ---------------------------------------------------------- | ---------------------------------------------------------- |
| Host conformance keeps local Git semantics exact | CRLF bytes are tested on a Windows-style Git configuration | CRLF bytes are tested under a converting Git configuration |

`quality`

| Requirement                                                         | Retired scenario                                                 | Still done, or stated by                                |
| ------------------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------- |
| Interrupted commands retain effect and process ownership boundaries | Windows command timeout with a descendant holding its output     | A command times out while a descendant holds its output |
| Native tool supply has one declaration and bounded bootstrap        | Native Windows observation inherits another PowerShell's modules | No                                                      |
| The per-test bound detects hangs                                    | A Windows worker makes no progress                               | A worker makes no progress                              |
| Each Forge verifies a published commit once                         | A proposal leaves Windows on Arm to the landed commit            | No                                                      |
| Each Forge verifies a published commit once                         | A push leaves the Windows legs to a typed dispatch               | No                                                      |
| Hosted host conformance runs in declared tiers                      | The lane owner asks for the Windows legs                         | No                                                      |
| One aggregate check reports the per-push jobs                       | The Windows suite leg fails                                      | No                                                      |
| Suite legs repeat the test suite once for a release                 | The Windows leg fails                                            | No                                                      |
| Native adoption preserves declared byte identity                    | Native text mode would translate line endings                    | New bindings carry their declared bytes                 |

`repository-governance`

| Requirement                                            | Retired scenario                               | Still done, or stated by            |
| ------------------------------------------------------ | ---------------------------------------------- | ----------------------------------- |
| CI runner and retained-step records own their commands | A retained PowerShell step is owned as a whole | A retained step is owned as a whole |

`runtime-activation`

| Requirement                                       | Retired scenario                                 | Still done, or stated by |
| ------------------------------------------------- | ------------------------------------------------ | ------------------------ |
| Runtime image preserves native execution identity | A Windows standalone interpreter is materialized | No                       |

### Scenarios that leave with a removed requirement

| Removed requirement                                             | Scenario                                                            | Still done, or stated by                                             |
| --------------------------------------------------------------- | ------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Native metadata comparisons preserve observation semantics      | Stable Windows path and handle timestamps differ                    | A read compares file metadata within one observation channel         |
| Runtime cleanup uses native host process authority              | Package-only Windows PATH contains only Git                         | Runtime cleanup observes consumers through the host's process lister |
| Runtime cleanup uses native host process authority              | Native Windows PowerShell is unavailable                            | No                                                                   |
| Runtime cleanup uses native host process authority              | Native Windows process observation is unavailable                   | Runtime cleanup observes consumers through the host's process lister |
| Generated Windows verification jobs retry their source checkout | A Windows job starts while files of the previous job are still held | No                                                                   |
| Generated Windows verification jobs retry their source checkout | A runner declares another number of attempts                        | No                                                                   |

Two scenarios stay although they read close to this subject: a host whose locale is not UTF-8
("Process text is UTF-8 whatever the host locale") exists on POSIX, and a wheel reported through a
native file URL ("installed wheel uses a native file URL") is host-neutral.

## What a passing tree meets

The law this is read against, from DR-0029. R14: "Every rule that can block has a declared state,
read through one function. No release adds a required gap or a refusal to a tree that passed its
predecessor, unless an earlier release reported the rule and this release ships its repair." The
copies run: "Before each tag, the candidate is moved and proved on a disposable copy of every
governed tree the releasing host can read, in the selector form that tree holds. No tag while a copy
shows a new required gap or a new refusal in a tree that passed the predecessor, whatever the
source, outside R14's one exception: an earlier release reported the rule, and this release ships
its repair and names it in a Breaking entry. A session other than the batch's authors' reads the
result, and the entry prints the count for each gap code." The law freeze: "From beta.11's tag to
0.2.0, a narrowing or a ruled defect fix passes. A new rule, or a supply move that adds a gap, does
not. … The gate's pin rows are the named exceptions, each only in a release whose product ships its
repair." DR-0035 adds that a rule which enters in the reporting state and changes no verdict is not
a new rule of the freeze.

This release lies inside the freeze, and the removal of a platform is neither a narrowing nor a
ruled defect fix. Whether it lands there was the owner's to say; he decided it on 2026-11-26, and
DR-0038 (`docs/decisions/dr-0038-windows-support-removed.md`), the Change's decision record, carries
it with the four pieces that stay (his decision of the same day). What the Change does to a tree on
a supported host:

- **One new rule, reporting.** `retained-step-platform` enters in the reporting state and changes no
  verdict: a retention record that names `windows` is reported, not refused (one repository, two
  entries; task 2.3).
- **A value leaves the common model, with no report.** A pipeline declaration that names the runner
  system `windows` and is compiled against the common model does not compile; the model cannot
  report. No earlier release reported it. The census found no such declaration among the governed
  checkouts. If the copies run of the release finds one, DR-0029 allows no tag until the maintainer
  of the governed repositories changes that declaration in the repository's own lane; a tree that
  run cannot read meets the refusal at its bind.
- **The release supplies no Windows archive.** A Mise pin that lists `windows-arm64` or
  `windows-x64` for ETHOS's archive has no archive of this release to name there. Read on 2026-11-26
  from the tracked Mise files: eight repositories pin ETHOS by the `http:ethos` table and four of
  them list the two Windows rows (`architecture-publications` and the three film repositories). An
  upgrade by `ethos lane repair-paradigm --pin` replaces that table with the release's bare entry
  (accepted requirement "The paradigm repair declares the ETHOS selection on request"), so the rows
  leave with it. Task 5.4 measured a table written by hand on copies of two of the four
  (`architecture-publications` and `ethos-film`; "Measured"): rows left in place raise no gap or
  refusal, and the lock then names a Windows archive that does not exist; rows removed from the
  table alone make `mise lock` refuse until the lock's Windows entries go too. By 2026-11-28 the
  four had removed both, each in its own repository (read on 2026-11-29). This order, rows before
  the tag, is the design's; the owner asked that Windows leave every governed repository and named
  no order.
- **No reach beyond ETHOS.** The three gap codes that leave and the hook declaration's key grammar
  reach no governed tree (Decisions), and the hook generation does not change. Release assembly's
  new refusal reaches ETHOS's own pipeline alone, which this Change changes with it. A refused
  permission change on a trust anchor keeps its exception type and gains the gap code in its
  message; a change that succeeds is untouched.

A tree on a Windows host has no release to bind. That is the decision itself.

## Measured

In a scratch clone, 2026-11-25 and 2026-11-26. The patch is the code, configuration and test part;
it holds no document.

- The patch, by `git diff --shortstat`, and the source budget, by the repository's budget report
  over the clone, are read on the final tree of the prototype and again at the lane's head (task
  5.2). Final tree: 189 files, 748 lines added, 3,714 removed. On `dev` `39a1a8ffc` it gives product
  84,342 lines (84,888 on `dev`), tests 112,928 (114,303), tools 8,631 (8,910); verdict pass, no
  gap.
- Tests, by `clone-check.zsh` over the whole clone (416 targets, one worker at two-minute cuts): 386
  targets ended, the guards 6 of 6 passed, lint and format clean, and 30 modules did not end inside
  the cut. Two failures, both expected and both in
  `tests/architecture/test_ci_provider_projections.py`: the supply image is rebuilt in the lane
  (task 5.1), and the other needs a `.venv`, which a clone has not.
- The 30 modules, under one host ticket (seven workers, the ticket's own cap; 16 minutes): 762 tests
  passed and 6 failed. The six are four cases of one release-recovery test and two of one
  merge-recovery test; each starts a child that imports the accepted checkout's installed ETHOS
  instead of the clone's source and is refused as a stale runtime build. All six fail the same way
  on the unpatched base in the same environment, so they are a limit of a scratch clone; the lane,
  which installs its own source, judges them.
- The shipped common model, rendered for every repository that uses it: the seven model
  repositories' declarations were compiled through this tree's own compile path and both Forge files
  compared with the files each repository tracks. Byte-identical in 7 of 7. An earlier form of the
  patch failed this in 7 of 7: it wrote `before_script` as a plain field, which moved that key in
  every generated GitLab job, so each repository's tracked file would have differed from the model's
  output and its projection check would have refused it. The model keeps the key in a comprehension,
  where it was.
- Rebased on 2026-11-27 in a scratch copy over the 12-05 stack (`dev` cdb51d469 with the cleanup
  patch and the Python-version patch, which land before this Change): tests 113,568, product 84,479,
  verdict pass; the shared test helper `tests/support/release_legs.py`, which the cleanup patch
  adds, holds the one host set after it.
- Specifications: the retiring edit, over its two commits, removes 32 scenario headings and 98 step
  lines and adds no line (read on 2026-11-28 from the diff of e7792f9d3 and 18f14d9e8); the Change
  then validates strictly; an archive in a copy leaves all twelve specifications valid.
- At the lane's head `a2d65be88`, on 2026-11-28 and 29: the patch, by `git diff --shortstat` over
  `src`, `tools`, `system`, `.config` and `tests` against `e7792f9d3`, is 194 files, 1,088 lines
  added and 3,364 removed; the budget report gives product 84,503 of 90,000 lines, tests 113,809 of
  115,000 and tools 8,847 of 10,000, verdict pass, no gap. The readiness tier passed; the whole
  pre-check passed with no finding (9,345 impacted tests passed and 1 was skipped; the coverage run
  of the changed modules' tests passed 5,691); the full proof is proven with 34 gates and no gap.
- A Mise pin with the Windows rows (task 5.4), on copies of `architecture-publications` and
  `ethos-film` at the commit before each removed its rows, both pinning 0.2.0-beta.11 by the
  `http:ethos` table, with the candidate of that proof served on the host as the next release, which
  has no Windows archive. Both copies gave the same result:
  - Rows left in place, moved to the new release's names with their old checksums: `mise lock` and
    `mise install --locked` pass, because Mise takes the address and the checksum from the table;
    the lock then names a Windows archive that does not exist, which only an install on Windows
    meets.
  - Rows removed from the table alone: `mise lock` refuses to replace the locked 0.2.0-beta.11
    entry for `windows-x64`, and `mise install --locked` then fails, the release not being in the
    lock.
  - Rows removed from the table and the lock's Windows entries of `http:ethos` removed: both pass.
  - `ethos lane repair-paradigm --pin` from a released ETHOS (0.2.0-beta.12; the candidate, a
    development build, only reports the repair) replaces the whole table, its Windows rows with it,
    by the release's bare entry and adds `locked_verify_provenance = true`; it leaves the lock as
    it is.
  - Not measured: what `mise lock` does for the bare entry against a release with no Windows
    archive, which needs a published release. ETHOS itself reads only the bare form when it
    selects a pinned release (read in its pin selection, not run), so a table pin meets no ETHOS
    gap either way.

## Rejected alternatives

- **Remove in the release of 2026-11-28.** The plan that the owner approved on 2026-11-25 ships that
  release as it stands.
- **Several Changes, one per area.** A product path, its tests, its requirement and its hosted leg
  leave together or the tree does not pass between them.
- **Refuse a retention record that names `windows` at once.** It would refuse a tree that passes
  today (R14).

## Risks / Trade-offs

- [A direct edit of accepted specifications is proven by no gate] → the tables list every retired
  scenario with its answer; the independent review reruns the comparison on the commit; the edit has
  a commit of its own; the owner accepts the retired text in person.
- [A POSIX branch was removed with a Windows one] → the test modules that import a changed module
  ran in the clone; the lane runs the whole pre-check, mutants for the protections that keep a POSIX
  reach, and the full proof before the landing.
- [An adopter binds before its Windows rows are removed] → task 5.4 measures a bind with the rows
  left in place; DR-0029's copies run is read before the tag; the maintainer of the governed
  repositories removes the rows, each in that repository's own lane.
- [A repository outside the census compiles a Windows runner against the common model] → DR-0029's
  copies run reads every governed tree that the releasing host can read, before the tag; a tree it
  cannot read meets the refusal at its bind, with the model's own message.

## Migration Plan

The lane is created after the tag of 2026-11-28, on a `dev` that holds the cleanup and the
Python-version patches of the 12-05 batch; its patch is rebased on them. Commit order: the retiring
edit; the product; delivery and CI; tests; the Change's documents; the supply image's binding after
the first push of the lane's proposal ref (the branch `proposal/<lane>` that a lane publishes for
review). Rollback before the landing is the lane's abandonment; after it, a revert Change, since no
state is migrated.

## Review of the retirements

Reviewer: an independent agent reader that had not seen the work, on 2026-11-28. Its comparison
over e7792f9d3..18f14d9e8 names 32 removed pairs, equal to the list above, no added line and no
changed statement. Of its 38 answers, 36 agree with the tables; the two that differed are resolved:

- *An optional archive's declaration is incomplete*: the tables named *An archive lacks one of its
  inventories* as its successor. The reviewer is right: the promise (the incomplete optional archive
  left out, the other platforms published) leaves with the optional legs, and the named scenario
  states the opposite outcome, a refused release. The table now says so.
- *A commit's Windows leg catalogs its archive*: the tables said No. The reviewer is right: the
  macOS and Linux host-conformance legs still catalog their kept archive on every commit run (the
  generated workflow runs the supply-chain session on linux-x64, linux-arm64 and macos-arm64 at
  Python 3.14), as the kept requirement's statement says; no remaining scenario states that
  success path. The table now names the statement.

The reviewer also named two promises that the added requirements keep only in part: reading every
process's command line without starting a child process (the process lister is itself a child
process), and the lister's timeout, which only the statement's bound covers (on a timeout the
observation raises the command timeout before any generation is deleted, read in the code, not run).
Both were named to the owner in the acceptance text, which he approved on 2026-11-28 (task 1.3).

## Open Questions

None for this Change.
