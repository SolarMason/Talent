/**
 * NEPA·PRO Talent — Service Worker
 * v1.1 — adds resources.html + Field Guide PDF runtime caching
 *
 * Strategy:
 *   - Precache core shell on install (HTML, icons, manifest, share assets)
 *   - Cache-first for static assets (icons, og image, qr, css, fonts)
 *   - Network-first with cache fallback for HTML/navigation requests
 *   - Stale-while-revalidate for /assets/resources/*.pdf (Field Guide)
 *   - Offline fallback served from cache when network is unavailable
 */

const VERSION = 'np-talent-v1.1.0';
const STATIC_CACHE = `${VERSION}-static`;
const RUNTIME_CACHE = `${VERSION}-runtime`;
const PDF_CACHE = `${VERSION}-pdfs`;

const PRECACHE_URLS = [
  '/',
  '/index.html',
  '/resources.html',
  '/manifest.json',
  '/assets/favicon.ico',
  '/assets/icon-180.png',
  '/assets/icon-192.png',
  '/assets/icon-512.png',
  '/assets/apple-touch-icon.png',
  '/assets/og-image.jpg',
  '/assets/qr-code.png'
];

// ---------- INSTALL ----------
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(STATIC_CACHE)
      .then((cache) => cache.addAll(PRECACHE_URLS))
      .then(() => self.skipWaiting())
  );
});

// ---------- ACTIVATE ----------
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => !key.startsWith(VERSION))
          .map((key) => caches.delete(key))
      )
    ).then(() => self.clients.claim())
  );
});

// ---------- FETCH ----------
self.addEventListener('fetch', (event) => {
  const { request } = event;

  // Only handle GET requests
  if (request.method !== 'GET') return;

  const url = new URL(request.url);

  // Skip cross-origin (let the browser handle Google Fonts, analytics, etc.)
  if (url.origin !== self.location.origin) return;

  // Field Guide PDFs → stale-while-revalidate (serve cached fast, refresh in background)
  if (url.pathname.startsWith('/assets/resources/') && url.pathname.endsWith('.pdf')) {
    event.respondWith(
      caches.open(PDF_CACHE).then((cache) =>
        cache.match(request).then((cached) => {
          const fetchPromise = fetch(request).then((response) => {
            if (response.ok) cache.put(request, response.clone());
            return response;
          }).catch(() => cached);
          return cached || fetchPromise;
        })
      )
    );
    return;
  }

  // Navigation/HTML requests → network-first
  if (request.mode === 'navigate' || request.headers.get('accept')?.includes('text/html')) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          const copy = response.clone();
          caches.open(RUNTIME_CACHE).then((cache) => cache.put(request, copy));
          return response;
        })
        .catch(() =>
          caches.match(request).then((cached) => cached || caches.match('/index.html'))
        )
    );
    return;
  }

  // Static assets → cache-first
  event.respondWith(
    caches.match(request).then((cached) => {
      if (cached) return cached;
      return fetch(request).then((response) => {
        if (response.ok && response.type === 'basic') {
          const copy = response.clone();
          caches.open(RUNTIME_CACHE).then((cache) => cache.put(request, copy));
        }
        return response;
      }).catch(() => caches.match('/index.html'));
    })
  );
});

// ---------- MESSAGE ----------
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});
