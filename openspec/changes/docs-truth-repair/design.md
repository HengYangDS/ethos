# Design

## Context

`docs/governance/docs-registry.md` ("Semantic Authority And Carrier Boundaries") owns the rule this
change applies: executable behavior and policy are owned by the existing implementation, schema or
native configuration, and every other document "links its owner instead of restating it". The rule
is accepted; what is missing is its application to prose that predates it.

The measured corpus is from 2026-12-10: 98 pages and 2,302 prose paragraphs under `docs/`, searched
for a paragraph carrying a backticked path, file or dotted key that `src/`, `system/`, `openspec/`
or a configuration file owns. 83 paragraphs on 21 pages matched, one of them the superseded
2026-07-08 history page. A match is a signal, not a verdict: most name a path or explain behavior
without copying what the owner declares.

This is the first step of the documentation work the owner asked for on 2026-12-09: make the prose
true before the machine interface changes. Later Changes, not yet opened, are planned to declare the
documentation sets in the profile and to generate the command vocabularies from the product's
catalog; this one edits no declaration.

## Goals / Non-Goals

Goals:

- A passage that would go wrong silently when its owner changes names the owner instead of copying
  its value.
- A reader can still act from the page: the navigation fact it needs stays, and the owner it names
  exists in the tree.
- Dated records and studies keep the literal they recorded.
- The change is local to prose: no behavior, schema, configuration or gate changes.

Non-Goals:

- No gate that detects restatement by matching text. It cannot tell a navigation path from a copied
  set; a decidable check belongs where the sets become declared.
- No regeneration of value vocabularies that a page explains value by value (decision 1).
- No rename, move or merge of pages or directories.
- No edit to `docs/governance/product-design-contract.md`: the lane `work/20261209-kernel-scope`
  changes it now, and the planned contract delta rewrites it.
- No table alignment by hand (decision 4).
- No rewrite of front matter, page state, decision records or research pages.

## Decisions

### 1. A passage restates when it would go wrong silently

The test: if the owner (an implementation, a schema, the gate registry or a configuration) can
change — a value added, a default moved — and the passage would then be wrong with no edit to it
and no gate reporting it, the passage is a second copy.

- Restatement, repaired here: a bare closed list or a default value that the reader could read from
  the owner directly and that the passage adds nothing to.
- Explanation, kept: a passage that says what each value means or what a reader does with it. A
  vocabulary explained value by value still copies the value set; generating it from the product's
  catalog is later work, not a hand edit here.
- Navigation, kept: a path named as the place a reader goes, with no copy of its content.

### 2. The repair names the owner and keeps the purpose

Replace the copied value with its owner, named by path or by requirement title, and keep the
sentence that says what the reader does with it. Link a file when the link resolves from the page;
name a requirement by its title, as the pages already do. Each owner named here was read in the
tree before the edit.

### 3. Twenty-one restatements on thirteen pages

The hit set, read 2026-12-10:

| Page                                               | Hits |
| :------------------------------------------------- | ---: |
| `docs/reference/command-plane.md`                  |   15 |
| `docs/architecture/generated-artifact-topology.md` |   10 |
| `docs/architecture/schema-validation.md`           |    8 |
| `docs/reference/configuration.md`                  |    7 |
| `docs/architecture/adoption-profiles.md`           |    6 |
| `docs/architecture/local-state.md`                 |    6 |
| `docs/guides/ci-guest-host.md`                     |    6 |
| `docs/architecture/gate-runner.md`                 |    4 |
| `docs/guides/independent-verification.md`          |    3 |
| `docs/architecture/distribution.md`                |    2 |
| `docs/architecture/runner-and-mutation.md`         |    2 |
| `docs/governance/docs-registry.md`                 |    2 |
| `docs/guides/release-and-publication.md`           |    2 |
| `docs/reference/ci-operations.md`                  |    2 |
| `docs/governance/evolution-campaign.md`            |    1 |
| `docs/governance/provenance-and-attestation.md`    |    1 |
| `docs/guides/quickstart.md`                        |    1 |
| `docs/reference/integration-and-release.md`        |    1 |
| `docs/reference/operational-roots.md`              |    1 |
| `docs/governance/product-design-contract.md`       |    2 |
| `docs/history/docs-topology-contract-20260708.md`  |    1 |

The first 19 pages hold 80 hits, and each was read against decision 1. Twenty-one passages were
bare copies of a closed list or a default: ten in the first pass, and eleven more found by the
independent review (decision 6). The rest explain, navigate, or explain a vocabulary value by
value — the case decision 1 leaves to generation. The contract page waits for the contract delta,
after the peer lane lands; the history page keeps its literal as the record of what was true on
its date.

The ten of the first pass, by owner:

