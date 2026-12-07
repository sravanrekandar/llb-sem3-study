'use strict';

const offlineRoot = new URL('./', document.baseURI).href;
const recordingsCache = 'sem3-study:recordings:' + offlineRoot;
const offlineSessions = new Map();

function paperRecordingUrls(s) {
  const {discussions, fullAnswers, expandedEssay} = audioBanks[s];
  const files = Object.values(fullAnswers || {}).flatMap(answer => answer.parts.map(partMediaUrl));
  if (expandedEssay?.parts) files.push(...expandedEssay.parts.map(partMediaUrl));
  for (const [key, clip] of Object.entries(discussions || {})) {
    files.push(discussionFile(s, key));
    const essay = storedEssay(s, key, clip);
    if (essay) files.push(essay.src);
  }
  return new Set(files.map(file => new URL(file, offlineRoot).href));
}

function offlinePanel(s) {
  if (!paperRecordingUrls(s).size) return '';
  if (window.Sem3App) return '<p class="muted">The recordings shown here are included in this app and play offline.</p>';
  if (!window.isSecureContext || !navigator.serviceWorker || !window.caches) {
    return '<section class="section"><h2>Offline listening</h2><p>Open the HTTPS study site in your browser to save recordings on this device.</p></section>';
  }
  return `<section class="section" data-offline-paper="${esc(s)}"><h2>Offline listening</h2>
    <p>Save this paper over Wi-Fi, or choose MP3s you already downloaded for it. Keep this tab open while saving.</p>
    <div class="toolbar"><button type="button" data-offline-save disabled>Save paper offline</button>
      <button type="button" data-offline-import disabled>Choose MP3s</button>
      <input type="file" accept=".mp3,audio/mpeg" multiple hidden>
      <button type="button" data-offline-remove hidden>Remove saved audio</button></div>
    <p class="muted" role="status" data-offline-status>Checking this device…</p></section>`;
}

function paintOfflinePanel(s) {
  const panel = document.querySelector('[data-offline-paper]');
  if (panel?.dataset.offlinePaper !== s) return;
  const state = offlineSessions.get(s);
  const count = state.saved.size;
  const total = state.urls.size;
  const save = panel.querySelector('[data-offline-save]');
  const remove = panel.querySelector('[data-offline-remove]');
  save.textContent = state.job === 'download' ? 'Pause download' : count === total ? 'Saved offline' :
    count ? 'Save remaining recordings' : 'Save paper offline';
  save.disabled = !state.ready || (state.job ? state.job !== 'download' : count === total);
  panel.querySelector('[data-offline-import]').disabled = !state.ready || Boolean(state.job);
  remove.hidden = !count;
  remove.disabled = Boolean(state.job);
  const label = count === total ? 'Ready offline.' : '';
  panel.querySelector('[data-offline-status]').textContent =
    [count + ' of ' + total + ' available recordings saved.', state.message || label].filter(Boolean).join(' ');
}

async function prepareStudyPages(s) {
  const registration = await navigator.serviceWorker.register(new URL('sw.js', offlineRoot));
  if (!registration.active) {
    const worker = registration.installing || registration.waiting;
    if (!worker) throw Error('Offline setup unavailable');
    await new Promise((resolve, reject) => {
      function check() {
        if (worker.state === 'activated' || worker.state === 'redundant') {
          worker.removeEventListener('statechange', check);
          if (worker.state === 'activated') resolve();
          else reject(Error('Could not save study pages'));
        }
      }
      worker.addEventListener('statechange', check);
      check();
    });
  }
  // The first visit can load the paper before the worker controls the page.
  const cache = await caches.open('sem3-study:shell:v1:' + offlineRoot);
  const paper = subject(s);
  const {discussions, fullAnswers, expandedEssay} = audioBanks[s];
  for (const [file, bank] of [[paper.audioFile, discussions], [paper.fullAudioFile, fullAnswers], [paper.expandedEssay?.file, expandedEssay]]) {
    if (file && bank) await cache.put(new URL(file, offlineRoot), new Response(JSON.stringify(bank), {
      headers: {'Content-Type': 'application/json'}
    }));
  }
}

