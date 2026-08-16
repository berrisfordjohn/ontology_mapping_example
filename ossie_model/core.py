from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb
from rdflib import Graph, Namespace, RDF
from rdflib.namespace import OWL

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "metrics.duckdb"
ONTOLOGY_PATH = ROOT / "definitions" / "ontology.ttl"
INSTANCE_TTL_PATH = ROOT / "instances" / "instances_data.ttl"
MAPPING_PATH = ROOT / "definitions" / "mapping.ttl"

DEF_NS = Namespace("http://example.org/def#")
R2RML_NS = Namespace("http://www.w3.org/ns/r2rml#")


def get_database_path(path: str | Path = DB_PATH) -> Path:
    """Return the persistent DuckDB file path used to store instance data."""
    database_path = Path(path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    return database_path


def connect_database(path: str | Path = DB_PATH):
    """Open a connection to the persistent DuckDB database file."""
    return duckdb.connect(str(get_database_path(path)))


def ontology_to_database_map(path: str | Path = MAPPING_PATH) -> dict[str, str]:
    """Map ontology concepts to database tables using W3C R2RML format[cite: 1]."""
    graph = Graph()
    graph.parse(str(path), format="turtle")
    
    mapping_dict = {}
    
    for triples_map in graph.subjects(R2RML_NS.logicalTable, None):
        logical_table = graph.value(triples_map, R2RML_NS.logicalTable)
        if logical_table is None:
            continue
        
        table_name = graph.value(logical_table, R2RML_NS.tableName)
        if table_name is None:
            continue
        
        subject_map = graph.value(triples_map, R2RML_NS.subjectMap)
        if subject_map is None:
            continue
        
        for ontology_class in graph.objects(subject_map, R2RML_NS["class"]):
            class_name = str(ontology_class).split("#")[-1]
            mapping_dict[class_name] = str(table_name)
    
    return mapping_dict


def load_ontology(path: str | Path = ONTOLOGY_PATH) -> Graph:
    """Load the ontology TTL file for vocabulary and concept definitions."""
    graph = Graph()
    graph.parse(str(path), format="turtle")
    return graph


def load_ttl_instances(path: str | Path = INSTANCE_TTL_PATH) -> Graph:
    """Load the Turtle instance file that represents the source content."""
    graph = Graph()
    graph.parse(str(path), format="turtle")
    return graph


def _ontology_terms() -> list[dict[str, str]]:
    """Extract ontology classes and properties into a lightweight definition catalog."""
    graph = load_ontology()
    terms: list[dict[str, str]] = []
    seen: set[str] = set()

    for subject in graph.subjects(RDF.type, OWL.Class):
        name = str(subject).split("#")[-1]
        if name not in seen:
            seen.add(name)
            terms.append({"name": name, "kind": "Class"})

    for subject in graph.subjects(RDF.type, OWL.ObjectProperty):
        name = str(subject).split("#")[-1]
        if name not in seen:
            seen.add(name)
            terms.append({"name": name, "kind": "ObjectProperty"})

    for subject in graph.subjects(RDF.type, OWL.DatatypeProperty):
        name = str(subject).split("#")[-1]
        if name not in seen:
            seen.add(name)
            terms.append({"name": name, "kind": "DatatypeProperty"})

    return terms


def bootstrap_database(path: str | Path = DB_PATH, ttl_path: str | Path = INSTANCE_TTL_PATH) -> duckdb.DuckDBPyConnection:
    """Create the persistent DuckDB database and populate it from the Turtle instance data[cite: 5]."""
    db_path = get_database_path(path)
    connection = duckdb.connect(str(db_path))

    connection.execute(
        "CREATE TABLE IF NOT EXISTS ontology_terms (name VARCHAR, kind VARCHAR)"
    )
    connection.execute("DELETE FROM ontology_terms")
    for term in _ontology_terms():
        connection.execute(
            "INSERT INTO ontology_terms (name, kind) VALUES (?, ?)",
            [term["name"], term["kind"]],
        )

    connection.execute(
        "CREATE TABLE IF NOT EXISTS studies (study_id VARCHAR, study_name VARCHAR, phase VARCHAR)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS sites (study_id VARCHAR, site_name VARCHAR)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS cohorts (study_id VARCHAR, cohort_name VARCHAR)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS persons (person_id VARCHAR, study_id VARCHAR, height_value DOUBLE, height_unit VARCHAR, weight_value DOUBLE, weight_unit VARCHAR)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS patient_count_metrics (metric_id VARCHAR, study_id VARCHAR, site_name VARCHAR, cohort_name VARCHAR, metric_value INTEGER, unit VARCHAR, description VARCHAR, source_file VARCHAR)"
    )

    connection.execute("DELETE FROM studies")
    connection.execute("DELETE FROM sites")
    connection.execute("DELETE FROM cohorts")
    connection.execute("DELETE FROM persons")
    connection.execute("DELETE FROM patient_count_metrics")

    ttl_graph = load_ttl_instances(ttl_path)

    # 1. Populate Studies
    for study in ttl_graph.subjects(RDF.type, DEF_NS.Study):
        study_id = str(ttl_graph.value(study, DEF_NS.studyId) or str(study).split("#")[-1])
        study_name = str(ttl_graph.value(study, DEF_NS.studyName) or "")
        phase = str(ttl_graph.value(study, DEF_NS.phase) or "")
        
        connection.execute(
            "INSERT INTO studies (study_id, study_name, phase) VALUES (?, ?, ?)",
            [study_id, study_name, phase],
        )

    # 2. Populate Sites
    for site in ttl_graph.subjects(RDF.type, DEF_NS.Site):
        site_name = str(ttl_graph.value(site, DEF_NS.siteName) or "")
        study_node = ttl_graph.value(site, DEF_NS.hasStudy)
        study_id = str(ttl_graph.value(study_node, DEF_NS.studyId) or "") if study_node else ""
        
        connection.execute(
            "INSERT INTO sites (study_id, site_name) VALUES (?, ?)",
            [study_id, site_name],
        )

    # 3. Populate Cohorts
    for cohort in ttl_graph.subjects(RDF.type, DEF_NS.Cohort):
        cohort_name = str(ttl_graph.value(cohort, DEF_NS.cohortName) or "")
        study_node = ttl_graph.value(cohort, DEF_NS.hasStudy)
        study_id = str(ttl_graph.value(study_node, DEF_NS.studyId) or "") if study_node else ""
        
        connection.execute(
            "INSERT INTO cohorts (study_id, cohort_name) VALUES (?, ?)",
            [study_id, cohort_name],
        )

    # 4. Populate Persons
    for person in ttl_graph.subjects(RDF.type, DEF_NS.Person):
        person_id = str(person).split("#")[-1]
        study_node = ttl_graph.value(person, DEF_NS.hasStudy)
        study_id = str(ttl_graph.value(study_node, DEF_NS.studyId) or "") if study_node else ""
        
        height_val = float(ttl_graph.value(person, DEF_NS.heightValue) or 0.0)
        height_unit = str(ttl_graph.value(person, DEF_NS.heightUnit) or "")
        weight_val = float(ttl_graph.value(person, DEF_NS.weightValue) or 0.0)
        weight_unit = str(ttl_graph.value(person, DEF_NS.weightUnit) or "")
        
        connection.execute(
            "INSERT INTO persons (person_id, study_id, height_value, height_unit, weight_value, weight_unit) VALUES (?, ?, ?, ?, ?, ?)",
            [person_id, study_id, height_val, height_unit, weight_val, weight_unit],
        )

    # 5. Populate Patient Count Metrics
    for metric in ttl_graph.subjects(RDF.type, DEF_NS.PatientCountMetric):
        metric_id = str(metric).split("#")[-1]
        
        study_node = ttl_graph.value(metric, DEF_NS.hasStudy)
        study_id = str(ttl_graph.value(study_node, DEF_NS.studyId) or "") if study_node else ""
        
        site_node = ttl_graph.value(metric, DEF_NS.hasSite)
        site_name = str(ttl_graph.value(site_node, DEF_NS.siteName) or "all") if site_node else "all"
        
        cohort_node = ttl_graph.value(metric, DEF_NS.hasCohort)
        cohort_name = str(ttl_graph.value(cohort_node, DEF_NS.cohortName) or "all") if cohort_node else "all"
        
        metric_val = int(ttl_graph.value(metric, DEF_NS.metricValue) or 0)
        unit = str(ttl_graph.value(metric, DEF_NS.unit) or "")
        description = str(ttl_graph.value(metric, DEF_NS.description) or "")
        defined_in = str(ttl_graph.value(metric, DEF_NS.definedInFile) or str(ttl_path))
        
        connection.execute(
            "INSERT INTO patient_count_metrics (metric_id, study_id, site_name, cohort_name, metric_value, unit, description, source_file) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [metric_id, study_id, site_name, cohort_name, metric_val, unit, description, defined_in],
        )

    return connection


def get_database_connection(path: str | Path = DB_PATH) -> duckdb.DuckDBPyConnection:
    """Open the database and bootstrap it if the instance tables are missing[cite: 5]."""
    db_path = get_database_path(path)
    if not db_path.exists():
        return bootstrap_database(db_path)

    connection = duckdb.connect(str(db_path))
    required_tables = {
        "ontology_terms",
        "studies",
        "sites",
        "cohorts",
        "persons",
        "patient_count_metrics",
    }
    existing = {row[0] for row in connection.execute("SHOW TABLES").fetchall()}
    if not required_tables.issubset(existing):
        connection.close()
        return bootstrap_database(db_path)
    return connection


def list_patient_counts(connection: duckdb.DuckDBPyConnection | None = None) -> list[tuple]:
    """Return the patient count metrics ordered by value descending[cite: 5]."""
    if connection is None:
        connection = get_database_connection()

    return connection.execute(
        "SELECT metric_id, study_id, site_name, metric_value, unit FROM patient_count_metrics ORDER BY metric_value DESC"
    ).fetchall()


def summarize_study_metrics(connection: duckdb.DuckDBPyConnection | None = None) -> list[dict[str, Any]]:
    """Summarize patient metrics by study using the persistent DuckDB instance table[cite: 5]."""
    if connection is None:
        connection = get_database_connection()

    rows = connection.execute(
        "SELECT study_id, SUM(metric_value) AS total_patients, COUNT(*) AS metric_count FROM patient_count_metrics GROUP BY study_id ORDER BY study_id"
    ).fetchall()
    study_lookup = {
        row[0]: row[1] for row in connection.execute("SELECT study_id, study_name FROM studies").fetchall()
    }
    return [
        {
            "study_id": study_id,
            "study_name": study_lookup.get(study_id, "unknown"),
            "total_patients": total_patients,
            "metric_count": metric_count,
        }
        for study_id, total_patients, metric_count in rows
    ]