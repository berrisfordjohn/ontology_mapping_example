---
type: Ontology Class
title: Study Metric
description: A metric that is attached to a study and has a value.
resource: http://example.org/def#StudyMetric
tags: [clinical-study, ontology, metric]
status: stable
generated: { by: claude/sonnet-5, at: 2026-08-16T00:00:00Z }
sources:
  - id: ontology-spec
    resource: ../references/ontology.ttl
    title: Clinical study OWL ontology
  - id: shacl-spec
    resource: ../references/shacl.ttl
    title: SHACL validation shapes for the clinical study ontology
---

# Schema

| Property | Path | Type | Cardinality | Constraint |
|---|---|---|---|---|
| Metric ID | `def:metricId` | `xsd:string` | 0..1 | — |
| Has Study | `def:hasStudy` | → [Study](study.md) | exactly 1 | required |
| Metric Value | `def:metricValue` | `xsd:integer` | exactly 1 | ≥ 0 |
| Unit | `def:unit` | `xsd:string` | exactly 1 | required |
| Description | `def:description` | `xsd:string` | 0..1 | — |
| Defined In File | `def:definedInFile` | `xsd:string` | exactly 1 | required |
| Has Site | `def:hasSite` | → [Site](site.md) | 0..1 | optional |
| Has Cohort | `def:hasCohort` | → [Cohort](cohort.md) | 0..1 | optional |

# Subtypes

* [Patient Count Metric](patient-count-metric.md) — narrows `unit` to `"patients"` and `metricValue` to strictly positive.

# Validation

Enforced by `StudyMetricShape` in `shacl.ttl`: `hasStudy` exactly 1 (class Study); `metricValue` exactly 1 non-negative integer; `unit` exactly 1 string; `definedInFile` exactly 1 string.[^shacl-spec]

[^ontology-spec]: Clinical study OWL ontology
[^shacl-spec]: SHACL validation shapes for the clinical study ontology
