const CACHE_NAME = 'digital-nangle-v1';
const ASSETS = [
  '/',
  '/static/css/main.css',
  '/static/js/main.js',
  '/static/offline.html',
  '/static/media/favicon.svg',
  '/static/manifest.webmanifest',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) => cache.addAll(ASSETS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request).catch(() => caches.match('/static/offline.html'))
    );
    return;
  }

  if (url.pathname.startsWith('/api/v1/news')) {
    event.respondWith(networkFirst(request));
    return;
  }

  if (ASSETS.includes(url.pathname)) {
    event.respondWith(cacheFirst(request));
    return;
  }
});

async function cacheFirst(request) {
  const cache = await caches.open(CACHE_NAME);
  const cached = await cache.match(request);
  return (
    cached ||
    fetch(request).then((response) => {
      cache.put(request, response.clone());
      return response;
    })
  );
}

async function networkFirst(request) {
  const cache = await caches.open(CACHE_NAME);
  try {
    const response = await fetch(request);
    cache.put(request, response.clone());
    return response;
  } catch (err) {
    const cached = await cache.match(request);
    return (
      cached ||
      new Response(JSON.stringify({ status: 'error', message: 'offline' }), {
        headers: { 'Content-Type': 'application/json' },
        status: 503,
      })
    );
  }
}
