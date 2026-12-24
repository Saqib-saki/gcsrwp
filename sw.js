/* GCS Rawalpindi Portal — service worker
 * Strategy (v16.1): saved copy first, so the app opens at once even on slow mobile data;
 * every file is refreshed in the background, so an upload shows the next time the app is opened.
 * You never need to edit this file when you update data.json or index.html.
 */
const PREFIX = 'gcs-portal-';   // different for every college (tools/build.mjs), so one college's app never deletes another's saved copy
const CACHE = PREFIX + 'v107';
const SHELL = [
  './',
  './index.html',
  './timetable-engine.js',
  './timetable-engine-2.js',
  './timetable-bs.js',
  './timetable-star.js',
  './timetable-67.js',
  './timetable-dit.js',
  './data.json',
  './manifest.json',
  './icons/icon-192.png',
  './icons/college-logo.png',
  './icons/hed-logo.png',
  './icons/principal.jpg',
  './icons/icon-512.png',
  './icons/maskable-512.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-32.png'
];
const NETWORK_TIMEOUT_MS = 4000;

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => cache.addAll(SHELL.map((u) => new Request(u, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith(PREFIX) && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function withTimeout(promise, ms) {
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout')), ms);
    promise.then((r) => { clearTimeout(t); resolve(r); }, (e) => { clearTimeout(t); reject(e); });
  });
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;       // leave external links alone
  if (url.pathname.endsWith('/admin.html')) return;       // never cache the editor

  const isPage = req.mode === 'navigate';
  const cacheKey = isPage ? './index.html' : url.pathname.endsWith('/data.json') ? './data.json' : req;

  // a file asked for with "?v=…" (e.g. the fixture file) always comes from the network
  if (url.search && /[?&]v=/.test(url.search)) return;
  // v16.1: the app opens at once from the phone's saved copy; a fresh copy is fetched in the background and used next time.
  // Only when nothing is saved yet does it wait for the network.
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(cacheKey, { ignoreSearch: true }) || (isPage ? await cache.match('./index.html') : null);
    const net = fetch(isPage ? req : new Request(req, { cache: 'no-cache' })).then((fresh) => {
      if (fresh && fresh.ok) cache.put(cacheKey, fresh.clone());
      return fresh;
    });
    if (cached) { event.waitUntil(net.catch(() => {})); return cached; }
    try { return await withTimeout(net, 15000); }
    catch (err) { return new Response('Offline and not saved yet.', { status: 503, headers: { 'Content-Type': 'text/plain' } }); }
  })());
});