async function saveRecording(cache, url, file) {
  // Check for an ID3 tag or MP3 frame so a server error page cannot count as a recording.
  const [a, b, c] = new Uint8Array(await file.slice(0, 3).arrayBuffer());
  if (!(a === 73 && b === 68 && c === 51) && !(a === 255 && (b & 224) === 224)) {
    throw Error('Invalid MP3');
  }
  const revision = new URL(url).searchParams.get('v');
  if (revision) {
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', await file.arrayBuffer()));
    const actual = Array.from(digest.slice(0, 6), byte => byte.toString(16).padStart(2, '0')).join('');
    if (actual !== revision) return false;
  }
  await cache.put(url, new Response(file, {headers: {'Content-Type': 'audio/mpeg', 'Content-Length': String(file.size)}}));
  return true;
}

async function changeOfflineAudio(s, action, files = []) {
  const state = offlineSessions.get(s);
  if (state.job) {
    if (action === 'download' && state.job === 'download') state.controller.abort();
    return;
  }
  if (action === 'remove' && !window.confirm('Remove the saved recordings for ' + subject(s).title + ' from this browser?')) return;
  state.job = action;
  state.controller = new AbortController();
  state.message = action === 'remove' ? 'Removing recordings…' : 'Preparing offline study pages…';
  paintOfflinePanel(s);
  try {
    const cache = await caches.open(recordingsCache);
    if (action === 'remove') {
      for (const url of state.saved) {
        await cache.delete(url);
        state.saved.delete(url);
      }
      state.message = 'Saved audio removed.';
      return;
    }
    await prepareStudyPages(s);
    if (action === 'download') {
      state.message = 'Downloading…';
      for (const url of state.urls) {
        if (state.saved.has(url)) continue;
        const response = await fetch(url, {signal: state.controller.signal});
        if (response.status !== 200) throw Error('MP3 unavailable');
        if (!await saveRecording(cache, url, await response.blob())) throw Error('Recording updated');
        state.saved.add(url);
        paintOfflinePanel(s);
      }
      state.message = 'Ready offline.';
    } else {
      const byName = new Map(Array.from(state.urls, url => [decodeURIComponent(new URL(url).pathname.split('/').pop()), url]));
      let skipped = 0;
      for (const file of files) {
        const url = byName.get(file.name);
        if (!url) { skipped++; continue; }
        if (state.saved.has(url)) continue;
        if (!await saveRecording(cache, url, file)) { skipped++; continue; }
        state.saved.add(url);
        paintOfflinePanel(s);
      }
      state.message = skipped ? skipped + ' unmatched. Choose this paper’s current MP3s with their original filenames.' :
        'Your selected recordings are available offline.';
    }
  } catch (error) {
    state.message = error.name === 'AbortError' ? 'Download paused. Resume when ready.' :
      error.name === 'QuotaExceededError' ? 'Storage is full. Free some space and try again.' :
      error.message === 'Recording updated' ? 'A recording was updated. Reload the paper to save its current version.' :
      action === 'import' ? 'Could not save the selection. Check the MP3s and try again.' :
      action === 'remove' ? 'Could not remove all recordings. Try again.' :
      'Download interrupted. Check your connection and try again. Completed recordings are kept.';
  } finally {
    state.job = null;
    paintOfflinePanel(s);
  }
}

async function initialiseOfflinePanel() {
  const panel = document.querySelector('[data-offline-paper]');
  if (!panel) return;
  const s = panel.dataset.offlinePaper;
  const picker = panel.querySelector('input[type=file]');
  panel.querySelector('[data-offline-save]').onclick = () => changeOfflineAudio(s, 'download');
  panel.querySelector('[data-offline-import]').onclick = () => picker.click();
  picker.onchange = () => {
    if (picker.files.length) changeOfflineAudio(s, 'import', Array.from(picker.files));
    picker.value = '';
  };
  panel.querySelector('[data-offline-remove]').onclick = () => changeOfflineAudio(s, 'remove');
  if (!offlineSessions.has(s)) {
    offlineSessions.set(s, {urls: paperRecordingUrls(s), saved: new Set(), ready: false, job: null, message: ''});
  }
  const state = offlineSessions.get(s);
  if (!state.job) {
    try {
      const cache = await caches.open(recordingsCache);
      const keys = await cache.keys();
      if (!state.job) {
        state.saved = new Set(keys.map(key => key.url).filter(url => state.urls.has(url)));
        state.ready = true;
      }
    } catch {
      state.ready = false;
      state.message = 'Browser storage is unavailable. Try a regular browser tab.';
    }
  }
  paintOfflinePanel(s);
}
