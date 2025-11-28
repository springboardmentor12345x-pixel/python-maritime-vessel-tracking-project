export const API_BASE = "http://127.0.0.1:8000/api";

export async function apiFetch(path, method = "GET", token = null, body = null) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = "Bearer " + token;
  const res = await fetch(API_BASE + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : null,
  });
  const text = await res.text();
  try {
    const data = text ? JSON.parse(text) : null;
    if (!res.ok) throw { status: res.status, data };
    return data;
  } catch (err) {
    // pass through parse errors or thrown objects
    if (err && err.data) throw err;
    throw { status: res.status, data: text };
  }
}
