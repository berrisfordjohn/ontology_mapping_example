// OSSIE Concept Map - Flask API Integration
// Displays ontology structure and queries live instance data

const graphData = {
  nodes: [
    {
      id: 'study',
      label: 'Study',
      subtitle: 'Clinical study',
      x: 140,
      y: 120,
      color: '#38bdf8',
      detail: {
        title: 'Study',
        description: 'The clinical or research context in which the metric is reported.',
        body: `studyId: "STUDY-001"\nstudyName: "Cardiac Monitoring Trial"`,
        path: 'study.id / study.name',
        mapping: ['study', 'STUDY-001', 'Cardiac Monitoring Trial']
      }
    },
    {
      id: 'metric',
      label: 'StudyMetric',
      subtitle: 'OWL concept',
      x: 420,
      y: 120,
      color: '#34d399',
      detail: {
        title: 'StudyMetric',
        description: 'A metric defined within the context of a study.',
        body: `class StudyMetric\n  subClassOf Metric\n  hasStudy exactly 1 Study`,
        path: 'study.metrics[*].name',
        mapping: ['StudyMetric', 'hasStudy', 'study']
      }
    },
    {
      id: 'patientCount',
      label: 'PatientCountMetric',
      subtitle: 'Enrollment metric',
      x: 700,
      y: 120,
      color: '#fbbf24',
      detail: {
        title: 'PatientCountMetric',
        description: 'Counts the number of patients in the study or a cohort.',
        body: `unit: "patients"\nmetricValue: 128\nsource: ossie_metric_example_data.yaml`,
        path: 'study.metrics[0].value / unit',
        mapping: ['patient_count', '128', 'patients', 'PatientCountMetric']
      }
    },
    {
      id: 'duckdb',
      label: 'DuckDB',
      subtitle: 'Instance store',
      x: 420,
      y: 320,
      color: '#8b5cf6',
      detail: {
        title: 'Persistent DuckDB',
        description: 'File-backed database storing instance data from YAML.',
        body: `ossie_metrics.duckdb\nTables:\n  - studies\n  - sites\n  - cohorts\n  - patient_count_metrics`,
        path: 'data/ossie_metrics.duckdb',
        mapping: ['duckdb', 'persistent', 'instance', 'store']
      }
    },
    {
      id: 'mapping',
      label: 'R2RML',
      subtitle: 'Ontology mapping',
      x: 700,
      y: 320,
      color: '#f97316',
      detail: {
        title: 'R2RML Mapping',
        description: 'W3C standard mapping from database tables to ontology concepts.',
        body: `definitions/ossie_mapping.ttl\nTriplesMap entries:\n  - StudyMapping\n  - SiteMapping\n  - CohortMapping\n  - PatientCountMetricMapping`,
        path: 'definitions/ossie_mapping.ttl',
        mapping: ['R2RML', 'TriplesMap', 'logicalTable', 'class']
      }
    }
  ],
  edges: [
    { from: 'study', to: 'metric', label: 'hasStudy', fromAnchor: [1, 0.5], toAnchor: [0, 0.5] },
    { from: 'metric', to: 'patientCount', label: 'subclassOf', fromAnchor: [1, 0.5], toAnchor: [0, 0.5] },
    { from: 'patientCount', to: 'duckdb', label: 'persistedIn', fromAnchor: [0.5, 1], toAnchor: [0.5, 0] },
    { from: 'duckdb', to: 'mapping', label: 'mappedBy', fromAnchor: [1, 0.5], toAnchor: [0, 0.5] },
    { from: 'mapping', to: 'study', label: 'definesStructure', fromAnchor: [0, 0.75], toAnchor: [1, 0.75] }
  ]
};

const svg = document.getElementById('graph');
const details = document.getElementById('details');
const instancesDisplay = document.getElementById('instances-display');

let ontologyData = null;
let instancesData = null;

