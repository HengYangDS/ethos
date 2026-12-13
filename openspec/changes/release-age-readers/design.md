# Design

## Context

The owner's decisions behind this Change:

- 2026-11-19: a repository writes its own release age; the exemption list is a mechanism that each
  repository configures, and the base names nothing of any repository; before 0.2.0.
- 2026-11-28: no governed repository waits for a new ETHOS release; ETHOS ships that as its own
  default, and a repository may declare otherwise.
- 2026-11-30: the four requirement texts of `specs/repository-paradigm/spec.md`, with decision 8's
  three choices, are approved, and a repository's own age has no lower bound, zero included.

What exists:

- Four resolvers hold a native age and a native exemption list (read on 2026-11-25 from each tool's
  documentation): Mise (`[settings] minimum_release_age`,
  `minimum_release_age_excludes`), uv (`exclude-newer`, `exclude-newer-package`), npm
  (`min-release-age` in days, `min-release-age-exclude`), Renovate (`minimumReleaseAge` at the root,
  in `packageRules` and under `vulnerabilityAlerts`).
- The fleet on 2026-11-26, twelve checkouts on the releasing host, read by a probe with prototype
  draft 5 (`hook-probe-20261126-draft5.out`; its thirteenth heading, `ethos-supply-move`, is the
  supply prototype, not a checkout): five conform; seven have gaps. aigw-cli has two (npm; its
  Renovate policy uses JSON5 syntax), dmgr one (uv holds no age), ETHOS two (uv; npm), and four more
  one each for npm. The five repositories that track `package-lock.json` (aigw-cli,
  openai-responses-proxy, architecture-publisher, architecture-publications, filmkit) hold a one-day
  age then, as `min-release-age=1` in the paradigm's npm carrier, which their Mise `[env]` binds as
  npm's user file: their gap is one of form, not of missing protection. One exemption is shown:
  openai-responses-proxy's Renovate policy lets a fix for an advisory skip the age. Not read:
  governed repositories that live only on the private forge; any user-level file.
- openai-responses-proxy carries a tool of its own with tests: one declaration in the Mise file, the
  other three filled from it and checked; its paths are its own layout's.
- No tool holds an exact ETHOS pin: on 2026-12-13 Mise 2026.12.6 with a 24-hour age accepted both
  pin forms (`github:` and `http:`) of a release under three hours old in a dry run, while it hid
  that release from a resolution it made itself; one hosted run installed an `http:` pin 62 minutes
  after publication under a declared 24 hours. A new ETHOS release is held today only by how each
  session reads its repository's age.
- The product has the paradigm's reporting obligations, the paradigm repair with its planner, and
  each tool's declared carrier. It has no reader of an age. Its own Mise runs are `install --locked`
  (grep of `src/ethos/adapters/toolchain` and `adapters/repo/runtime`, 2026-11-26): they choose no
  version.

## Goals / Non-Goals

Goals:

- One value a repository, read from where the repository already writes it.
- Each resolver in use holds that value where that resolver reads it; a difference is named with its
  repair, and the repair that can be derived is derived when its keeper asks for it.
- An exemption is visible at review, and the base holds none.
- A tree that passed before the release that ships this still passes, and every invocation of today
  plans what it planned.
- A new ETHOS release waits for nothing unless the repository declares a wait, and a declared wait
  is shown and said to hold nothing.

Non-Goals:

- A floor on a repository's own value: the owner decided on 2026-11-30 that there is none, zero
  included.
- A reason or an end date on an exemption entry. The native lists hold neither (decision 5).
- A refusal. Arming is a later Change, after 0.2.0 (decision 6).
- A nested lock (di-effect holds one). Only the root module of each kind is read.
- Settings outside the repository's tracked files: a user-level file, an environment variable of a
  host or of a hosted runner (Mise documents `MISE_MINIMUM_RELEASE_AGE`).
- A resolver without a native age: Go modules (the paradigm has a `go` module row; Go has no such
  setting), and supply that is pinned by digest and moved by hand (container images, CI actions).

## Decisions

