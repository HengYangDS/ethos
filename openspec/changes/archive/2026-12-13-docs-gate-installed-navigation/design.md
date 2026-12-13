# Design

## Context

The Docs Registry report validates document metadata, README dispositions, declared normative routes
and command examples. Navigation between *shipped* pages was checked only by
`tests/unit/repository/test_context.py::test_installed_navigation_preserves_required_links_without_source_checkout`,
which stages the wheel's resources from `pyproject.toml` and resolves every link not titled
`source-only` inside that staged set; it also requires a `source-only` link to name its source in its
text. The fast docs gates (`docs-registry`, `markdown-links`, `markdown-lint`, `prose`) do not run
that test, so a change can pass them and fail the full proof, as the Change
`documentation-vocabulary-text` did: two links from `docs/governance/docs-registry.md` to decision
records that the wheel does not ship.

## Goals / Non-Goals

**Goals.** One check inside a fast docs gate reports every required shipped link that an installed
reader cannot follow, and every `source-only` link that does not say it is one. The report names the
page and the href, in the `required_gaps` list the registry already uses. The check has one owner
afterwards; the test that held it is retired.

**Non-Goals.** No new gate id; no change to what the wheel ships; no obligation on an adopter whose
package ships nothing below ETHOS's resource root; no change to what `source-only` means.

## Decisions

### D1. The Docs Registry owns the check

The registry already reports whether documentation routes resolve; an installed-navigation gap is the
same property over the shipped subset. Placing it in the registry report means every consumer — the
fast docs gates, the full proof, a single-gate run — sees it without a second gate declaration. The
check lives in its own module, `src/ethos/repository/registry/docs/installed.py`, with one public
function; `health.py` adds its gaps to `required_gaps`. The navigation test in `test_context.py` is
retired in the same change, so the property has one owner; its staging helper stays for the tests
that read policy bytes from a staged package.

*Alternative:* a new `installed-navigation` gate whose command is the existing test. Rejected: a
second declaration of one property, a slower check (the test copies a staged package), and the fast
docs gates would still have to be told to include it. `tool-survey` found no Skill or CLI that
resolves links against a wheel's shipped set; lychee, behind `markdown-links`, resolves them against
the checkout, which is the false pass this change closes.

### D2. The shipped set is the wheel's own declaration, read in one place

The check reads `[tool.hatch.build.targets.wheel]` in `pyproject.toml`: the `packages`, whose own
files ship under the package name, and the `force-include` table, which places repository files and
directories. The part of each that lands below `ethos/resources/` (`WHEEL_RESOURCE_ROOT`) is the
shipped set. A link target exists when a shipped entry holds it on disk, or when it is a directory
that holds another shipped entry. Pages are the tracked Markdown files in that set.

`ethos.repository.release.resources` becomes the one reader of the wheel table in `src/`. The check
reads the shipped set through it, the test selector reads the `force-include` table through
`wheel_carried`, and the gate-input key reads the wheel's source paths through `wheel_sources`; the
selector's own wrapper, `carried_paths`, is removed. The delivery acceptance tool
(`tools/ci/delivery/acceptance/effect.py`) keeps its own read: it checks a built wheel against the
declaration from outside the product.

*Alternative:* check every page under the documentation root against the tree. Rejected: that is what
`markdown-links` already does, and it is the check that gave the false pass.

### D3. Silence where the product ships nothing

A repository whose package places nothing below ETHOS's resource root reports no gap, so a governed
adopter is never asked to declare a wheel. Where the declaration places pages there, a link whose
target is not shipped is a gap unless it carries the `source-only` title, which keeps its current
meaning: it explains ETHOS development and is not a required installed input. Such a link names its
source in its text, so an installed reader knows it will not open. The rule moves from the test and
now reads the whole link text, so `[**source** plan](… "source-only")` passes where the test, which
read only the first text token, refused it.

### D4. Links are followed as an installed reader follows them

A link is decoded, loses its fragment and query, and is relative only when it has no scheme, as in
the registry's own route check. It is followed from the page's place inside the installed package,
so a link that leaves the resource root and enters it again resolves, and one that ends outside the
root does not. Each gap reads `installed_navigation_unresolved:<page> -> <href>` or
`installed_navigation_unlabelled:<page> -> <href>`, the page relative to the resource root. A
manifest or a shipped page that cannot be read or parsed yields `installed_navigation_unknown:<path>`
instead of an exception, so `ethos status` and the gate keep reporting.

### D5. The gate's input statement names the declaration

`src/ethos/contracts/gate-inputs.toml` states what each provider reads, and a reused gate result is
keyed by those paths. The `docs-registry` statement adds `pyproject.toml`, because dropping a shipped
page from the declaration changes the verdict without touching any Markdown file. A test runs the
provider as another build, which selects no product path, and requires that it opens nothing outside
its statement. The gate's `dimensions` add `installed-navigation`; its `required_for_paths`, which
decides whether the gate applies to a repository at all, is unchanged.

## Risks / Trade-offs

- **A shipped link to a page the wheel omits becomes a refusal in the fast docs gates.** That is the
  intent; a page that must be reachable is shipped, and a page that only explains development carries
  `source-only`.
- **The model of the wheel is computed, not built.** The check maps `packages` and `force-include`
  instead of copying a package. It keeps one source per place, the carried table's over a package's,
  and it does not model `only-include`, `include`/`exclude`, `sources` or the build hook's staged
  files. ETHOS's declaration uses none of these for documentation; the packaged-resource tests in the
  full proof still build the real wheel.
- **Cost.** The registry reads one declaration and parses the shipped Markdown pages, 25 today; the
  check adds no process start.
