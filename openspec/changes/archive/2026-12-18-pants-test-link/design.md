# Design: the Pants test-goal source link

## Context

See proposal.md — Why. The page lists the sources it inspected under `## Sources`; the Pants
entry is the only link the `external-links` gate rejects on `70ea91da5`, read with the product's
own `external_links_report` on 2026-12-19 (896 links, 438 unique, one error). Pants publishes its
versioned documentation at slashless addresses: `https://www.pantsbuild.org/2.33/docs/python/goals/test`
answers 200 with the "test | Pantsbuild" page, which describes test batching and reports, and the
slashed form answers 404.

## Goals / Non-Goals

**Goals:**

- The entry reaches the page it names, at the version the research inspected.

**Non-Goals:**

- Moving the entry to an unversioned or later page: the research cites 2.33 because it inspected
  `release_2.33.1`, and `stable` answers 404 today.
- Excluding the address from the gate, or changing the gate's configuration.

## Decisions

- **Drop the trailing slash, keep the version.** It is the smallest change that reaches the same
  page. A link to the `release_2.33.1` source tree instead would change what the entry cites.

## Risks / Trade-offs

- [Pants moves its documentation again] → the gate reports it on the next hosted run, as it did
  here; the entry is evidence of an inspection and can be re-pointed then.