1. **The repository's value is its Mise line, written `<N>h`. The paradigm holds the default that
   uv, npm and Renovate are compared with; Mise's own default covers Mise.**
   - **Rests on:** no Mise-line gap arose in any of the twelve checkouts (the probe of 2026-11-26
     `hook-probe-20261126-draft5.out`, which prints gaps and not values); the fleet's files hold
     `24h` (read 2026-11-25 in Mise's documentation); every governed repository holds a Mise
     configuration once it selects ETHOS through Mise; by Mise's documentation a configuration with
     no line gets 24 hours from Mise itself (not confirmed by a resolution run).
   - **Considered:** a parameter in `rules.toml` or a new file: a carrier that no resolver reads,
     and an older selected runtime's repair deletes a table it does not know. Reading Mise's other
     duration forms (`3d`, `1w`, a date): a grammar for forms that no repository writes. The repair
     writing the Mise line where none is held: the base's default would then bind Mise too, at the
     price that the repair writes a repository's own value for it.
   - **Chosen because:** no new carrier, and every runtime already reads past the line. The paradigm
     gains one value, `[toolchain] release_age_hours = 24`. A value not written as `<N>h` (`3d`,
     `90m`, a date, a number) is the ONE gap of its repository until its author rewrites it: nothing
     else is compared, and no repair ever writes the Mise line.
   - **Zero:** a repository that declares `0h`, or `0s` which is the form Mise documents for no age,
     chose no age: the other resolvers owe no line and none is compared (cases
     `…declares_no_age_owes_no_line`). Zero also ends the NAMING: at zero no other carrier of the
     resolver kinds is read, so a manifest it cannot read is not named either, and the zero line is
     the one line that takes a repository out of the armed rule (decision 6). The value in force is
     shown only as its Mise line and not as a key of the report. Considered: lines that say zero
     (`"0 hours"`, `npm_config_min_release_age = "0"`), and lines that say nothing; uv's reading of
     `"0 hours"` is not measured. A repository's own value counts only as the Mise line: aigw-cli,
     which holds its zero in Renovate's root, declares it in its Mise file or is held to the
     default.
   - **Applies to:** the paradigm's declared Mise carrier (`.config/mise/config.toml`) and no other
     Mise file. A repository without that file takes the default and runs npm outside Mise, so
     npm's age is named and nothing creates the file: a tracked Mise file hands the toolchain's
     verbs to Mise (case `…npm_outside_mise_is_named_and_no_mise_file_is_created`). The root names
     that the paradigm already names as rivals of that carrier (`.mise.toml`, `.tool-versions`,
     `mise.toml`) are not read.
2. **A resolver in use is compared where it reads its settings, as text in one form.**
   - **In use:** a repository uses uv or npm when it tracks that module's root lock (`uv.lock`,
     `package-lock.json`), and Renovate when it tracks the paradigm's declared policy file. A
     manifest without a lock owes nothing; Mise is never a gap for holding no line.
   - **Where:** uv in the file that the Mise `[env]` binds as `UV_CONFIG_FILE`, else in the
     manifest's `[tool.uv]`. A root `uv.toml` is not read (case
     `…root_uv_settings_file_is_not_read`): uv reads it before the manifest's table (measured
     2026-11-26 with the locked uv 0.13.8), but
     the paradigm admits no such root entry and its root catalog refuses a tracked one, whose repair
     leaves the manifest as uv's place; an untracked one is the developer's own. npm in
     the Mise environment itself, `[env] npm_config_min_release_age`: npm reads its environment
     before every configuration file, so the value binds every npm that runs under Mise, and a
     developer's own `~/.npmrc` (registry, token, proxy) is still read for everything else (measured
     2026-11-26 with npm 12.2.3 and a temporary home that held its own `~/.npmrc`: its keys read,
     and `min-release-age = 0 ; overridden by env`). No npm file is read for the age, the paradigm's
     npm carrier included: a file that `NPM_CONFIG_USERCONFIG` binds, a project `.npmrc` and the
     global file all rank below the environment (measured the same day: a project value of 3 and a
     global value of 5 each read 1 under the environment's 1). Considered: binding the paradigm's
     npm carrier as npm's user file, the earlier draft; rejected after review 1 of the supply lane
     (S1): the binding stops npm from reading each developer's `~/.npmrc`, and `npm login` then
     writes its token into the tracked carrier. Considered: a root `.npmrc`, which npm reads unbound
     and ranks above the user and global files; rejected because any exported
     `NPM_CONFIG_MIN_RELEASE_AGE`, a developer's or a runner's, overrides it, while Mise sets its
     `[env]` after the inherited environment. Renovate at its root key.
   - **`[env]`** is read as one table. Written in another form (an array of tables, a string) it is
     one gap that names `env`, and no resolver is compared until it is rewritten.
   - **A binding** is read in the form `{{config_root}}/<path>`, each part of `<path>` plain: ASCII
     letters, digits, `_` and `-`, with dots only leading or inside, and not `.git` in any case; a
     `.` part before the last is skipped. A binding in any other form (an absolute path, `..`, `~`,
     a template, a shell variable, a name Git takes for `.git`) is one gap that names the binding;
     the file it names is not read and the binding is never overwritten.
   - **Form:** the value is compared as text. uv and Renovate hold exactly `"<N> hours"`; npm
     exactly the TOML string `"<N/24 rounded up>"` at that exact lower-case key. A number (`1`), a
     boolean (`false`, which Mise reads as unsetting the name), a table or another text (`"1.5"`) is
     a value in another form: its gap carries no value and the fill leaves it. Any other spelling of
     `npm_config_min_release_age` or `npm_config_min_release_age_exclude` in `[env]` is one gap that
     names it for removal and is never filled: npm reads its environment names in any case and takes
     the spelling set last (measured 2026-11-26 with npm 12.2.3, both orders), and Mise exports both
     spellings of one table with no stated order (measured: both exported). Mise sets its `[env]`
     after the inherited environment, so a developer's exported `NPM_CONFIG_MIN_RELEASE_AGE=0` reads
     `1` under Mise's exported value (measured). An equal age in another form (`"1 day"`, `"PT24H"`,
     a date) is a gap, and so is a LONGER age in the same form (`"168 hours"`,
     `npm_config_min_release_age = "7"`): a repository has one value. Rests on: the fleet's
     conforming settings hold that form (the probe of 2026-11-26). Considered: parsing each
     resolver's duration forms, three grammars for forms the fleet does not write; a longer age
     conforming, rejected because the value would then be a floor in effect while the design says
     one value, and a repository that wants a longer wait writes it as its Mise line.
   - **A gap that the repair can fill** carries its value after the key (`<carrier>:<key>=<value>`,
     the form that the record-binding obligation already uses). A gap whose held value is in another
     form carries none.
   - **Limits, said in the guide:** a per-tool Mise age and Mise's other configuration files are not
     read; an `[env]` variable other than npm's two that sets a resolver's age (`UV_EXCLUDE_NEWER`)
     is not read; npm's exclusion value that is not text is not shown and names no gap; a carrier
     path that holds a colon is not supported (the gap's key follows the first colon).
3. **The fill is asked for. It writes an absent line or one in its own form, never a value that an
   author wrote in another form, and it names uv's relock as its follow-up.**
   - **Rests on:** a reading of `adapters/mutation/paradigm_repair.py`: `ethos lane repair-paradigm`
     hands every gap of the report to the planner, armed or reported, with a pin move's gaps first.
     A handler in the default table would therefore ride every run of the command from the day of
     shipping, a bump included. And a measurement (2026-11-25, ETHOS's tree, the locked uv
     0.13.8): once uv's line is written, `uv lock --check` and `uv sync --locked` exit 1 until the
     lock is rewritten.
   - **Considered:** a default handler (rejected: it changes what today's invocations write, and a
     bump would leave a lock stale). The repair running the relock itself (rejected: the product's
     repair writes carriers and names commands; the pin move already names `mise lock` as its
     follow-up because "Mise writes the lock", and uv writes its own; a resolver run inside the
     repair is a new kind of effect, with network access). Shipping the check without the fill
     (rejected: the arming release must hold the repair, and ETHOS and dmgr have lines to write
     now). A command of its own (one more entry in every table that restates the catalog).
   - **One mechanism for every reporting obligation:**
     `ethos lane repair-paradigm --fill <obligation>` (repeatable) adds the repairs that an
     obligation offers only on request (`ON_REQUEST`, one table in the paradigm's repair module); an
     obligation that offers none is refused before any plan (`repair_fill_unknown:<id>`, a command
     case). Considered: one switch per obligation (`--fill release-age`, the prototype's first
     form), rejected because the CI paradigm's Forge-literal rewrite has the same need (it changes a
     runner selection, so it is asked for too) and every switch is one more entry in each table that
     restates the catalog.
   - **Chosen because:** `--fill release-age` adds the handler through the planner's `requested`
     parameter, as `--pin` adds the pin move. Without the switch the plan has no release-age edit
     and no follow-up (case `…fills_what_it_can…`, and the runs below). With it: uv's line where it
     is absent or holds `"<M> hours"`, with the follow-up `mise --cd <repo> exec -- uv lock`, so
     that uv reads a settings file that Mise's `[env]` binds; npm's `[env]` value where it is
     absent or holds the text of whole days. The switch fills EVERY resolver in use at once; a
     keeper who wants one edited asks for the preview and edits by hand. The preview's next action
     repeats the switch. Renovate's policy and the Mise line are their authors'.
   - **What the fill writes for an adopter:** it edits a tracked file with LF line endings, ending
     in one, that no link leads to, and creates none: which new paths a repository admits is its
     prewrite's to decide, and the root catalog refuses a root `uv.toml` that a binding may name
     (independent reading of round 5). The one repository of the fleet that binds a uv settings
     file tracks it (openai-responses-proxy, read 2026-12-13). A replaced line keeps its comment
     (case `…the_fill_writes_its_line_and_nothing_around_it`); the shared TOML writer drops blank
     lines at the end of the file and writes the line it replaces without its indentation. It
     never replaces a date, a duration or a value in another form, or a binding in another form.
     Any other carrier is asked of its author by hand: a table the writer cannot set in place (an
     inline table, a dotted key), a byte-order mark, CRLF, no final newline, an absent file, or a
     file a link leads to (cases `…unwritable_text_is_left_to_a_hand_edit`,
     `…linked_carrier_is_never_edited`). The plan reads a carrier's text only from a regular file
     that no link leads to; any other is unread and its gap stays reported, and the fill writes
     nothing for a file it finds gone (`test_paradigm_carrier_read.py`). The reports' shared reader
     reads only a regular file too, so a pipe at a carrier's path is unread instead of waited on.
   - **Applies to:** `ethos lane repair-paradigm --fill release-age`, with or without `--pin`.
     dmgr's lock was last written on 2026-06-28 (its copy's log, 2026-11-26); its relock belongs to
     its keeper's lane, which asks for the fill there.
