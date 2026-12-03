// Usa a internet quando há; sem ela, usa a cópia guardada
const CACHE = "desfoco-v1";

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const resposta = await fetch(e.request);
      if (resposta.ok) cache.put(e.request, resposta.clone());
      return resposta;
    } catch (erro) {
      const salva = await cache.match(e.request);
      if (salva) return salva;
      throw erro;
    }
  })());
});
