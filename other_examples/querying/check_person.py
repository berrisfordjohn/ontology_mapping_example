from rdflib import Graph, Namespace, RDF
from pathlib import Path

this_dir = Path(__file__).parent
root_dir = this_dir.parent.parent
data_dir = root_dir / 'data'
definitions_dir = root_dir / 'definitions'
instances_dir = root_dir / 'instances'

# Load your instances file
g = Graph()
g.parse(instances_dir /  "instances_data.ttl", format="turtle")

DEF_NS = Namespace("http://example.org/def#")

# 1. Check all classes present in the file
classes = set(g.objects(None, RDF.type))
print("Classes found in Turtle file:")
for c in classes:
    print(f"  - {c}")

# 2. Count Person instances
persons = list(g.subjects(RDF.type, DEF_NS.Person))
print(f"\nFound {len(persons)} instances of def:Person")

# 3. Print raw triples for the first Person (if found)
if persons:
    p = persons[0]
    print(f"\nTriples for {p}:")
    for predicate, obj in g.predicate_objects(p):
        print(f"  {predicate.split('#')[-1]} -> {obj}")