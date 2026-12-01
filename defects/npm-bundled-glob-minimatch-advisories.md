+++
title = "The bundled npm ships glob, minimatch and tar copies that five security advisories name"
state = "open"
since = "v0.2.0-beta.3"
fixed_in = ""
workaround = "none"
+++

npm 12.2.3, the registry's latest, still bundles glob 13.0.6, minimatch 10.2.5 and tar 7.5.22.
GHSA-3g3m-2fjr-6pw4 and GHSA-qxr8-q827-836c name that glob, GHSA-g3hv-75wg-m249 and
GHSA-c859-jr93-m5j4 name that minimatch, and GHSA-25mm-r35j-6hgm names that tar. Their ranges end
at glob 14.0.1, at glob 14.0.5, below minimatch 11.0.1, at minimatch 11.0.7 and below tar 8.0.0,
and the product's own copies, glob 14.0.6, minimatch 11.0.9 and tar 8.0.4, are fixed releases; but
no npm release bundles a fixed version yet.

Without an acceptance the audit reports the bundled copies while npm 12.2.3 is observed as its
registry's latest, and blocks on them once npm 12.2.3 is no longer that latest or when the latest
cannot be observed, whatever a newer npm bundles. This repository's policy accepts
GHSA-3g3m-2fjr-6pw4 and GHSA-g3hv-75wg-m249 until 2026-12-16 for its own lock; the acceptance covers
no other repository's lock. GHSA-qxr8-q827-836c, GHSA-c859-jr93-m5j4 and GHSA-25mm-r35j-6hgm, each
published on 2026-12-01 (UTC), have no acceptance.