4. **A carrier that cannot be read is named unread and is never filled. A carrier that the working
   tree holds and the index does not is not absent.**
   - **Rests on:** the fleet's standing rule that nothing which fails to read is taken as absent.
   - **Chosen because:** a tracked carrier that is gone from the working tree, is not UTF-8 or does
     not parse yields one gap that names the carrier alone ("restore a readable …"); it carries no
     value. An unread Mise file is its repository's only gap: nothing else is compared.
   - **Present and untracked:** a carrier file that the working tree holds and the index does not is
     named with the repair "track <carrier>, so its release age is read"; the reader reads none of
     its text and the fill neither shows nor edits it, so a preview never prints its lines and no
     fill overwrites a binding written there. This holds for every place a resolver reads from the
     working tree: the declared Mise file (which also holds npm's value), a bound uv settings file
     and the manifest itself (three places, each with a case). Only a path that is neither tracked
     nor present is absent. Renovate is the exception by its own reading: it reads its policy from
     the repository's committed tree, so an untracked policy is neither compared nor shown (one
     case).
   - **A link:** Git tracks a link, not the text it leads to, which another clone need not hold, so
     no carrier is read through a link, tracked or not; the repair asks for a tracked file in its
     place (cases `…linked_carrier_is_never_edited` and
     `…tracked_link_is_read_as_a_link_never_through`).
   - **Limits:** a binding into a submodule and an ignored path are each asked to be tracked, and
     Git's own refusal names the cause. A bound name that differs from the tracked one only in
     letter case, on a disk that ignores case, is asked to be tracked too; Git adds it without a
     refusal and keeps the tracked spelling, so the gap stays and names the spelling the binding
     uses. A binding to a root `uv.toml` that is absent asks for the file, which the root catalog
     then refuses: two gaps, which end when the binding names a file under a directory. A checkout
     without links (`core.symlinks=false`) holds a tracked link as a file of its target's path, so
     the gap names that file's form, not the link. The fill writes LF where the paradigm's `eol=lf`
     attribute holds; where another obligation reports it missing, a checkout may rewrite the line
     endings.
   - **Renovate:** the paradigm's declared carrier is `renovate.json5`. The product reads the JSON
     subset of JSON5; a policy that uses JSON5-only syntax is named with the repair "write … in the
     JSON subset of JSON5". Considered: a JSON5 reader (a dependency of the runtime, or a grammar of
     our own, for one file of the fleet); asking nothing (an unread policy would pass as
     conforming). aigw-cli's policy was that file on 2026-11-26.