| Page                                               | Copied value                           | Owner now named                                             |
| :------------------------------------------------- | :------------------------------------- | :---------------------------------------------------------- |
| `docs/reference/command-plane.md`                  | the `continuation` values              | the command-plane "Public Command Plane" requirement        |
| `docs/reference/command-plane.md`                  | the exit numbers                       | `data.exits` of `ethos --help --json`                       |
| `docs/reference/command-plane.md`                  | the result budgets and bounding limits | `src/ethos/result.py`                                       |
| `docs/architecture/schema-validation.md`           | the `lease_state` values               | the workspace-status schema                                 |
| `docs/architecture/generated-artifact-topology.md` | the denied root cache homes            | `src/ethos/contracts/artifacts/topology.toml`               |
| `docs/reference/configuration.md`                  | the tables of `.ethos/release.toml`    | `src/ethos/repository/release/`                             |
| `docs/architecture/gate-runner.md`                 | the kept environment names             | `KEPT_NAMES` in `child_environment.py`                      |
| `docs/architecture/gate-runner.md`                 | the credential classes                 | the class pattern in the same file                          |
| `docs/guides/ci-guest-host.md`                     | the admission ceiling in seconds       | the paradigm's `timeout.admission_seconds` bound            |
| `docs/governance/docs-registry.md`                 | the Markdown ceiling                   | quality "Current Markdown stays within one navigable topic" |

The eleven the review added:

| Page                                       | Copied value                                                | Owner now named                                                 |
| :----------------------------------------- | :---------------------------------------------------------- | :-------------------------------------------------------------- |
| `docs/architecture/local-state.md`         | the `lease_state` values (four listed; the schema has five) | the workspace-status schema                                     |
| `docs/architecture/local-state.md`         | the Lease row's required fields                             | the lane-lease schema                                           |
| `docs/reference/command-plane.md`          | the `host.toml` defaults                                    | `host_admission.py`'s declaration                               |
| `docs/guides/independent-verification.md`  | the `mode` values and their default                         | `profile.py`'s `IndependentVerificationPolicy`                  |
| `docs/reference/operational-roots.md`      | the renewal threshold                                       | no copy; the sentence keeps the behavior                        |
| `docs/reference/operational-roots.md`      | the `[peer_identity]` default                               | no copy; the sentence keeps the behavior                        |
| `docs/reference/configuration.md`          | Taplo's `allowed_blank_lines` value                         | the tool's declared configuration                               |
| `docs/reference/configuration.md`          | the denied root cache homes                                 | `topology.toml`                                                 |
| `docs/guides/quickstart.md`                | the schema-version literal                                  | no copy; the sentence keeps the fact                            |
| `docs/architecture/runner-and-mutation.md` | the `verdict` union                                         | the result schema                                               |
| `docs/architecture/adoption-profiles.md`   | the optional binding file set                               | repository-paradigm "The binding uses only ETHOS-defined files" |

### 4. Tables keep their form

The owner decided on 2026-11-28 that every Markdown table declares its alignment (text `:---`,
quantity `---:`, never `:---:`), that ETHOS owns the rule as one definition in the Docs Registry
with a check reported for one release and a repair command, and that repositories follow at their
rebind with no hand edit before. This change therefore aligns no existing table. Its own new tables
follow the rule.

### 5. Verification runs the four docs gates from the lane's source

The four gates (`docs-registry`, `markdown-links`, `markdown-lint`, `prose`; members of the default
and full sets in `system/gates.toml`) pass on the changed tree when run from the lane's source, with
the main checkout's Node supply named by `ETHOS_NODE_PACKAGE_SUPPLY`, because the lane holds none of
its own. Under the installed runtime `markdown-lint` refuses ETHOS's own format policy
(`format_selection_increment_invalid:.config/checks/format-selection/policy.toml`) for every tree,
the accepted branch's included; that defect is the prerequisite of the documentation work, not this
change's, and this change does not repair it. A text check is not added: it would restate the rule
with a weaker test.

### 6. The independent review

A reader that had not seen the change read the 19 in-scope pages and judged every hit paragraph
against decision 1. Its findings are answered in the pages or here:

- Eleven further bare copies, on pages the first pass read too leniently: repaired and listed in
  decision 3.
- Two named owners were wrong. The `continuation` values are declared in the command-plane
  "Public Command Plane" requirement; the kernel contract states only the derivation and the
  `missing_facts_or_evidence` rule. The Markdown ceiling is the quality floor's, and the paradigm
  declares its default and its bound. Both are corrected in the pages and in decision 3.
- The envelope paragraph and the quickstart still copied the schema version; both leave it to the
  schema now.
- The topology page said the declaration "holds the full set" while its rows report different gaps
  by class; it now says the declaration lists every denied home with the gap it reports.
- The `.ethos/release.toml` bullet no longer names its tables. Kept: a table name is the owner's
  structure, the page keeps the file's purpose and names the module, and the field names in the
  neighbouring bullets sit inside sentences about behavior rather than a closed set.
- Count: the reviewer's narrower token rule counted 76 hit paragraphs on the same 19 pages against
  the 80 measured here, with no page different enough to show an unread paragraph. The figures are
  a dated inventory under the rule in Context, not a census.

## Risks / Trade-offs

- A reader pays one navigation step for a value. That is the cost of no second copy: today the copy
  can already be wrong without a report.
- The line between a bare list and an explained vocabulary is a judgement. The independent review
  reads every hit against decision 1; a passage it judges a restatement is repaired before archive.
- Explained vocabularies keep their copies until they are generated; they can still drift.
- The inventory is dated 2026-12-10 and the tree moves; each page was re-read when it was edited.
- The review widened the change from seven pages to thirteen. Each added repair is the same class
  on a page already in the hit set; none changes behavior, and the same four gates cover them.
- The contract page's two hits remain until the contract delta; they are named here so they are not
  lost.
