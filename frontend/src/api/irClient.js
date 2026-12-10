const API_BASE = "/api";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

export const irClient = {
  getStats: () => request("/stats"),
  reindex: (nDocs) =>
    request("/reindex", {
      method: "POST",
      body: JSON.stringify({ n_docs: Number(nDocs) }),
    }),
  search: ({ query, method, topK }) =>
    request("/search", {
      method: "POST",
      body: JSON.stringify({
        query,
        method,
        top_k: Number(topK),
      }),
    }),
};
