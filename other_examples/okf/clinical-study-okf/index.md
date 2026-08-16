---
okf_version: "0.2"
---
# Clinical Study Ontology — Knowledge Bundle

A custom OWL/R2RML/SHACL ontology for clinical studies, sites, cohorts, and
study metrics, exposed as an OKF bundle so an agent can orient itself
before querying the underlying data.

# Concepts

* [Study](concepts/study.md) - A clinical or research study that defines an analytical context.
* [Site](concepts/site.md) - A site or center participating in a study.
* [Cohort](concepts/cohort.md) - A defined subgroup of participants within a study.
* [Study Metric](concepts/study-metric.md) - A metric that is attached to a study and has a value.
* [Patient Count Metric](concepts/patient-count-metric.md) - A metric representing the number of patients in a study, site, or cohort.

# References

* [ontology.ttl](references/ontology.ttl) - OWL class and property definitions.
* [mapping.ttl](references/mapping.ttl) - R2RML mapping from DuckDB tables to the ontology.
* [shacl.ttl](references/shacl.ttl) - SHACL shapes used to validate instance data.
