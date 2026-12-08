'use strict';

const root = self.registration.scope;
const shellCache = 'sem3-study:shell:v1:' + root;
const audioCache = 'sem3-study:recordings:' + root;
const atRoot = path => new URL(path, root).href;
const index = atRoot('index.html');
const shellFiles = ['index.html', 'assets/style.css', 'assets/app.js', 'assets/case-briefs.js', 'assets/answers.js', 'assets/audio.js', 'assets/offline.js'];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(shellCache);
    const catalogUrl = atRoot('data/catalog.json');
    const response = await fetch(catalogUrl, {cache: 'reload'});
    if (!response.ok) throw Error('Study catalog unavailable');
    const catalog = await response.clone().json();
    const files = catalog.subjects.flatMap(s => [s.file, s.answersFile || 'data/answers/' + s.id + '.json']);
    await cache.addAll([...shellFiles, ...files].map(path => new Request(atRoot(path), {cache: 'reload'})));
    await cache.put(catalogUrl, response);
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));

async function recording(request) {
  const cache = await caches.open(audioCache);
  const saved = await cache.match(request.url);
  if (!saved) return fetch(request);
  const range = request.headers.get('Range');
  if (!range) return saved;
  // Mobile media players request individual byte ranges, including suffixes when seeking.
  const match = /^bytes=(\d*)-(\d*)$/i.exec(range);
  if (!match || (!match[1] && !match[2])) return saved;
  const file = await saved.blob();
  const start = match[1] ? Number(match[1]) : Math.max(0, file.size - Number(match[2]));
  const end = match[1] && match[2] ? Math.min(Number(match[2]), file.size - 1) : file.size - 1;
  if (start > end || start >= file.size) {
    return new Response(null, {status: 416, headers: {'Content-Range': 'bytes */' + file.size}});
  }
  return new Response(file.slice(start, end + 1), {status: 206, headers: {
    'Content-Type': 'audio/mpeg', 'Accept-Ranges': 'bytes', 'Content-Length': String(end - start + 1),
    'Content-Range': 'bytes ' + start + '-' + end + '/' + file.size
  }});
}

async function studyFile(request, key) {
  const cache = await caches.open(shellCache);
  const saved = await cache.match(key);
  const controller = new AbortController();
  const timer = saved && setTimeout(() => controller.abort(), 2500);
  try {
    const fresh = await fetch(request, {signal: controller.signal});
    if (fresh.ok) {
      // A full storage quota should still allow the online page to open.
      try { await cache.put(key, fresh.clone()); } catch { /* Use the network response. */ }
    }
    return !fresh.ok && saved ? saved : fresh;
  } catch (error) {
    if (saved) return saved;
    throw error;
  } finally { clearTimeout(timer); }
}

self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== 'GET' || !url.href.startsWith(root)) return;
  const path = url.pathname.slice(new URL(root).pathname.length);
  if (path.startsWith('assets/audio/') && path.endsWith('.mp3')) {
    event.respondWith(recording(request));
  } else if (path === '' || path === 'index.html') {
    event.respondWith(studyFile(request, index));
  } else if (shellFiles.includes(path) || (path.startsWith('data/') && path.endsWith('.json'))) {
    event.respondWith(studyFile(request, request.url));
  }
});