function escapeHtml(value) {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

async function fetchApi(endpoint) {
  try {
    const response = await fetch(`/api${endpoint}`);
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.error(`API error on ${endpoint}:`, error);
    return null;
  }
}

async function loadOntology() {
  const data = await fetchApi('/ontology');
  if (data && data.success) {
    ontologyData = data;
    const html = `
      <div class="card">
        <h4>Ontology Vocabulary (${data.count} terms)</h4>
        <ul class="term-list">
          ${data.terms.map(t => `<li><strong>${t.name}</strong> <span class="term-kind">${t.kind}</span></li>`).join('')}
        </ul>
      </div>
    `;
    instancesDisplay.innerHTML = html;
  }
}

async function loadPatientCounts() {
  const data = await fetchApi('/instances/patient-counts');
  if (data && data.success) {
    instancesData = data;
    const html = `
      <div class="card">
        <h4>Patient Count Metrics (${data.count} records)</h4>
        <table class="data-table">
          <thead>
            <tr>
              <th>Metric ID</th>
              <th>Study ID</th>
              <th>Site</th>
              <th>Value</th>
              <th>Unit</th>
            </tr>
          </thead>
          <tbody>
            ${data.data.slice(0, 10).map(row => `
              <tr>
                <td class="code">${row.metric_id}</td>
                <td>${row.study_id}</td>
                <td>${row.site_name}</td>
                <td class="number">${row.metric_value}</td>
                <td>${row.unit}</td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `;
    instancesDisplay.innerHTML = html;
  }
}

async function loadSummary() {
  const data = await fetchApi('/instances/summary');
  if (data && data.success) {
    const html = `
      <div class="card">
        <h4>Study Summary</h4>
        <ul class="summary-list">
          ${data.data.map(s => `
            <li>
              <strong>${s.study_name}</strong> <span class="code">${s.study_id}</span><br>
              <small>${s.total_patients} patients across ${s.metric_count} metrics</small>
            </li>
          `).join('')}
        </ul>
      </div>
    `;
    instancesDisplay.innerHTML = html;
  }
}

function drawArrowMarker() {
  const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
  const marker = document.createElementNS('http://www.w3.org/2000/svg', 'marker');
  marker.setAttribute('id', 'arrowhead');
  marker.setAttribute('markerWidth', '10');
  marker.setAttribute('markerHeight', '10');
  marker.setAttribute('refX', '9');
  marker.setAttribute('refY', '3');
  marker.setAttribute('orient', 'auto');
  marker.setAttribute('markerUnits', 'strokeWidth');

  const polygon = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  polygon.setAttribute('d', 'M0,0 L0,6 L9,3 z');
  polygon.setAttribute('fill', '#94a3b8');

  marker.appendChild(polygon);
  defs.appendChild(marker);
  svg.appendChild(defs);
}

function nodeWidth(label) {
  return Math.max(170, label.length * 9 + 30);
}

function renderGraph() {
  drawArrowMarker();

  const nodeMap = new Map(graphData.nodes.map((node) => [node.id, node]));

  graphData.edges.forEach((edge) => {
    const from = nodeMap.get(edge.from);
    const to = nodeMap.get(edge.to);

    const x1 = from.x + (edge.fromAnchor ? edge.fromAnchor[0] * nodeWidth(from.label) : 0);
    const y1 = from.y + (edge.fromAnchor ? edge.fromAnchor[1] * 48 : 0);
    const x2 = to.x + (edge.toAnchor ? edge.toAnchor[0] * nodeWidth(to.label) : 0);
    const y2 = to.y + (edge.toAnchor ? edge.toAnchor[1] * 48 : 0);

    const midX = (x1 + x2) / 2;
    const midY = (y1 + y2) / 2;

    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('class', 'edge-path');
    path.setAttribute('d', `M ${x1} ${y1} Q ${midX} ${midY - 10}, ${x2} ${y2}`);
    svg.appendChild(path);

    const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    label.setAttribute('class', 'edge-label');
    label.setAttribute('x', midX);
    label.setAttribute('y', midY - 18);
    label.textContent = edge.label;
    svg.appendChild(label);
  });

  graphData.nodes.forEach((node) => {
    const width = nodeWidth(node.label);
    const height = 54;

    const group = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    group.setAttribute('class', 'node');
    group.setAttribute('tabindex', '0');
    group.style.cursor = 'pointer';

    const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    rect.setAttribute('x', node.x - width / 2);
    rect.setAttribute('y', node.y - height / 2);
    rect.setAttribute('width', width);
    rect.setAttribute('height', height);
    rect.setAttribute('fill', node.color);

    const labelText = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    labelText.setAttribute('x', node.x);
    labelText.setAttribute('y', node.y - 4);
    labelText.textContent = node.label;

    const subtitleText = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    subtitleText.setAttribute('x', node.x);
    subtitleText.setAttribute('y', node.y + 16);
    subtitleText.setAttribute('class', 'subtitle');
    subtitleText.textContent = node.subtitle;

    group.appendChild(rect);
    group.appendChild(labelText);
    group.appendChild(subtitleText);

    group.addEventListener('click', () => showDetails(node));
    group.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        showDetails(node);
      }
    });

    svg.appendChild(group);
  });
}

function showDetails(node) {
  const detailHtml = `
    <div class="card">
      <h3>${node.detail.title}</h3>
      <p>${node.detail.description}</p>
      <pre>${node.detail.body}</pre>
      <ul class="meta-list">
        <li><strong>Path:</strong> ${node.detail.path}</li>
        <li><strong>Mapping:</strong> ${node.detail.mapping.join(' → ')}</li>
      </ul>
    </div>
  `;

  details.innerHTML = detailHtml;

  // Load different instance data based on node
  if (node.id === 'metric') {
    loadOntology();
  } else if (node.id === 'patientCount') {
    loadPatientCounts();
  } else if (node.id === 'duckdb') {
    loadSummary();
  }
}

async function init() {
  renderGraph();
  showDetails(graphData.nodes[1]);
}

init();
