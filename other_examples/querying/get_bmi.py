import duckdb
import rdflib
from pyshacl import validate
from pathlib import Path

this_dir = Path(__file__).parent
root_dir = this_dir.parent.parent
data_dir = root_dir / 'data'
definitions_dir = root_dir / 'definitions'

# 1. Query raw person metrics from DuckDB
duck_conn = duckdb.connect(data_dir / "metrics.duckdb")
persons_df = duck_conn.execute("""
    SELECT person_id, height_value, height_unit, weight_value, weight_unit 
    FROM persons
""").df()

# 2. Build the RDF Graph using data and ontology
data_graph = rdflib.Graph()
data_graph.parse(definitions_dir / "ontology.ttl", format="turtle")

DEF = rdflib.Namespace("http://example.org/def#")
XSD = rdflib.Namespace("http://www.w3.org/2001/XMLSchema#")

for _, row in persons_df.iterrows():
    person_uri = DEF[f"person_{row['person_id']}"]
    data_graph.add((person_uri, rdflib.RDF.type, DEF.Person))
    data_graph.add((person_uri, DEF.heightValue, rdflib.Literal(row['height_value'], datatype=XSD.decimal)))
    data_graph.add((person_uri, DEF.heightUnit, rdflib.Literal(row['height_unit'], datatype=XSD.string)))
    data_graph.add((person_uri, DEF.weightValue, rdflib.Literal(row['weight_value'], datatype=XSD.decimal)))
    data_graph.add((person_uri, DEF.weightUnit, rdflib.Literal(row['weight_unit'], datatype=XSD.string)))

# 3. Load SHACL rules shape and execute inferencing
shacl_graph = rdflib.Graph()
shacl_graph.parse(definitions_dir / "shacl.ttl", format="turtle")

# pyshacl evaluates sh:SPARQLRule and mutates data_graph with constructed triples
validate(
    data_graph,
    shacl_graph=shacl_graph,
    advanced=True,  # Enables SHACL Advanced Features / Rules
    inplace=True
)

# 4. SPARQL Query over the graph for persons with BMI > 25
query = """
PREFIX def: <http://example.org/def#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

SELECT ?person ?bmi
WHERE {
    ?person a def:Person ;
            def:bmi ?bmi .
    FILTER(?bmi > 25.0)
}
"""

results = data_graph.query(query)

print("Persons with BMI > 25:")
for row in results:
    print(f"ID: {row.person.split('#')[-1]} | BMI: {float(row.bmi):.2f}")