---
type: Ontology Class
title: Study
description: A clinical or research study that defines an analytical context.
resource: http://example.org/def#Study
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
| Study ID | `def:studyId` | `xsd:string` | exactly 1 |
| Study Name | `def:studyName` | `xsd:string` | exactly 1 |
| Phase | `def:phase` | `xsd:string` | 0..1 |

# Relationships

Referenced by [Site](site.md), [Cohort](cohort.md), and [Study Metric](study-metric.md) via `hasStudy`.[^ontology-spec]

# Source

Backed by the `studies` table in DuckDB. Subjects are minted as `http://example.org/resource/study/{study_id}`.[^mapping-spec]

[^ontology-spec]: Clinical study OWL ontology
[^mapping-spec]: R2RML mapping from DuckDB to the ontology
