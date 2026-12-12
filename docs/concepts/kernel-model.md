---
subject: ethos:kernel
role: explanation
state: canonical
relations:
  projects: ../governance/product-design-contract.md#semantic-kernel
---

# Semantic Kernel

Status: canonical projection.

Purpose: give a short reader explanation of the canonical semantic model.

Canonical owner: [Product Design Contract](../governance/product-design-contract.md#semantic-kernel).

See also: [Command Plane](../reference/command-plane.md) and
[Glossary](../reference/glossary.md).

```text
(Commitment, Facts, prior Attestations) -> TransitionPlan -> new Attestations
```

Official OpenSpec is the sole tracked intent carrier. Commitment is its
transient three-field compilation; Facts is freshly observed and TransitionPlan
is transient. Attestation is the durable semantic result. Historical views are
derived projections rather than entities or truth stores.

Model Promotion remains the named conflict adjudication defined by the
[canonical owner](../governance/product-design-contract.md#model-promotion). This
projection does not restate its procedure or assert runtime effect and retirement
enforcement.
