"""
Flask web application for the Model project.

Provides:
- REST APIs for querying ontology and instance data
- Static file serving for the interactive visualization
- DuckDB integration through the ossie_model package
"""

from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from ossie_model import (
    load_ontology,
    load_yaml_instances,
    get_database_connection,
    bootstrap_database,
    list_patient_counts,
    summarize_study_metrics,
)

ROOT = Path(__file__).parent
STATIC_FOLDER = ROOT / "webapp" / "static"

print(f"[CONFIG] ROOT: {ROOT}")
print(f"[CONFIG] STATIC_FOLDER: {STATIC_FOLDER}")
print(f"[CONFIG] STATIC_FOLDER exists: {STATIC_FOLDER.exists()}")

app = Flask(__name__, static_folder=str(STATIC_FOLDER), static_url_path="/static")
CORS(app)


@app.route("/api/ontology", methods=["GET"])
def get_ontology():
    """Return the ontology vocabulary as JSON."""
    print("[DEBUG] get_ontology() called", flush=True)
    try:
        graph = load_ontology()
        terms = []
        seen = set()
        
        # Extract classes and properties
        from rdflib import RDF, OWL
        from rdflib.namespace import RDF as RDF_NS
        
        for subject in graph.subjects(RDF.type, OWL.Class):
            name = str(subject).split("#")[-1]
            if name not in seen:
                seen.add(name)
                terms.append({"name": name, "kind": "Class", "uri": str(subject)})
        
        for subject in graph.subjects(RDF.type, OWL.ObjectProperty):
            name = str(subject).split("#")[-1]
            if name not in seen:
                seen.add(name)
                terms.append({"name": name, "kind": "ObjectProperty", "uri": str(subject)})
        
        for subject in graph.subjects(RDF.type, OWL.DatatypeProperty):
            name = str(subject).split("#")[-1]
            if name not in seen:
                seen.add(name)
                terms.append({"name": name, "kind": "DatatypeProperty", "uri": str(subject)})
        
        print(f"[DEBUG] Returning {len(terms)} terms", flush=True)
        return jsonify({"success": True, "count": len(terms), "terms": terms})
    except Exception as e:
        print(f"[DEBUG] Exception in get_ontology: {e}", flush=True)
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/instances/patient-counts", methods=["GET"])
def get_patient_counts():
    """Return all patient count metrics from the database."""
    try:
        conn = get_database_connection()
        rows = list_patient_counts(conn)
        
        results = [
            {
                "metric_id": row[0],
                "study_id": row[1],
                "site_name": row[2],
                "metric_value": row[3],
                "unit": row[4],
            }
            for row in rows
        ]
        conn.close()
        
        return jsonify({"success": True, "count": len(results), "data": results})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/instances/summary", methods=["GET"])
def get_summary():
    """Return a summary of metrics by study."""
    try:
        conn = get_database_connection()
        summary = summarize_study_metrics(connection=conn)
        conn.close()
        
        return jsonify({"success": True, "data": summary})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/instances/query", methods=["POST"])
def query_instances():
    """Execute a custom SQL query on the instance database."""
    try:
        data = request.get_json()
        sql = data.get("sql")
        
        if not sql:
            return jsonify({"success": False, "error": "SQL query required"}), 400
        
        # Basic safety check: only allow SELECT
        if not sql.strip().upper().startswith("SELECT"):
            return jsonify({"success": False, "error": "Only SELECT queries allowed"}), 400
        
        conn = get_database_connection()
        result = conn.execute(sql).fetchall()
        conn.close()
        
        return jsonify({"success": True, "count": len(result), "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/instances/bootstrap", methods=["POST"])
def bootstrap():
    """Reinitialize the database from the YAML source."""
    try:
        bootstrap_database()
        return jsonify({"success": True, "message": "Database bootstrapped"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/", methods=["GET"])
def index():
    """Serve the main visualization page."""
    print("[DEBUG] index() called", flush=True)
    return send_from_directory(app.static_folder, "index.html")


@app.errorhandler(404)
def not_found(error):
    """Serve index.html for client-side routing, or 404 for API errors."""
    print(f"[DEBUG] 404 handler called for: {request.path}", flush=True)
    if request.path.startswith("/api/"):
        return jsonify({"success": False, "error": "Not found"}), 404
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    print("Flask app routes:")
    for rule in app.url_map.iter_rules():
        print(f"  {rule}")
    print("\nStarting Flask server on port 8000...")
    app.run(debug=True, host="0.0.0.0", port=8000)
