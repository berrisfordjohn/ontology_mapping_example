---
type: Ontology Class
title: Site
description: A site or center participating in a study.
resource: http://example.org/def#Site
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
| Site Name | `def:siteName` | `xsd:string` | exactly 1 |
| Has Study | `def:hasStudy` | → [Study](study.md) | exactly 1 |

# Relationships

Every Site belongs to exactly one [Study](study.md). Referenced by [Patient Count Metric](patient-count-metric.md) via `hasSite`.[^ontology-spec]

# Source

Backed by the `sites` table in DuckDB. Subjects are minted as `http://example.org/resource/site/{study_id}/{site_name}`, and `hasStudy` is populated by joining to `studies` on `study_id`.[^mapping-spec]

[^ontology-spec]: Clinical study OWL ontology
[^mapping-spec]: R2RML mapping from DuckDB to the ontology
