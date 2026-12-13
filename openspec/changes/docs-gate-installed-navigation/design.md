# Design

## Context

The Docs Registry report validates document metadata, README dispositions, declared normative routes
and command examples. Navigation between *shipped* pages is checked only by
`tests/unit/repository/test_context.py::test_installed_navigation_preserves_required_links_without_source_checkout`,
which stages the wheel's resources from `pyproject.toml` and resolves every link not titled
`source-only` inside that staged set; it also requires a `source-only` link to name its source in its
text. The fast docs battery does not run that test, so a change can be green there and red in the full
proof, as C10 was.

## Goals / Non-Goals

**Goals.** One fast check, inside a gate the battery already runs, reports every required shipped link
that does not resolve inside the shipped set, and every `source-only` link that does not say it is
one. The report names the page and the href, in the `required_gaps` list the registry already uses.
The check has one owner afterwards; the test that held it is retired.

**Non-Goals.** No new gate id; no change to what the wheel ships; no obligation on an adopter whose
package ships nothing below ETHOS's resource root; no change to what `source-only` means.

## Decisions

### D1. The Docs Registry owns the check

The registry already reports whether documentation routes resolve; an installed-navigation gap is the
same property over the shipped subset. Placing it in the registry report means every consumer — the
fast battery, the full proof, a single-gate run — sees it without a second gate declaration. The check
lives in its own module, `src/ethos/repository/registry/docs/installed.py`, with one public function;
`health.py` adds its gaps to `required_gaps`. The navigation test in `test_context.py` is retired in
the same change, so the property has one owner; its staging helper stays for the test that reads
policy bytes from a staged package.

*Alternative:* a new `installed-navigation` gate whose command is the existing test. Rejected: a second
declaration of one property, a slower check (the test copies a staged package), and the fast battery
would still have to be told to include it.

### D2. The shipped set is the wheel's own declaration

The check reads `[tool.hatch.build.targets.wheel]` in `pyproject.toml`: the `packages`, whose own
files ship under the package name, and the `force-include` table, which places repository files and
directories. The part of each that lands below `ethos/resources/` (`WHEEL_RESOURCE_ROOT`) is the
shipped set. A link target exists when a shipped entry holds it on disk, or when it is a directory
that holds a shipped entry. Pages are the tracked Markdown files in that set.

One reader of the wheel table serves every consumer: `ethos.repository.release.resources` gains it,
and the test selector's `carried_paths` reads the `force-include` table through it instead of walking
the TOML itself.

*Alternative:* check every page under the documentation root against the tree. Rejected: that is what
`markdown-links` already does, and it is the check that gave the false green.

### D3. Silence where the product ships nothing

A repository whose package places nothing below ETHOS's resource root reports no gap, so a governed
adopter is never asked to declare a wheel. Where the declaration places pages there, a link whose
target is outside the shipped set is a gap unless it carries the `source-only` title, which keeps its
current meaning: it explains ETHOS development and is not a required installed input. Such a link names
its source in its text, so an installed reader knows it will not open; that rule moves from the test
with the rest.

### D4. The report says where

Each gap reads `installed_navigation_unresolved:<page> -> <href>` or
`installed_navigation_unlabelled:<page> -> <href>`; the page is relative to the shipped resource
root, so a reader can open it from the wheel's own tree. A `pyproject.toml` that does not parse yields
`installed_navigation_declaration_invalid:pyproject.toml` rather than an exception.

### D5. The gate runs when the declaration changes

The `docs-registry` gate's `required_for_paths` adds `pyproject.toml`, because dropping a shipped page
from the declaration breaks navigation without touching any Markdown file. Its `dimensions` add
`installed-navigation`.

## Risks / Trade-offs

- **A shipped link to a page the wheel omits becomes a refusal in the fast battery.** That is the
  intent; a page that must be reachable is shipped, and a page that only explains development carries
  `source-only`.
- **The model of the wheel is computed, not built.** The check maps the declaration instead of copying
  a package, so a hatch rule it does not model (an exclusion, a build hook's staged files) is not seen.
  The packaged-resource tests in the full proof still build the real wheel.
- **Cost.** The registry reads one declaration and parses the shipped Markdown pages, 25 today; the
  check adds no process start.
