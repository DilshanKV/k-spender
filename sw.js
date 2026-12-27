// Lets K-Spender open without internet. Online, it uses the newest version you uploaded.
// The "k-spender-" prefix keeps it apart from other apps on the same github.io address.
const CACHE = "k-spender-v2";
const FILES = ["./", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: "reload" })))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.startsWith("k-spender-") && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || !url.href.startsWith(self.registration.scope)) return;
  // The overview page is a normal web page. It must never replace the saved app.
  if (url.href.startsWith(self.registration.scope + "about")) return;
  const key = e.request.mode === "navigate" ? "./" : e.request;
  const online = fetch(e.request, { cache: "no-cache" }).then(async res => {
    if (res.ok) await (await caches.open(CACHE)).put(key, res.clone());
    return res;
  });
  e.waitUntil(online.catch(() => {}));
  e.respondWith((async () => {
    const saved = await (await caches.open(CACHE)).match(key);
    if (!saved) return online;
    // On a slow or missing connection, open the saved copy after 3 seconds.
    const slow = new Promise(r => setTimeout(r, 3000, saved));
    return Promise.race([online.then(res => (res.ok ? res : saved), () => saved), slow]);
  })());
});
