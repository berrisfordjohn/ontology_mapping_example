---
type: Ontology Class
title: Cohort
description: A defined subgroup of participants within a study.
resource: http://example.org/def#Cohort
tags: [clinical-study, ontology]
status: stable
generated: { by: claude/sonnet-5, at: 2026-08-16T00:00:00Z }
sources:
  - id: ontology-spec
    resource: ../references/ontology.ttl
    title: Clinical study OWL ontology
  - id: mapping-spec
    resource: ../references/mapping.ttl
    title: R2RML mapping from DuckDB to the ontology
---

# Schema

| Property | Path | Type | Cardinality |
|---|---|---|---|
| Cohort Name | `def:cohortName` | `xsd:string` | exactly 1 |
| Has Study | `def:hasStudy` | → [Study](study.md) | exactly 1 |

# Relationships

Every Cohort belongs to exactly one [Study](study.md). Referenced by [Patient Count Metric](patient-count-metric.md) via `hasCohort`.[^ontology-spec]

# Source

Backed by the `cohorts` table in DuckDB. Subjects are minted as `http://example.org/resource/cohort/{study_id}/{cohort_name}`, and `hasStudy` is populated by joining to `studies` on `study_id`.[^mapping-spec]

[^ontology-spec]: Clinical study OWL ontology
[^mapping-spec]: R2RML mapping from DuckDB to the ontology
