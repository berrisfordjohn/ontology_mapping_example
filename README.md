# OSSIE Model Package

This project packages an OSSIE-style clinical metric model into a Python library with a persistent DuckDB-backed instance store. The design is intentionally split into three layers:

- Definitions layer: OWL ontology and SHACL validation
- Instance layer: DuckDB database persisted to a file
- Connector layer: Python code that maps ontology concepts to database tables

## Structure

```text
mapping_to_graph/
├── app.py
├── data/
│   └── ossie_metrics.duckdb
├── definitions/
│   ├── ossie_ontology.ttl
│   ├── ossie_shacl.ttl
│   ├── ossie_mapping.ttl
│   └── agent_query_examples.md
├── instances/
│   └── ossie_metric_example_data.yaml
├── ossie_model/
│   ├── __init__.py
│   └── core.py
├── pyproject.toml
├── README.md
├── WEBAPP_EVALUATION.md
└── webapp/
    └── static/
        ├── index.html
        ├── app.js
        └── styles.css
```

## How it works

### 1) Definitions layer
The ontology file in `definitions/ossie_ontology.ttl` defines the conceptual vocabulary.

It contains classes and properties such as:

- `Study`
- `Site`
- `Cohort`
- `PatientCountMetric`
- `hasStudy`
- `hasSite`
- `hasCohort`
- `metricValue`
- `unit`
- `definedInFile`

This is the semantic schema. It answers: what does the model mean?

### 2) Validation layer
The SHACL file in `definitions/ossie_shacl.ttl` defines the validation rules. For example:

- every study metric must have a study
- metric values must be non-negative integers
- patient count metrics must use the unit `patients`

This is the validation layer. It answers: does the instance data obey the ontology contract?

### 3) Persistent instance layer
The instance data is stored in a persistent DuckDB file at `data/ossie_metrics.duckdb`.

The package bootstraps the database from the Apache OSSIE YAML source at `instances/ossie_metric_example_data.yaml` and creates tables such as:

- `studies`
- `sites`
- `cohorts`
- `patient_count_metrics`
- `ontology_terms`

This is the operational data layer. It answers: what are the concrete values currently in use?

### 4) Ontology-to-database connector
The connector is implemented in `ossie_model/core.py` and loads a W3C R2RML (RDF Mapping Language) mapping from `definitions/ossie_mapping.ttl`.

R2RML is the W3C standard for defining how relational database content maps to RDF. The mapping file defines TriplesMap entries that connect database tables to ontology concepts:

```turtle
<#StudyMapping>
  rr:logicalTable [
    rr:tableName "studies"
  ];
  rr:subjectMap [
    rr:template "http://example.org/resource/study/{study_id}";
    rr:class ossie:Study
  ];
  ...
```

This uses a standard W3C format, so the schema can be evolved without modifying Python code. The connector keeps the semantic model and the storage model aligned without duplicating the ontology in SQL by hand.

**Reference:** [W3C R2RML specification](https://www.w3.org/TR/r2rml/)

## Apache OSSIE usage

The Apache OSSIE-style source file is the YAML instance document in `instances/ossie_metric_example_data.yaml`.

It stores the source data in a structured, human-readable form:

```yaml
ossie:
  studies:
    - id: "STUDY-001"
      name: "Cardiac Monitoring Trial"
      phase: "II"
      sites:
        - name: "Northwest Clinical Center"
      cohorts:
        - name: "Adults 18-75"

  metrics:
    - id: "patient-count-001"
      study_id: "STUDY-001"
      value: 128
      unit: "patients"
      description: "Total number of enrolled patients in the study."
```

The package reads this source YAML, loads it into the persistent DuckDB database, and exposes it through ontology-aligned Python functions. In other words, the OSSIE YAML is the source of truth for the instance data, while the ontology remains the schema and the database is the persisted runtime store.

## How to use the package

Install the package in editable mode from the project root:

```bash
pip install -e .
```

Then import the package API:

```python
from ossie_model import (
    bootstrap_database,
    get_database_connection,
    list_patient_counts,
    summarize_study_metrics,
    load_yaml_instances,
)

bootstrap_database()
connection = get_database_connection()

rows = list_patient_counts(connection)
summary = summarize_study_metrics(connection=connection)

print(rows[:5])
print(summary)
```

## Interactive Web Visualization (Flask)

A Flask-based web application provides an interactive interface to explore the ontology and query instance data.

### Starting the server

```bash
python app.py
```

Then visit `http://localhost:8000` in your browser.

### Features

- **Concept Map**: Interactive SVG visualization of the ontology structure
- **Live Instance Data**: Tables showing patient count metrics from DuckDB
- **Study Summaries**: Aggregate totals by study
- **REST APIs**: Programmatic access to ontology and instance data

### REST API Endpoints

**GET `/api/ontology`**
```json
{
  "success": true,
  "count": 75,
  "terms": [
    {"name": "Study", "kind": "Class", "uri": "http://example.org/ossie#Study"},
    ...
  ]
}
```

**GET `/api/instances/patient-counts`**
```json
{
  "success": true,
  "count": 10,
  "data": [
    {"metric_id": "patient-count-001", "study_id": "STUDY-001", "site_name": "Northwest Clinical Center", "metric_value": 128, "unit": "patients"},
    ...
  ]
}
```

**GET `/api/instances/summary`**
```json
{
  "success": true,
  "data": [
    {"study_id": "STUDY-001", "study_name": "Cardiac Monitoring Trial", "total_patients": 384, "metric_count": 6},
    ...
  ]
}
```

**POST `/api/instances/query`**
```bash
curl -X POST http://localhost:8000/api/instances/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM patient_count_metrics WHERE metric_value > 100"}'
```

Returns matching rows as JSON (SELECT queries only).

**POST `/api/instances/bootstrap`**

Reinitializes the database from the YAML source file.

## Example ontology-driven query

This project is designed so an AI agent or analyst reads the ontology first, then queries the persistent instance store.

The ontology vocabulary is the basis for the query, for example:

- `ossie:PatientCountMetric`
- `ossie:hasStudy`
- `ossie:metricValue`
- `ossie:unit`
- `ossie:hasSite`

A typical query pattern is:

1. read the ontology to learn the valid concepts
2. read the DuckDB tables to access the data
3. join metric rows to study and site tables using ontology-aligned identifiers
4. validate the results against SHACL rules

## Why this pattern is useful

This separates concerns cleanly:

- ontology defines meaning
- SHACL validates correctness
- DuckDB persists the factual data
- OSSIE YAML serves as the source representation
- Python package functions expose the complete workflow without custom ad hoc parsing logic

This makes the data easier to query, validate, and extend for AI-assisted analysis.
