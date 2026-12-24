const CACHE = "notes-__VERSION__";
const SHELL = ["/", "/app.js", "/offline.html", "/manifest.webmanifest", "/icon-192.png"];

self.addEventListener("install", (event) => {
  // addAll fails as a whole, so a half-downloaded version is never installed.
  // "reload" skips the browser's HTTP cache, which could hold files of the old version.
  const requests = SHELL.map((url) => new Request(url, { cache: "reload" }));
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(requests)));
});

self.addEventListener("message", (event) => {
  if (event.data === "activate") self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    (async () => {
      for (const name of await caches.keys()) if (name !== CACHE) await caches.delete(name);
      await self.clients.claim();
    })(),
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  event.respondWith(
    (async () => {
      const cache = await caches.open(CACHE);
      const saved = await cache.match(event.request);
      if (saved) return saved;
      try {
        return await fetch(event.request);
      } catch (error) {
        if (event.request.mode === "navigate") return cache.match("/offline.html");
        throw error;
      }
    })(),
  );
});
