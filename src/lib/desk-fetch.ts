export function deskFetch(path: string, init: RequestInit = {}) {
  const headers = new Headers(init.headers);
  headers.set("x-shorts-desk", "1");
  return fetch(path, { ...init, headers });
}
