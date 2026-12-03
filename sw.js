// Service worker: saves every file the app loads so it can open offline.
// Change CACHE (v1 -> v2) whenever you upload new code.
const CACHE = "fitness-v2";
const LOCAL = ["./", "index.html", "manifest.json", "icon-192.png", "icon-512.png",
  "app.py", "main.py", "energy.py", "nutrition.py", "workouts.py",
  "reports.py", "storage.py", "validation.py", "profile_user.py", "foods.csv"];
const STLITE = "https://cdn.jsdelivr.net/npm/@stlite/browser@1.1.0/build/";

self.addEventListener("install", (e) => {
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    const urls = [...LOCAL, STLITE + "stlite.js", STLITE + "stlite.css"];
    await Promise.all(urls.map((u) => cache.add(u).catch(() => {})));
    self.skipWaiting();
  })());
});

self.addEventListener("activate", (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k);
    await clients.claim();
  })());
});

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const same = new URL(e.request.url).origin === self.location.origin;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const save = (res) => { if (res && res.status === 200) cache.put(e.request, res.clone()); return res; };
    if (same) {   // our own files: network first, so updates show up
      try { return save(await fetch(e.request)); }
      catch { return (await cache.match(e.request)) || Response.error(); }
    }
    // libraries (stlite, Python): cache first
    return (await cache.match(e.request)) || save(await fetch(e.request));
  })());
});
