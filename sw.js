/* Service worker: giúp app mở nhanh và mở được khi mạng yếu.
   Khi sửa index.html, đổi số phiên bản bên dưới (v1 → v2) để máy tải bản mới. */
const CACHE = 'chitieu-v13';
const ASSETS = ['./', 'index.html', 'manifest.json',
  'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS.map(u => new Request(u, { cache: 'reload' })))));
  self.skipWaiting();
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys =>
    Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))));
  self.clients.claim();
});
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return; // dữ liệu Google Sheets: luôn lấy mới
  e.respondWith(
    fetch(e.request.url, { cache: 'no-cache' })     // hỏi lại máy chủ, không dùng bản cũ trong bộ nhớ đệm
      .then(res => { if (res.ok){ const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); } return res; })
      .catch(() => caches.match(e.request).then(r => r || caches.match('index.html')))
  );
});
