# AI agent querying pattern for definitions and instances

The ontology in `ontology.ttl` defines the vocabulary and constraints. The instance data in `instances/instances_data.ttl` and `instances/metric_example_data.yaml` contains the concrete facts. An AI agent should always treat the ontology as the schema and the instance files as the data source.

## 1) Best-practice query pattern

1. Read the ontology first to learn the classes, properties, and meanings.
2. Use the class and property names from the ontology when building queries.
3. Query the instance files using those exact terms rather than inventing ad hoc labels.
4. Use SHACL constraints as validation rules, not as the data model itself.
5. If a user asks for a study summary, translate their question into ontology terms such as `def:Study`, `def:PatientCountMetric`, `def:hasStudy`, and `def:metricValue`.

## 2) Example natural-language prompt for an AI agent

> Read `definitions/ontology.ttl` and `instances/instances_data.ttl`. Use the ontology as the schema. Find all `def:PatientCountMetric` instances and return the study id, site, metric value, and unit for each metric ordered by value descending.

## 3) Example SPARQL query

```sparql
PREFIX def: <http://example.org/def#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?metric ?studyId ?siteName ?value ?unit
WHERE {
  ?metric a def:PatientCountMetric ;
          def:hasStudy ?study ;
          def:metricValue ?value ;
          def:unit ?unit .

  ?study def:studyId ?studyId .

  OPTIONAL {
    ?metric def:hasSite ?site .
    ?site def:siteName ?siteName .
  }
}
ORDER BY DESC(?value)
```

## 4) Example question-answering workflow

If the user asks:

> Which study has the highest patient count?

An agent should:

- infer the relevant concept is `def:PatientCountMetric`
- read the values from `def:metricValue`
- join the metric to the study via `def:hasStudy`
- sort by value and return the highest one

A SPARQL form would be:

```sparql
PREFIX def: <http://example.org/def#>

SELECT ?study ?studyId ?maxValue
WHERE {
  {
    SELECT (MAX(?value) AS ?maxValue)
    WHERE {
      ?metric a def:PatientCountMetric ;
              def:metricValue ?value .
    }
  }

  ?metric a def:PatientCountMetric ;
          def:hasStudy ?study ;
          def:metricValue ?maxValue .

  ?study def:studyId ?studyId .
}
```

## 5) YAML-based agent use

The YAML instance file is the human-readable source form. An agent can also read it as structured data and map fields using the ontology vocabulary:

- `study.id` -> `def:Study` / `def:studyId`
- `study.name` -> `def:studyName`
- `metrics[*].value` -> `def:metricValue`
- `metrics[*].unit` -> `def:unit`
- `metrics[*].site` -> `def:hasSite`
- `metrics[*].cohort` -> `def:hasCohort`

This keeps the data definition-driven instead of improvising field names.
