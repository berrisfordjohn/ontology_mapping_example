# Webapp Architecture Evaluation

## Current Approach: Static HTML/JS Webapp (Before)

### Strengths
- **Zero dependencies**: Pure HTML/CSS/JavaScript, no server-side code required
- **Fast load time**: Single static files served via simple HTTP
- **No compilation**: Changes are immediately visible in the browser
- **Good visualization**: SVG concept map is clean and interactive
- **Self-contained**: Works standalone with just a web server

### Weaknesses
- **Hardcoded data**: The concept graph and highlights are baked into JavaScript
- **No live data**: Cannot query the DuckDB instance database
- **File path fragility**: Relative paths to YAML and RDF files break easily
- **Not Python-native**: Logic divorced from the actual model
- **No extensibility**: Hard to add new queries or data views without JavaScript
- **No API access**: An AI agent cannot programmatically access the data
- **Data duplication**: Graph metadata is manually maintained separately from ontology
- **Limited interactivity**: Cannot drill down into actual instance records

---

## New Approach: Flask-Based with REST APIs (After)

### Architecture
```
Client (Browser)
    ↓
    HTTP / JSON
    ↓
Flask Web Server (app.py)
    ├── Static file serving (HTML, CSS, JS)
    ├── REST API endpoints (/api/*)
    └── Python business logic
         ├── ossie_model package
         │   ├── OWL ontology parsing
         │   ├── R2RML mapping loader
         │   └── DuckDB connector
         └── Live data queries
```

### Strengths
- **Python-native**: Leverages the ossie_model package directly
- **Live data**: Queries the actual DuckDB database in real-time
- **REST APIs**: Clear, extensible endpoints for different queries
- **Programmatic access**: AI agents can query `/api/instances/*` endpoints
- **Cleaner separation**: Frontend gets data via APIs, not file paths
- **Easy to extend**: Add new endpoints without modifying HTML
- **Consistent logic**: All business logic stays in Python
- **Self-documenting APIs**: `POST /api/instances/query` allows custom SQL
- **Dynamic content**: Instance data updates automatically in the UI

### Weaknesses
- **Requires Python server**: Cannot be purely static
- **More dependencies**: Flask, flask-cors added to project
- **Slightly slower startup**: Python interpreter must start
- **More complexity**: Backend + frontend coordination
- **Database access control**: SQL injection risks (mitigated with SELECT-only check)

---

## Recommendation

### For this Python project: **Flask-based approach is better**

**Rationale:**
1. **Core requirement**: This is a Python package project (`ossie-model`), not a front-end project
2. **Data integrity**: The database is the source of truth; the UI should query it live
3. **AI integration**: Future feature requests will involve AI agents querying the APIs
4. **Maintainability**: Keep logic in Python, not scattered across JavaScript
5. **Extensibility**: Easy to add new query endpoints as requirements grow
6. **Pattern alignment**: REST APIs are standard for semantic data services

### Migration Summary
- ✅ Kept the clean SVG visualization (no changes to rendering)
- ✅ Replaced hardcoded data with API calls
- ✅ Added Flask server with OWL, R2RML, and DuckDB integration
- ✅ Implemented REST APIs for:
  - `/api/ontology` - list ontology terms
  - `/api/instances/patient-counts` - query patient count metrics
  - `/api/instances/summary` - get study-level summary
  - `/api/instances/query` - custom SQL SELECT queries
  - `/api/instances/bootstrap` - reinitialize database
- ✅ Updated HTML/CSS/JS to use the APIs
- ✅ Added Flask + flask-cors to dependencies

### Next Steps (Optional Enhancements)
1. Add authentication if needed
2. Implement GraphQL endpoint for more flexible queries
3. Add WebSocket support for real-time data streaming
4. Create CLI tool that uses the same APIs
5. Add metrics/monitoring endpoints
6. Implement caching layer for frequently accessed queries
