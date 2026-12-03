// Service worker: saves every file the app loads so it can open offline.
// Change CACHE (v3 -> v4) whenever you upload new code.
const CACHE = "fitness-v3";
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
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.protocol !== "http:" && url.protocol !== "https:") return;

  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const find = (r) => cache.match(r, { ignoreSearch: true, ignoreVary: true });
    // opaque = files loaded without CORS (for example scripts inside workers)
    const save = (res) => {
      if (res && (res.status === 200 || res.type === "opaque")) {
        cache.put(req, res.clone()).catch(() => {});
      }
      return res;
    };

    if (url.origin === self.location.origin) {
      // our own files: network first, so updates show up
      try { return save(await fetch(req)); }
      catch (err) {
        const hit = await find(req);
        if (hit) return hit;
        if (req.mode === "navigate") {
          const page = (await find("./index.html")) || (await find("./"));
          if (page) return page;
        }
        return Response.error();
      }
    }
    // libraries (stlite, Python): cache first
    const hit = await find(req);
    if (hit) return hit;
    return save(await fetch(req));
  })());
});