5. **The exemption mechanism is each resolver's native list, written in the repository. Taken by the
   release lead alone, on the owner's direction that the base gives the mechanism and each
   repository configures it.**
   - **What the base adds, plainly:** the four lists exist without ETHOS. The base adds no syntax
     and no entry. It admits the lists (an entry is no rival rule and no gap), reads them where it
     compares the age, and shows them in the paradigm report under `release_age_exemptions`. One
     exemption of one package is written once, in the list of the resolver that needs it, in that
     resolver's syntax.
   - **Considered:** one list in a form of the base's, filled into the four native lists. Rejected
     for its true cost, not because the base would own entries (it would own only the form): a fifth
     syntax, a projection to keep in step with four tools' own rules of what an entry may name (a
     Mise backend id, a uv package, an npm pattern, a Renovate rule), and a second place where an
     entry can disagree with the native one. Considered: a reason or an end date for each entry; no
     native list holds either, so it needs that fifth carrier. A check that an exclusion names an
     advisory: it needs an advisory source at review time.
   - **Where a list is read:** where the age is compared, and nowhere else. An unread Mise file (not
     TOML, untracked, `[env]` in another form), a declared zero and a Mise value not written `<N>h`
     show no entry of any resolver; a resolver's list is read only when the repository uses that
     resolver (its root lock is tracked) and its binding is in the form the product reads; an
     untracked carrier shows no entry (cases).
   - **The key:** always present; a resolver without an entry is left out. Mise's entries as
     written; uv `name=value` sorted by name; npm's `[env] npm_config_min_release_age_exclude` split
     at each blank line, as npm splits an environment value (measured with npm 12.2.3: `"a\n\nb"`
     reads as two entries); Renovate EVERY nested `minimumReleaseAge` by its own path in the policy
     (`packageRules[0]=3 days`, `vulnerabilityAlerts=0 hours`, a manager block alike), any age,
     without what the rule matches. The key shows what was read: a carrier that a gap names unread
     may hold entries that the key does not show (aigw-cli's advisory exemption on 2026-11-26), and
     that gap stands in the same report.
   - **Applies to:** tracked files. An exemption at a host's user level is invisible to the
     repository's review and to hosted runners; the guide says where an exemption belongs.
   - The owner sees this paragraph with the requirement's English, as the same showing.
6. **The release that ships this changes no verdict and no plan.**
   - **Rests on:** DR-0035:42-43, which states a condition: a rule that enters in the reporting
     state and changes no verdict is not a new rule of the freeze. Shown by the report-level case (a
     tree with a gap and an exemption keeps verdict `pass`, `required_gaps` empty, `next_action`
     empty) and by the runs below. DR-0029:46-48 (R14): a rule arms only in a release after one that
     reported it, and that release ships its repair. DR-0029:65-66 with DR-0035:42-43: an armed rule
     changes verdicts, so arming waits for 0.2.0. The law leaves no alternative to weigh.
   - **For the arming Change:** these gaps have no repair that the product writes, so the obligation
     cannot arm whole: Renovate's root key, a Mise value not in `<N>h`, a value or a binding in
     another form, an unread carrier, a policy outside the JSON subset.
   - **ETHOS's own tree** already holds the age in every carrier this Change compares: the Mise
     line `24h`, uv's `exclude-newer = "24 hours"` in `pyproject.toml` and npm's
     `[env] npm_config_min_release_age = "1"` (read 2026-12-13). So when this Change lands ETHOS's
     tree reports no release-age gap.
7. **No line of `ethos status` in this Change.**
   - A reported gap travels in the audit's paradigm report and in `repair-paradigm`'s preview; no
     line of the bounded status summary names it. That is how the three reporting obligations of
     today are shown. A status line for reported gaps belongs to all of them and to a Change of its
     own.
   - Keepers learn by the changelog entry and by the copies run, which counts every gap code a tree
     (DR-0029:64). So "a repository that writes none takes the base's default" holds for uv and npm
     only once its keeper has run the fill; until arming nothing makes them.
8. **ETHOS's own release is a floor parameter that starts at 0, in seconds, shown and holding
   nothing.**
   - **The form:** `supply.ethos_release_age_seconds`, a floor row of the paradigm's parameters with
     default 0, unit `seconds` and bound 604,800 (seven days). The parameter model admits a default
     of 0 for a floor row only, which means no floor; every other default stays positive, which is
     what the model holds today. A repository's own value goes in `rules.toml` like any parameter.
     The approved sentence on a floor row starting at 0 is carried by the scenario "A floor row
     starts at 0", so the requirement's text stays as it is and within OpenSpec's length.
   - **Considered:** a plain parameter, where a longer wait needs a reason and is listed as a
     deviation; rejected because a longer wait is stricter, not looser, so a reason buys nothing.
     ETHOS written into a resolver's exemption list as the base's default: rejected because no
     resolver holds an exact pin (Context), so the entry would be a line that does nothing, and the
     base would hold an entry, which decision 5 excludes. Refusing the declaration until ETHOS can
     hold a release: rejected because the owner's confirmed reading lets a repository declare
     otherwise, and a refused declaration leaves it nowhere to write.
   - **Seconds and seven days:** every other duration parameter is in seconds; this is not the
     repository's release age of decision 1, which is written in hours for the resolvers. Seven days
     is one weekly release; a repository that wants to stay further behind does not move.
   - **Shown, holding nothing:** ETHOS does not know when a release was published (the release
     archive records no time, and the pin move asks no forge), so a declared wait cannot hold a
     release yet. `repair-paradigm` shows the value, and a value above 0 adds a reporting obligation
     that says it is shown and holds no release; the verdict does not change. Its repair is the
     author's choice, to keep or remove the declaration, and nothing fills it. Holding a release by
     the declared wait is a later Change, after 0.2.0.

## What each day changes, a carrier

Day of shipping (a repository selects the release; nothing is refused, and the command's ending
changes for a reader who follows it):

- The paradigm report gains `release_age_exemptions` and, in seven of the twelve checkouts (draft
  5's probe), reported gaps. Verdict, `required_gaps` and `next_action` do not move.
- `repair-paradigm` without the switch writes what it wrote: no release-age edit and no follow-up.
  Runs on 2026-11-25 and 2026-11-26 with a preview script, with the switch and without (outputs
  kept locally): on a copy of dmgr at `513211af9` the
  shown `data` is equal for the product at `3c6260017` and for the prototype, plain and with
  `--pin`; the full payload gains the one reported gap (+193 bytes, its `report_only` entry). What a
  reader who follows `next` sees changes: a tree whose only gaps are release-age ones ends
  `report_only` and `continue` with an INSTRUCTION that names the request where it ended
  `conforming` and `done` (ETHOS's tree, `ethos-plain-unasked.json` against
  `ethos-proto-unasked.json`). That instruction is the request itself
  (`ethos lane repair-paradigm --fill release-age --json`, its preview), never a hand edit;
  whoever follows it asks for the fill, and the consent is the preview's diff and the lane's
  prewrite admission. No edit and no action happen without that request. What the copies run makes
  of `continue` is read before the first tag that ships this.

Day a keeper runs `repair-paradigm --fill release-age --apply`:

| Carrier           | What is written                                                                        | What holds until the follow-up                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ----------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Mise line         | nothing, ever                                                                          | nothing                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| uv's setting      | `exclude-newer = "<N> hours"` where absent or `"<M> hours"`                            | `uv lock --check` and `uv sync --locked` exit 1 with uv's own message; `uv sync --frozen` runs. `uv lock` then adds two lines to the lock (a placeholder `exclude-newer` and `exclude-newer-span`) and moved no version in ETHOS's tree (122 packages). A lock that holds a release younger than the age would be resolved back to an older one, and against an index that publishes no upload time the resolution is expected to fail until the package is exempted: neither measured (no such lock at hand; my knowledge of uv's settings reference, not read today). Before a keeper outside ETHOS is asked for the fill, one relock runs against the private Forge's index (Migration Plan). |
| npm's value       | `[env] npm_config_min_release_age = "<days>"` in the declared Mise file, never created | nothing: npm under Mise's environment reads the value before every npm file, and a developer's own `~/.npmrc` is still read (measured 2026-11-26 with npm 12.2.3)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| Renovate's policy | nothing, ever                                                                          | nothing                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |

On the dmgr copy with the switch: one more repaired gap
(`pyproject.toml:tool.uv.exclude-newer=24 hours`), the action `uv lock`, and the next action
`ethos lane repair-paradigm --fill release-age --apply --json`; nothing else differs (draft 4 and
draft 5 alike). On ETHOS's tree at `cdb51d469`, draft 5: two edits, `pyproject.toml` (uv's line) and
`.config/mise/config.toml` (npm's value), and `uv lock`. The `--pin` runs were of a build that is no
release (its own `distribution_version`), so no pin moved in them; that a real pin move carries no
fill is by construction (`_asked` in `paradigm_repair.py`: the handler is added only when the
request asks for it) and is a reading, not a run. The lane case
`…pin_and_a_fill_are_one_edit_and_relock_in_order` asks for both switches at once and asserts the
order of the follow-ups (`mise lock` before uv's relock) and one composed edit of the Mise file.

## Risks / Trade-offs

- The shared sample tree of the tests gains the uv line; `tests/support/governed_repository.py` uses
  it, so only the whole suite settles that change. Runs on 2026-11-25 and 2026-11-26, outputs kept
  locally: the release-age, repair and report modules, 177 passed; the release-age and command
  modules, 61, with the two `--fill` cases; earlier, the contracts tests and four architecture
  tests, the gap registry among them; Ruff with the repository's configuration is clean on the
  changed files. The clone check of 2026-11-25 left 19 modules unfinished inside its two-minute cut,
  on the patch of that day, not on this one; they need the lane's pre-check under a ticket.
- Mise's default and the base's coincide today and may part with a Mise release. A keeper's
  `mise lock` in a checkout whose configuration Mise does not trust ignores the repository's line
  and uses Mise's default or the user's setting (Mise's documentation; not run).
- Not measured: that Mise reads `0h` as zero (`mise settings get` echoes any text; `0s` is the form
  Mise documents for no age); uv's forms other than `"<N> hours"`; a relock that moves a version
  back or fails on an index without upload times; Renovate following `extends` (the root key is owed
  beside it, and an age a preset sets is not shown).
- Size: the prototype added 344 product and 475 test lines on 2026-11-26. On the lane's first base
  the enforced counts were 86,448 of 90,000 product and 119,225 of 120,000 test lines (budget
  report, 2026-12-13), 775 lines of room for tests. DR-0043 then moved the test ceiling one step to
  125,000, with this lane named among those to come. At the head before the archive the enforced
  counts are 86,933 of 90,000 product and 119,960 of 125,000 test lines (budget report, 2026-12-13
  22:5x); the tests reuse the shared sample tree.

## Migration Plan

One Change, one lane, for the frozen beta of 2026-12-26, whose cut is 2026-12-17: the prototype's
patch redone on the current `dev`, the added requirement, the guide's paragraph on where an
exemption belongs and on the limits above, the changelog entry. Lane tasks that the prototype does
not hold: the repair sentence of a fillable gap names the request (`ethos lane repair-paradigm
--fill release-age`) and not a hand edit; the request's flag in the catalog's restated tables and in
`tests/fixtures/next-golden.json`; one reader for a TOML carrier (`release_age.py` holds a second
one beside `gap.py`'s, whose sentence "absent or unreadable declares nothing" is the opposite of
decision 4); one resolution run that shows Mise's own default, and the lowest Mise version in the
fleet that has it; one
relock with `exclude-newer` against the private Forge's package index in a copy, by the release
lead, before a keeper outside ETHOS is asked for the fill. No governed repository must change on the
day of shipping. Who writes the lines: ETHOS by hand in its supply lane, before the product ships
the fill; dmgr through its keeper's lane; the five npm repositories through their keepers' lanes,
each in this order: run the fill (it adds `[env] npm_config_min_release_age = "1"`); delete
`NPM_CONFIG_USERCONFIG` and its lower-case alias `npm_config_userconfig = false` from `[env]`;
delete the carrier's `min-release-age` line, and delete the carrier `.config/npm/npmrc` itself when
nothing else is left in it (three of the five hold that line alone; aigw-cli also holds a `registry`
line and openai-responses-proxy a `registry` and a `loglevel` line, which then go to an `[env]`
value each or stay in the carrier, now read as a project file only if the keeper moves it to the
root). No obligation reads the carrier or the binding: the paradigm's npm tool row only names
`.npmrc` at the root as a rival name (`repository/paradigm/names.py`). openai-responses-proxy's
filler tool writes the `[env]` value instead of the carrier line. The changelog entry of this Change
carries these steps, and the release lead gives the maintainer of the governed repositories the
state and the date when this Change lands; di-effect reported conforming on 2026-11-26, and its
maintainer was told the uv form on 2026-11-25. Until this design converges, other maintainers are
given state and date only.
