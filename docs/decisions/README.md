---
subject: docs:decisions
role: index
state: canonical
relations: {}
---

# Decisions

Purpose: find choices whose alternatives and revisit conditions remain useful across Changes, one
row for each number.

See also: [Documentation Root](../README.md) and the form and rules of a record in the
[Docs Registry](../governance/docs-registry.md#decision-records).

| Record                                                                                                                                         | Status                                                                             | Date       |
| ---------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- | ---------- |
| [DR-0001: Generated Artifact Topology Contract](dr-0001-generated-artifact-topology-contract.md)                                               | Deprecated                                                                         | 2026-07-07 |
| [DR-0002: Documentation Topology Isomorphism Contract](dr-0002-documentation-topology-isomorphism-contract.md)                                 | Superseded by [DR-0004](dr-0004-native-documentation-topology-contract.md)         | 2026-07-07 |
| [DR-0003: Proof Scope Compatibility Contract](dr-0003-proof-scope-compatibility-contract.md)                                                   | Deprecated                                                                         | 2026-07-08 |
| [DR-0004: Minimal Semantic Documentation Topology Contract](dr-0004-native-documentation-topology-contract.md)                                 | Deprecated                                                                         | 2026-07-08 |
| [DR-0005: Declarative Lifecycle Spine](dr-0005-declarative-lifecycle-spine.md)                                                                 | Deprecated                                                                         | 2026-07-10 |
| [DR-0006: Proof Trust Boundary](dr-0006-proof-trust-boundary.md)                                                                               | Accepted                                                                           | 2026-07-10 |
| [DR-0007: Docs Kernel Form-Invariance and Adopter-Parity Evidence Locus](dr-0007-docs-kernel-invariance-and-adopter-parity-locus.md)           | Superseded by [DR-0004](dr-0004-native-documentation-topology-contract.md)         | 2026-07-11 |
| [DR-0008: Metric-Domain Budget Contract](dr-0008-metric-domain-budget-contract.md)                                                             | Deprecated                                                                         | 2026-07-19 |
| DR-0009: Budget contract version 2 calibration: named on 2026-07-19 and never written; DR-0010 rejected the language it would have calibrated  |                                                                                    | 2026-07-19 |
| [DR-0010: Source Budget Non-Compensation](dr-0010-source-budget-non-compensation.md)                                                           | Superseded by [DR-0019](dr-0019-layout-invariant-source-budget.md)                 | 2026-09-02 |
| [DR-0011: Documentation Portability](dr-0011-documentation-portability.md)                                                                     | Accepted, updated by DR-0027, DR-0031                                              | 2026-09-02 |
| [DR-0012: Repository Paradigm](dr-0012-repository-paradigm.md)                                                                                 | Accepted, updated by DR-0027, DR-0032                                              | 2026-10-14 |
| [DR-0013: Historical Repair Evidence Reads Its Own Policy Location](dr-0013-historical-repair-policy-location.md)                              | Accepted                                                                           | 2026-10-17 |
| [DR-0014: Comparative Correction](dr-0014-comparative-correction.md)                                                                           | Accepted                                                                           | 2026-10-18 |
| [DR-0015: Release Stages Follow a Declared Journey Scope](dr-0015-release-stage-scope.md)                                                      | Accepted, updated by DR-0021, DR-0022                                              | 2026-10-24 |
| [DR-0016: Changes Close on Their Delivered Scope](dr-0016-change-closure-scope.md)                                                             | Accepted                                                                           | 2026-10-24 |
| [DR-0017: One Obligation, One Owner](dr-0017-one-obligation-one-owner.md)                                                                      | Accepted                                                                           | 2026-10-28 |
| [DR-0018: A Historical Artifact Is Judged by the Attestation Made When It Was Produced](dr-0018-historical-artifact-attestation.md)            | Accepted                                                                           | 2026-11-05 |
| [DR-0019: The Source Budget Counts Code, Not Layout](dr-0019-layout-invariant-source-budget.md)                                                | Superseded by [DR-0023](dr-0023-test-budget-step.md)                               | 2026-11-07 |
| [DR-0020: The Product Ceiling Moves to 80,000 for the RC Work](dr-0020-product-budget-step.md)                                                 | Superseded by [DR-0025](dr-0025-product-budget-step-85.md)                         | 2026-11-07 |
| [DR-0021: Release 0.2.0 Declares Three Journeys and Narrows DR-0015's Hosts](dr-0021-release-scope-0-2-0.md)                                   | Superseded by [DR-0026](dr-0026-release-candidate-gate.md)                         | 2026-11-07 |
| [DR-0022: From 0.3.0, Builds Are Immutable and Stages Are Evidence-Gated Channels](dr-0022-release-channels-0-3-0.md)                          | Accepted                                                                           | 2026-11-05 |
| [DR-0023: The Test Ceiling Moves to 105,000 for the beta.8 Work](dr-0023-test-budget-step.md)                                                  | Superseded by [DR-0028](dr-0028-test-budget-step-110.md)                           | 2026-11-11 |
| [DR-0024: History Is Rebuilt Once, Under One Change-Local Record, With Originals Held Locally](dr-0024-history-rebuild-map.md)                 | Accepted                                                                           | 2026-11-12 |
| [DR-0025: The Product Ceiling Moves to 85,000 for the Common Rules](dr-0025-product-budget-step-85.md)                                         | Superseded by [DR-0036](dr-0036-product-budget-step-90.md)                         | 2026-11-12 |
| [DR-0026: The 0.2.0 Release Candidate Gate Is Recorded With Three Waivers](dr-0026-release-candidate-gate.md)                                  | Accepted, updated by DR-0029, DR-0031, DR-0035                                     | 2026-11-14 |
| [DR-0027: Common Semantic Structure](dr-0027-common-semantic-structure.md)                                                                     | Superseded by [DR-0042](dr-0042-seven-role-homes.md)                               | 2026-11-14 |
| [DR-0028: The Test Ceiling Moves to 110,000 for the beta.12 Work](dr-0028-test-budget-step-110.md)                                             | Superseded by [DR-0033](dr-0033-test-budget-step-115.md)                           | 2026-11-15 |
| [DR-0029: The Release Candidate Gate Gains the Law, and Its Dates Become Earliest Dates](dr-0029-release-candidate-gate-successor.md)          | Accepted, updated by DR-0030, DR-0035, DR-0038, DR-0040, DR-0046, DR-0048, DR-0049 | 2026-11-15 |
| [DR-0030: The Candidate's Subject Set Is Read From Trees, and a Frozen Repository Is a Waiver](dr-0030-candidate-subject-set.md)               | Accepted                                                                           | 2026-11-15 |
| [DR-0031: Decision Records Have One Form, and a Record Is Kept and Marked](dr-0031-decision-record-form.md)                                    | Accepted                                                                           | 2026-11-18 |
| [DR-0032: Branch Roles Are Fixed; Their Names Are a Repository's Declaration](dr-0032-branch-names-declared.md)                                | Accepted                                                                           | 2026-11-18 |
| [DR-0033: The Test Ceiling Moves to 115,000 for the Built Slices That Wait](dr-0033-test-budget-step-115.md)                                   | Superseded by [DR-0039](dr-0039-test-budget-step-120.md)                           | 2026-11-17 |
| [DR-0034: A Kept Item Has a Consumer and an Exit, and Five Kept Refs Leave](dr-0034-kept-items-have-a-consumer.md)                             | Superseded by [DR-0037](dr-0037-seven-kept-refs-leave.md)                          | 2026-11-21 |
| [DR-0035: Ten Rows of the Release Candidate Gate Are Cut to the Parts That 0.2.0 Requires](dr-0035-release-candidate-gate-scope.md)            | Accepted                                                                           | 2026-11-17 |
| [DR-0036: The Product Ceiling Moves to 90,000, Decided Before Its Review](dr-0036-product-budget-step-90.md)                                   | Superseded by [DR-0047](dr-0047-product-budget-step-95.md)                         | 2026-11-24 |
| [DR-0037: The Seven Kept Refs Left Open by DR-0034 Also Leave](dr-0037-seven-kept-refs-leave.md)                                               | Accepted                                                                           | 2026-11-26 |
| [DR-0038: ETHOS Supports macOS and Linux Only, and the Removal Lands Inside the Law Freeze](dr-0038-windows-support-removed.md)                | Accepted                                                                           | 2026-11-26 |
| [DR-0039: The Test Ceiling Moves to 120,000 for the Lanes and Rows That Wait](dr-0039-test-budget-step-120.md)                                 | Superseded by [DR-0043](dr-0043-test-budget-step-125.md)                           | 2026-12-03 |
| [DR-0040: The Gate Keeps the Rows That Have Work, and 0.2.0 Keeps Its Freeze](dr-0040-scope-cut-to-rows-with-work.md)                          | Accepted, updates DR-0029                                                          | 2026-12-07 |
| [DR-0041: A Lane Merge Does Not Judge Again the History That a Declared Peer Accepted](dr-0041-peer-accepted-history-in-a-merge.md)            | Accepted                                                                           | 2026-11-30 |
| [DR-0042: The First Level of Every Documentation Home Is One of Seven Role Homes](dr-0042-seven-role-homes.md)                                 | Accepted, updated by DR-0044                                                       | 2026-12-10 |
| [DR-0043: The Test Ceiling Moves to 125,000 Because Removal Cannot Make the Room](dr-0043-test-budget-step-125.md)                             | Superseded by [DR-0045](dr-0045-test-budget-step-130.md)                           | 2026-12-13 |
| [DR-0044: Each Documentation Role Has One Home or Lives With the Pages It Serves](dr-0044-role-home-table.md)                                  | Accepted, updates DR-0042                                                          | 2026-12-14 |
| [DR-0045: The Test Ceiling Moves to 130,000 Because Removal Cannot Make the Room](dr-0045-test-budget-step-130.md)                             | Accepted, updated by DR-0057, updates DR-0043                                      | 2026-12-16 |
| [DR-0046: One New Required Gap of dmgr Is Waived for 0.2.0-beta.16](dr-0046-copies-run-waiver-dmgr.md)                                         | Accepted, updates DR-0029                                                          | 2026-12-16 |
| [DR-0047: The Product Ceiling Moves to 95,000 Because Removal Cannot Make the Room](dr-0047-product-budget-step-95.md)                         | Accepted, updates DR-0036, updated by DR-0050, DR-0054, DR-0056, DR-0058           | 2026-12-17 |
| [DR-0048: The Gate Keeps the Two Rows Under Work, and 0.2.0 Keeps Its Freeze](dr-0048-gate-keeps-the-rows-under-work.md)                       | Accepted, updated by DR-0052, DR-0053                                              | 2026-12-18 |
| [DR-0049: One New Required Gap of di-effect Is Waived for 0.2.0-beta.17](dr-0049-copies-run-waiver-di-effect.md)                               | Accepted, updates DR-0029                                                          | 2026-12-20 |
| [DR-0050: The Budget Recheck Point Is Read by the Report, and the Cleanup Line Is Closed](dr-0050-budget-recheck-read-by-the-report.md)        | Accepted, updates DR-0047                                                          | 2026-12-21 |
| [DR-0051: One New Required Gap of di-effect Is Waived for 0.2.0-beta.18](dr-0051-copies-run-waiver-di-effect-beta-18.md)                       | Accepted, updates DR-0029                                                          | 2026-12-21 |
| [DR-0052: The Tag Day of 0.2.0-beta.18 Is the Day Its Acceptance Chain Completes](dr-0052-beta-18-tag-day.md)                                  | Accepted, updates DR-0048                                                          | 2026-12-21 |
| [DR-0053: The 0.2.0 Stable Release Is Cut on the Day Its Chain Completes, Without a Release Candidate](dr-0053-0-2-0-stable-release.md)        | Accepted, updates DR-0048                                                          | 2026-12-23 |
| [DR-0054: The 0.2.0 Budget Review Keeps the Ceilings and Brings the Reviewed Version Along](dr-0054-budget-review-0-2-0.md)                    | Accepted, updates DR-0047, updated by DR-0056                                      | 2026-12-23 |
| [DR-0055: A Rebuild Signs and Moves Its Tags Itself, and Keeps Its Originals Until Their End Is Designed](dr-0055-a-rebuild-moves-its-tags.md) | Accepted, updates DR-0024                                                          | 2026-12-24 |
| [DR-0056: The 0.3.0-beta.1 Budget Review Keeps the Ceilings and Moves the Recheck Points](dr-0056-budget-review-0-3-0.md)                      | Accepted, updates DR-0047, DR-0054, updated by DR-0058                             | 2026-12-24 |
| [DR-0057: The Test Ceiling Moves to 135,000 Because Removal Cannot Make the Room](dr-0057-test-budget-step-135.md)                             | Accepted, updates DR-0045                                                          | 2026-12-26 |
| [DR-0058: The 0.3.0-beta.1 Product Recheck Keeps the Ceilings and Moves the Product Point](dr-0058-budget-recheck-0-3-0-beta-1-product.md)     | Accepted, updates DR-0047, DR-0056, updated by DR-0059                             | 2026-12-27 |
| [DR-0059: The 0.3.0-beta.3 Budget Recheck Keeps the Ceilings and Brings the Reviewed Version Along](dr-0059-budget-recheck-0-3-0-beta-3.md)    | Accepted, updates DR-0058, updated by DR-0060                                      | 2026-12-28 |
| [DR-0060: The Product Ceiling Moves to 100,000 Because Removal Cannot Make the Room](dr-0060-product-budget-step-100.md)                       | Accepted, updates DR-0047, DR-0059                                                 | 2026-12-28 |

Accepted: in force. Superseded: a later record replaced it whole. Deprecated: no longer in force,
with no successor. Rejected: a ruling not to adopt, in force. A record that updates another
replaces or adds to a marked part of it.
