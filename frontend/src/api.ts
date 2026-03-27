const API = import.meta.env.VITE_API_URL || "";

export async function fetchJson<T>(path: string): Promise<T> {
  const r = await fetch(`${API}${path}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json() as Promise<T>;
}

export async function postJson<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json() as Promise<T>;
}

export function authHeaders(): HeadersInit {
  const t = localStorage.getItem("inkscale_token");
  return t ? { Authorization: `Bearer ${t}` } : {};
}

export async function fetchAuth<T>(path: string): Promise<T> {
  const r = await fetch(`${API}${path}`, { headers: { ...authHeaders() } });
  if (!r.ok) throw new Error(await r.text());
  return r.json() as Promise<T>;
}

export async function postAuth<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json() as Promise<T>;
}

export async function deleteAuth(path: string): Promise<void> {
  const r = await fetch(`${API}${path}`, {
    method: "DELETE",
    headers: { ...authHeaders() },
  });
  if (!r.ok) throw new Error(await r.text());
}

export async function patchAdmin<T>(
  path: string,
  body: unknown,
  adminToken: string
): Promise<T> {
  const r = await fetch(`${API}${path}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      "X-Admin-Token": adminToken,
    },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json() as Promise<T>;
}

export async function fetchAdmin<T>(path: string, adminToken: string): Promise<T> {
  const r = await fetch(`${API}${path}`, {
    headers: { "X-Admin-Token": adminToken },
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json() as Promise<T>;
}
