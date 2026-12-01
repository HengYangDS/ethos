+++
title = "The bundled npm ships glob and minimatch copies that three security advisories name"
state = "open"
since = "v0.2.0-beta.3"
fixed_in = ""
workaround = "none"
+++

npm 12.2.3, the registry's latest, still bundles glob 13.0.6 and minimatch 10.2.5.
GHSA-3g3m-2fjr-6pw4 and GHSA-qxr8-q827-836c name that glob, and GHSA-g3hv-75wg-m249 names that
minimatch. Their ranges end at glob 14.0.1, at glob 14.0.5 and below minimatch 11.0.1, and the
product's own copies, glob 14.0.6 and minimatch 11.0.9, are fixed releases; but no npm release
bundles a fixed version yet.

Without an acceptance the audit reports the bundled copies while npm 12.2.3 is observed as its
registry's latest, and blocks on them once npm 12.2.3 is no longer that latest or when the latest
cannot be observed, whatever a newer npm bundles. This repository's policy accepts
GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 until 2026-12-16 for its own lock; the acceptance
covers no other repository's lock. GHSA-qxr8-q827-836c, published on 2026-12-01, has no
acceptance.
