// Hari Baik Adik: simpanan luar talian. Tukar VERSI setiap kali index.html dikemas kini.
const VERSI = 'hba-r20';
const ASAS = ['./', './index.html', './manifest.webmanifest', './privasi.html', './ikon/ikon-192.png', './ikon/ikon-512.png', './ikon/apple-touch-icon.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(VERSI).then(c => c.addAll(ASAS)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== VERSI).map(x => caches.delete(x)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.pathname.includes('/api/') || u.pathname.includes('/kenali/') || u.pathname.endsWith('.mp4') || e.request.headers.has('range')) return;
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(VERSI).then(x => x.put('./index.html', c)); return r; }).catch(() => caches.match('./index.html')));
    return;
  }
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
    if (r.ok || r.type === 'opaque') { const c = r.clone(); caches.open(VERSI).then(x => x.put(e.request, c)); }
    return r;
  })));
});
