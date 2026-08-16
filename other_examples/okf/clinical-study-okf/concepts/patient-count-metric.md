---
type: Metric
title: Patient Count Metric
description: A metric representing the number of patients in a study, site, or cohort.
resource: http://example.org/def#PatientCountMetric
tags: [clinical-study, metric, patient-count]
status: stable
generated: { by: claude/sonnet-5, at: 2026-08-16T00:00:00Z }
sources:
  - id: ontology-spec
    resource: ../references/ontology.ttl
    title: Clinical study OWL ontology
  - id: mapping-spec
    resource: ../references/mapping.ttl
    title: R2RML mapping from DuckDB to the ontology
  - id: shacl-spec
    resource: ../references/shacl.ttl
    title: SHACL validation shapes for the clinical study ontology
---

# Definition

`PatientCountMetric` is a subtype of [Study Metric](study-metric.md) (itself a subtype of `Metric`).[^ontology-spec] It reports how many patients fall within a [Study](study.md), optionally scoped to a [Site](site.md) or [Cohort](cohort.md).

# Schema

| Property | Path | Type | Cardinality | Constraint |
|---|---|---|---|---|
| Metric ID | `def:metricId` | `xsd:string` | 0..1 | — |
| Metric Value | `def:metricValue` | `xsd:integer` | exactly 1 | **> 0** |
| Unit | `def:unit` | `xsd:string` | exactly 1 | **must equal `"patients"`** |
| Description | `def:description` | `xsd:string` | 0..1 | — |
| Defined In File | `def:definedInFile` | `xsd:string` | exactly 1 | required |

# Relationships

* [hasStudy](study.md) — required, exactly one Study.
* [hasSite](site.md) — optional, at most one Site.
* [hasCohort](cohort.md) — optional, at most one Cohort.

# Source

Backed by the `patient_count_metrics` table in DuckDB.[^mapping-spec] Subjects are minted as `http://example.org/resource/metric/{metric_id}`.

* `hasStudy` joins to `studies` on `study_id`.
* `hasSite` joins to `sites` on `(study_id, site_name)`.
* `hasCohort` joins to `cohorts` on `(study_id, cohort_name)`.

# Validation

Both shapes in `shacl.ttl` apply, since `PatientCountMetric` is a subclass of `StudyMetric`:[^shacl-spec]

* **StudyMetricShape** (inherited): `hasStudy` exactly 1; `unit` exactly 1 string; `definedInFile` exactly 1 string; `metricValue` exactly 1 integer, ≥ 0.
* **PatientCountMetricShape** (own): `unit` = `"patients"`; `metricValue` > 0 (tightens the inherited ≥ 0 rule).

# Example

    ex:metric/M001 a def:PatientCountMetric ;
        def:metricId "M001" ;
        def:metricValue 42 ;
        def:unit "patients" ;
        def:description "Enrolled elderly patients" ;
        def:definedInFile "enrollment_q3.csv" ;
        def:hasStudy ex:study/S01 ;
        def:hasSite ex:site/S01/Boston ;
        def:hasCohort ex:cohort/S01/Elderly .

[^ontology-spec]: Clinical study OWL ontology
[^mapping-spec]: R2RML mapping from DuckDB to the ontology
[^shacl-spec]: SHACL validation shapes for the clinical study ontology
