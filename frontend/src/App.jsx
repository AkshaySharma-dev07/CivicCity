
import { useEffect, useMemo, useState } from "react";
import {
  Activity, AlertTriangle, BarChart3, Building2, ChevronRight,
  CircleDot, Droplets, RefreshCw, Search, ShieldCheck, Waves,
  Zap, ClipboardList, BrainCircuit, Menu, X
} from "lucide-react";
import { api } from "./services/api";

const departments = [
  "All", "Water", "Roads", "Sanitation", "Electricity", "Drainage"
];

function App() {
  const [complaints, setComplaints] = useState([]);
  const [clusters, setClusters] = useState(null);
  const [health, setHealth] = useState(null);
  const [department, setDepartment] = useState("All");
  const [search, setSearch] = useState("");
  const [analysis, setAnalysis] = useState(null);
  const [incidentId, setIncidentId] = useState("4");
  const [incident, setIncident] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [section, setSection] = useState("Overview");
  const [mobileMenu, setMobileMenu] = useState(false);

  // Incident pattern filters
  const [clusterDepartment, setClusterDepartment] = useState("All");
  const [minClusterSize, setMinClusterSize] = useState("1");

  async function load() {
    setBusy(true);
    setError("");

    try {
      const [c, h, cl] = await Promise.all([
        api.complaints(),
        api.health(),
        api.clusters()
      ]);

      setComplaints(Array.isArray(c) ? c : []);
      setHealth(h);
      setClusters(cl);
    } catch (e) {
      setError(e.message + ". Check that the CivicCity API is running.");
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  const visible = useMemo(() => complaints.filter(c =>
    (department === "All" || c.department === department) &&
    `${c.description} ${c.ward} ${c.department}`
      .toLowerCase()
      .includes(search.toLowerCase())
  ), [complaints, department, search]);

  // Filter and sort detected complaint patterns
  const visibleClusters = useMemo(() => {
    const items = Array.isArray(clusters?.clusters)
      ? clusters.clusters
      : [];

    return items
      .filter(item =>
        clusterDepartment === "All" ||
        item.department === clusterDepartment
      )
      .filter(item =>
        Number(item.complaint_count || 0) >= Number(minClusterSize)
      )
      .sort((a, b) =>
        Number(b.complaint_count || 0) -
        Number(a.complaint_count || 0)
      );
  }, [clusters, clusterDepartment, minClusterSize]);

  const count = complaints.length;
  const open = complaints.filter(c => c.status === "open").length;
  const resolved = complaints.filter(c => c.status === "resolved").length;
  const rate = count ? Math.round(resolved / count * 100) : 0;

  async function runAnalysis() {
    setBusy(true);
    setError("");
    setAnalysis(null);

    try {
      const result = await api.rootCause(
        department === "All" ? "Water" : department
      );
      setAnalysis(result);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function loadIncident() {
    setBusy(true);
    setError("");
    setIncident(null);

    try {
      setIncident(await api.incident(incidentId));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function analyzeIncident() {
    setBusy(true);
    setError("");

    try {
      await api.analyzeIncident(incidentId);
      await loadIncident();
    } catch (e) {
      setError(e.message);
      setBusy(false);
    }
  }

  const nav = [
    ["Overview", BarChart3],
    ["Complaints", ClipboardList],
    ["Incidents", AlertTriangle],
    ["Investigation", BrainCircuit],
    ["Repeat Failure Autopsy", Activity]
  ];

  return (
    <div className="shell">
      <aside className={`sidebar ${mobileMenu ? "show" : ""}`}>
        <div className="brand">
          <div className="brand-icon">
            <Building2 size={23} />
          </div>
          <div>
            <b>CivicCity</b>
            <small>INTELLIGENCE PLATFORM</small>
          </div>
          <button
            className="close-menu"
            onClick={() => setMobileMenu(false)}
          >
            <X />
          </button>
        </div>

        <div className="workspace">
          <span className="live-dot" />
          CITY OPERATIONS <span className="ward">BHOPAL DEMO</span>
        </div>

        <div className="nav-label">WORKSPACE</div>

        {nav.map(([name, Icon]) => (
          <button
            key={name}
            className={`nav-item ${section === name ? "active" : ""}`}
            onClick={() => {
              setSection(name);
              setMobileMenu(false);
            }}
          >
            <Icon size={18} />
            {name}
            {section === name && <ChevronRight size={15} />}
          </button>
        ))}

        <div className="sidebar-bottom">
          <div className="status-card">
            <ShieldCheck size={19} />
            <div>
              <b>Evidence-first intelligence</b>
              <small>Hypotheses require verification</small>
            </div>
          </div>
          <small className="version">CIVICCITY · DEMO BUILD 1.0</small>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <button
            className="menu-button"
            onClick={() => setMobileMenu(!mobileMenu)}
          >
            <Menu />
          </button>

          <div>
            <span className="breadcrumb">Workspace /</span>{" "}
            <b>{section}</b>
          </div>

          <div className="top-right">
            <span className={`api-status ${health ? "online" : ""}`}>
              <i />
              {health ? "API Connected" : "API Offline"}
            </span>
            <button
              className="icon-button"
              onClick={load}
              title="Refresh data"
            >
              <RefreshCw size={17} />
            </button>
          </div>
        </header>

        <div className="content">
          <div className="page-heading">
            <div>
              <div className="eyebrow">
                GRIEVANCE ROOT-CAUSE INTELLIGENCE
              </div>
              <h1>
                {section === "Overview"
                  ? "City operations overview"
                  : section}
              </h1>
              <p>
                From recurring complaints to systemic incident prevention.
              </p>
            </div>

            <button className="refresh-button" onClick={load}>
              <RefreshCw size={15} /> Refresh data
            </button>
          </div>

          {error && (
            <div className="error">
              <AlertTriangle size={17} />
              {error}
            </div>
          )}

          {/* OVERVIEW */}
          {section === "Overview" && (
            <>
              <div className="hero">
                <div className="hero-copy">
                  <span className="hero-tag">
                    <span className="live-dot" />
                    PREVENTION-FIRST CIVIC INTELLIGENCE
                  </span>

                  <h2>
                    Don't just close complaints.
                    <br />
                    <em>Prevent the next one.</em>
                  </h2>

                  <p>
                    CivicCity connects recurring grievances into incidents,
                    investigates potential root causes, and tracks whether
                    interventions reduce repeat failures.
                  </p>

                  <button onClick={() => setSection("Investigation")}>
                    Investigate a pattern <ChevronRight size={16} />
                  </button>
                </div>

                <div className="hero-art">
                  <div className="orbit orbit1" />
                  <div className="orbit orbit2" />
                  <div className="orbit-core">
                    <Building2 size={42} />
                  </div>
                  <div className="orbit-node node1"><Droplets /></div>
                  <div className="orbit-node node2"><Zap /></div>
                  <div className="orbit-node node3"><Waves /></div>
                </div>
              </div>

              <div className="section-title">
                <div>
                  <h3>Operational snapshot</h3>
                  <p>Based on records returned by the connected API</p>
                </div>
                <span className="data-label">LIVE API DATA</span>
              </div>

              <div className="metrics">
                <Metric
                  icon={ClipboardList}
                  label="Total complaints"
                  value={count}
                  note="Retrieved records"
                  color="blue"
                />
                <Metric
                  icon={AlertTriangle}
                  label="Open complaints"
                  value={open}
                  note="Current open status"
                  color="amber"
                />
                <Metric
                  icon={ShieldCheck}
                  label="Resolved complaints"
                  value={resolved}
                  note="Current resolved status"
                  color="green"
                />
                <Metric
                  icon={Activity}
                  label="Resolution share"
                  value={`${rate}%`}
                  note="Resolved / retrieved"
                  color="purple"
                />
              </div>

              <div className="grid-two">
                <div className="panel">
                  <div className="panel-head">
                    <div>
                      <h3>Department distribution</h3>
                      <p>Complaint records by department</p>
                    </div>
                    <BarChart3 size={19} />
                  </div>

                  {departments.slice(1).map((d, i) => {
                    const n = complaints.filter(
                      c => c.department === d
                    ).length;

                    const max = Math.max(
                      1,
                      ...departments.slice(1).map(x =>
                        complaints.filter(c => c.department === x).length
                      )
                    );

                    return (
                      <div className="bar-row" key={d}>
                        <span>{d}</span>
                        <div className="bar-track">
                          <div
                            className={`bar-fill b${i}`}
                            style={{
                              width: `${count ? n / max * 100 : 0}%`
                            }}
                          />
                        </div>
                        <b>{n}</b>
                      </div>
                    );
                  })}
                </div>

                <div className="panel insight-panel">
                  <div className="panel-head">
                    <div>
                      <h3>Intelligence workflow</h3>
                      <p>How CivicCity approaches repeat failures</p>
                    </div>
                    <BrainCircuit size={19} />
                  </div>

                  {[
                    ["01", "Detect patterns", "Group related complaints across place and time."],
                    ["02", "Investigate causes", "Generate hypotheses with supporting evidence."],
                    ["03", "Prevent recurrence", "Assign interventions and track follow-up."],
                    ["04", "Verify outcomes", "Compare complaint levels before and after."]
                  ].map(x => (
                    <div className="workflow" key={x[0]}>
                      <span>{x[0]}</span>
                      <div>
                        <b>{x[1]}</b>
                        <small>{x[2]}</small>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}

          {/* COMPLAINTS */}
          {section === "Complaints" && (
            <div className="panel">
              <div className="table-toolbar">
                <div>
                  <h3>Complaint register</h3>
                  <p>{visible.length} records shown from API response</p>
                </div>

                <div className="filters">
                  <div className="search">
                    <Search size={15} />
                    <input
                      placeholder="Search complaints..."
                      value={search}
                      onChange={e => setSearch(e.target.value)}
                    />
                  </div>

                  <select
                    value={department}
                    onChange={e => setDepartment(e.target.value)}
                  >
                    {departments.map(d => (
                      <option key={d}>{d}</option>
                    ))}
                  </select>
                </div>
              </div>

              <ComplaintTable rows={visible} />
            </div>
          )}

          {/* INCIDENTS */}
          {section === "Incidents" && (
            <div className="panel">
              <div className="panel-head">
                <div>
                  <h3>Detected complaint patterns</h3>
                  <p>
                    Related complaints grouped by the analysis engine.
                    Patterns require investigation before being treated
                    as confirmed incidents.
                  </p>
                </div>
                <BrainCircuit />
              </div>

              {clusters ? (
                <>
                  <div className="metrics mini">
                    <Metric
                      label="Complaints analyzed"
                      value={clusters.complaints_analyzed ?? 0}
                    />
                    <Metric
                      label="Patterns detected"
                      value={clusters.clusters_detected ?? 0}
                    />
                    <Metric
                      label="Patterns displayed"
                      value={visibleClusters.length}
                    />
                  </div>

                  <div
                    className="filters"
                    style={{ margin: "22px 0", flexWrap: "wrap" }}
                  >
                    <label>
                      Department
                      <select
                        value={clusterDepartment}
                        onChange={e =>
                          setClusterDepartment(e.target.value)
                        }
                      >
                        {departments.map(d => (
                          <option key={d}>{d}</option>
                        ))}
                      </select>
                    </label>

                    <label>
                      Minimum complaints
                      <select
                        value={minClusterSize}
                        onChange={e =>
                          setMinClusterSize(e.target.value)
                        }
                      >
                        <option value="1">All patterns</option>
                        <option value="5">5 or more</option>
                        <option value="10">10 or more</option>
                        <option value="20">20 or more</option>
                        <option value="50">50 or more</option>
                      </select>
                    </label>
                  </div>

                  <div className="section-title">
                    <div>
                      <h3>Pattern register</h3>
                      <p>
                        Sorted by number of associated complaints.
                      </p>
                    </div>
                    <span className="data-label">
                      DETECTED · UNVERIFIED
                    </span>
                  </div>

                  {visibleClusters.length > 0 ? (
                    <div className="grid-two">
                      {visibleClusters.map(cluster => (
                        <div
                          className="panel"
                          key={cluster.cluster_id}
                          style={{ minWidth: 0 }}
                        >
                          <div className="panel-head">
                            <div>
                              <span className="unverified">
                                PATTERN #{cluster.cluster_id}
                              </span>
                              <h3 style={{ marginTop: 10 }}>
                                {cluster.department}
                              </h3>
                              <p>Department-level complaint group</p>
                            </div>
                            <CircleDot />
                          </div>

                          <div className="metrics mini">
                            <Metric
                              label="Linked complaints"
                              value={cluster.complaint_count}
                            />
                          </div>

                          <div style={{ margin: "16px 0" }}>
                            <small className="muted">
                              Sample complaint IDs
                            </small>
                            <p
                              style={{
                                lineHeight: 1.8,
                                overflowWrap: "anywhere"
                              }}
                            >
                              {(cluster.complaint_ids || [])
                                .slice(0, 12)
                                .map(id => `#${id}`)
                                .join(" · ")}

                              {(cluster.complaint_ids || []).length > 12
                                ? " · ..."
                                : ""}
                            </p>
                          </div>

                          <div
                            style={{
                              display: "flex",
                              justifyContent: "space-between",
                              alignItems: "center",
                              gap: 12,
                              flexWrap: "wrap"
                            }}
                          >
                            <span className="status in_progress">
                              Requires investigation
                            </span>

                            <button
                              className="primary"
                              onClick={() => {
                                setDepartment(cluster.department);
                                setAnalysis(null);
                                setSection("Investigation");
                              }}
                            >
                              Investigate pattern
                              <ChevronRight size={15} />
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="muted">
                      No patterns match these filters.
                    </p>
                  )}
                </>
              ) : (
                <p className="muted">
                  No cluster data available yet. Refresh the data.
                </p>
              )}
            </div>
          )}

          {/* INVESTIGATION */}
          {section === "Investigation" && (
            <div className="panel">
              <div className="panel-head">
                <div>
                  <h3>Root-cause investigation</h3>
                  <p>
                    Generate a department-level hypothesis.
                    Treat it as unverified until evidence confirms it.
                  </p>
                </div>
                <BrainCircuit />
              </div>

              <div className="analysis-controls">
                <label>
                  Department
                  <select
                    value={department === "All" ? "Water" : department}
                    onChange={e => setDepartment(e.target.value)}
                  >
                    {departments.slice(1).map(d => (
                      <option key={d}>{d}</option>
                    ))}
                  </select>
                </label>

                <button
                  className="primary"
                  disabled={busy}
                  onClick={runAnalysis}
                >
                  {busy ? "Analyzing..." : "Generate hypothesis"}
                </button>
              </div>

              {analysis && (
                <div className="hypothesis">
                  <span className="unverified">
                    UNVERIFIED HYPOTHESIS
                  </span>
                  <h3>{analysis.hypothesis}</h3>
                  <p>{analysis.complaint_count} complaints considered</p>

                  <h4>Evidence indicators</h4>
                  <ul>
                    {(analysis.evidence || []).map((e, i) => (
                      <li key={i}>{e}</li>
                    ))}
                  </ul>

                  <h4>Recommended investigation</h4>
                  <p>{analysis.recommended_action}</p>
                </div>
              )}
            </div>
          )}

          {/* REPEAT FAILURE AUTOPSY */}
          {section === "Repeat Failure Autopsy" && (
            <div className="panel">
              <div className="panel-head">
                <div>
                  <h3>Repeat Failure Autopsy</h3>
                  <p>
                    Inspect a saved incident, linked complaints,
                    hypotheses, interventions and metrics.
                  </p>
                </div>
                <Activity />
              </div>

              <div className="analysis-controls">
                <label>
                  Incident ID
                  <input
                    value={incidentId}
                    onChange={e => setIncidentId(e.target.value)}
                  />
                </label>

                <button
                  className="primary"
                  disabled={busy}
                  onClick={loadIncident}
                >
                  Load incident
                </button>

                <button
                  className="secondary"
                  disabled={busy || !incident}
                  onClick={analyzeIncident}
                >
                  Generate & save hypothesis
                </button>
              </div>

              {incident && (
                <div className="autopsy">
                  <h3>{incident.incident.title}</h3>
                  <span className="unverified">
                    {incident.incident.status.toUpperCase()}
                  </span>

                  <p>
                    {incident.incident.department} ·{" "}
                    {incident.incident.severity} severity
                  </p>

                  <div className="metrics mini">
                    <Metric
                      label="Linked complaints"
                      value={incident.complaints.length}
                    />
                    <Metric
                      label="Interventions"
                      value={incident.interventions.length}
                    />
                    <Metric
                      label="Hypotheses"
                      value={incident.root_cause_hypotheses.length}
                    />
                    <Metric
                      label="Recorded metrics"
                      value={incident.metrics.length}
                    />
                  </div>

                  <h4>Linked complaints</h4>
                  <ComplaintTable rows={incident.complaints} />

                  <h4>Saved root-cause hypotheses</h4>
                  <pre className="json">
                    {JSON.stringify(
                      incident.root_cause_hypotheses,
                      null,
                      2
                    )}
                  </pre>

                  <h4>Interventions & outcomes</h4>
                  <pre className="json">
                    {JSON.stringify(incident.interventions, null, 2)}
                  </pre>

                  <h4>Recurrence measurements</h4>
                  <pre className="json">
                    {JSON.stringify(incident.metrics, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          )}
        </div>

        <footer>
          <span>CIVICCITY</span>
          <span>We measure success by failures prevented, not tickets closed.</span>
          <span>Demo data may be synthetic.</span>
        </footer>
      </main>
    </div>
  );
}

function Metric({ icon: Icon, label, value, note, color = "blue" }) {
  return (
    <div className="metric">
      <div className={`metric-icon ${color}`}>
        {Icon && <Icon size={19} />}
      </div>
      <div>
        <small>{label}</small>
        <strong>{value}</strong>
        {note && <span>{note}</span>}
      </div>
    </div>
  );
}

function ComplaintTable({ rows }) {
  if (!rows?.length) {
    return <p className="muted">No complaint records returned.</p>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Complaint</th>
            <th>Department</th>
            <th>Ward</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((c, i) => (
            <tr key={c.id ?? i}>
              <td>#{c.id}</td>
              <td className="description">{c.description}</td>
              <td>{c.department}</td>
              <td>{c.ward || "—"}</td>
              <td>
                <span
                  className={`status ${String(c.status).replace(/\s/g, "-")}`}
                >
                  {c.status}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default App;
