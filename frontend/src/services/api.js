const API = import.meta.env.VITE_API_URL || "";

async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `API error ${response.status}`);
  }
  return response.json();
}

export const api = {
  health: () => request("/health"),
  complaints: () => request("/api/complaints?limit=100"),
  clusters: () => request("/api/analysis/clusters"),
  recurrence: department => request(`/api/recurrence/${encodeURIComponent(department)}`),
  rootCause: department => request(`/api/root-cause/${encodeURIComponent(department)}`),
  incident: id => request(`/api/incidents/${id}`),
  analyzeIncident: id => request(`/api/root-cause/${id}/analyze`, { method: "POST" })
};
