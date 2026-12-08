'use strict';

const audioGroups = {
  source: 'Internal questions',
  past: 'Previous-year additions',
  A: 'Short answers',
  B: 'Essay answers',
  C: 'Problems'
};
const audioBanks = {};
const pendingAudioBanks = {};
const hasQuestionAudio = paper => Boolean(paper.fullAudioFile || paper.audioFile);

const playbackSpeeds = [0.75, 0.9, 1, 1.1, 1.25, 1.5, 1.75, 2];
const speedPreferenceKey = 'sem3-study:audio-speed';
let audioSpeed = 1;
try {
  const preference = Number(localStorage.getItem(speedPreferenceKey));
  if (playbackSpeeds.includes(preference)) audioSpeed = preference;
} catch { /* Use the original pace when browser storage is unavailable. */ }

function audioControls(file, label) {
  const options = playbackSpeeds.map(rate =>
    `<option value="${rate}"${rate === audioSpeed ? ' selected' : ''}>${rate}×${rate === 1 ? ' (original)' : ''}</option>`).join('');
  return `<audio controls controlslist="noplaybackrate" preload="metadata" src="${esc(file)}" aria-label="${esc(label)}"></audio>
    <label class="audio-speed">Playback speed <select data-audio-speed>${options}</select></label>`;
}

function applyAudioSpeed(player) {
  player.defaultPlaybackRate = audioSpeed;
  player.playbackRate = audioSpeed;
}

function setAudioSpeed(rate) {
  if (!playbackSpeeds.includes(rate)) return;
  audioSpeed = rate;
  try { localStorage.setItem(speedPreferenceKey, String(rate)); } catch { /* Keep the session choice. */ }
  view.querySelectorAll('[data-audio-speed]').forEach(select => { select.value = String(rate); });
  view.querySelectorAll('.question-audio audio').forEach(applyAudioSpeed);
}

async function fetchAudioBank(file) {
  if (!file) return {};
  try {
    const response = await fetch(file);
    if (response.ok) return await response.json();
  } catch { /* Let the printed answer and any other recordings remain accessible. */ }
  return null;
}

function usableExpandedEssay(essay) {
  return Number.isFinite(essay?.wordCount) && Array.isArray(essay.sections) && essay.sections.length > 0 &&
    essay.sections.every(section => section?.heading && typeof section.text === 'string') &&
    Array.isArray(essay.parts) && essay.parts.length > 0 && essay.parts.every(part =>
      part?.src && Number.isFinite(part.seconds) && Array.isArray(part.turns) &&
      part.turns.every(turn => turn?.speaker && typeof turn.text === 'string') &&
      (!part.localTurns || Array.isArray(part.localTurns)));
}

function loadPaperAudio(s) {
  if (!pendingAudioBanks[s]) {
    const paper = subject(s);
    pendingAudioBanks[s] = Promise.all([
      fetchAudioBank(paper.audioFile),
      fetchAudioBank(paper.fullAudioFile),
      paper.expandedEssay && fetchAudioBank(paper.expandedEssay.file)
    ]).then(([discussions, fullAnswers, expandedEssay]) => {
      audioBanks[s] = {discussions, fullAnswers, expandedEssay: usableExpandedEssay(expandedEssay) ? expandedEssay : null};
    });
  }
  return pendingAudioBanks[s];
}

function audioPlaceholder(s, key, group) {
  return `<div data-audio-paper="${esc(s)}" ${key ? `data-question="${esc(key)}"` : `data-group="${esc(group)}"`}>
    <p class="muted">Loading question audio…</p></div>`;
}

function initialiseAudioControls() {
  const placeholder = view.querySelector('[data-audio-paper]');
  if (placeholder) {
    const {audioPaper: s, question, group} = placeholder.dataset;
    loadPaperAudio(s).then(() => {
      if (!placeholder.isConnected) return;
      placeholder.outerHTML = question ? audioPanel(s, question) : audioIndexContent(s, group);
      initialiseAudioControls();
    });
    return;
  }
  initialiseOfflinePanel();
  view.querySelectorAll('.question-audio audio').forEach(applyAudioSpeed);
  view.querySelectorAll('[data-audio-playlist]').forEach(initialisePlaylist);
}

function initialisePlaylist(section) {
  const player = section.querySelector('audio');
  const buttons = Array.from(section.querySelectorAll('[data-audio-part]'));
  const status = section.querySelector('[data-part-status]');
  let current = 0;

  function playPart(index) {
    buttons[current].removeAttribute('aria-current');
    const button = buttons[index];
    current = index;
    button.setAttribute('aria-current', 'true');
    player.src = button.dataset.audioPart;
    player.setAttribute('aria-label', button.textContent);
    status.textContent = button.textContent;
    applyAudioSpeed(player);
    player.play().catch(() => {
      if (section.isConnected && current === index && player.paused) {
        status.textContent = button.textContent + ' · Press play to continue.';
      }
    });
  }

  buttons.forEach((button, index) => button.addEventListener('click', () => playPart(index)));
  player.addEventListener('ended', () => {
    if (current + 1 < buttons.length) playPart(current + 1);
  });
}

function audioGroup(key) {
  if (key.startsWith('pyq-') || key.startsWith('problem-pyq-')) return 'past';
  if (key.startsWith('problem-')) return 'C';
  if (key.startsWith('A-') || key.startsWith('B-')) return key[0];
  return 'source';
}

function audioDuration(seconds) {
  const whole = Math.round(seconds);
  return Math.floor(whole / 60) + ':' + String(whole % 60).padStart(2, '0');
}

function discussionFile(s, key) {
  return 'assets/audio/' + encodeURIComponent(s) + '/' + encodeURIComponent(key) + '.mp3?tempo=original';
}

function storedEssay(s, key, clip) {
  const fullKey = clip?.fullEssaySource || key;
  const essay = audioBanks[s].discussions?.[fullKey]?.fullEssay;
  if (!essay) return null;
  return {
    title: 'Full essay',
    src: 'assets/audio/' + encodeURIComponent(s) + '/full-' + encodeURIComponent(fullKey) + '.mp3?tempo=original',
    seconds: essay.seconds,
    turns: essay.turns.map((text, i) => ({speaker: i % 2 ? 'Tutor' : 'Student', text}))
  };
}

function transcript(turns) {
  return turns.map(line => `<p><strong>${esc(line.speaker)}</strong> ${esc(line.text)}</p>`).join('');
}

function partLabel(part, index) {
  return 'Part ' + (index + 1) + ' · ' + part.title;
}

function partMediaUrl(part) {
  if (!part.revision) return part.src;
  return part.src + (part.src.includes('?') ? '&' : '?') + 'v=' + encodeURIComponent(part.revision);
}

function fullTranscript(parts) {
  const voices = {
    'Google Vids': {Student: 'Fola', Tutor: 'Holt'},
    'Local Kokoro': {Student: 'Heart', Tutor: 'George'}
  };
  const used = new Map();
  const sections = parts.map(part => {
    const local = new Set(part.localTurns || []);
    return part.turns.map((turn, index) => {
      const source = local.has(index + 1) ? 'Local Kokoro' : 'Google Vids';
      const voice = voices[source][turn.speaker];
      if (!used.has(source)) used.set(source, new Set());
      used.get(source).add(voice);
      return {...turn, voice};
    });
  });
  const credits = Array.from(used, ([source, names]) => source + ' (' + [...names].join(', ') + ')');
  const text = sections.map((turns, i) => {
    const heading = parts.length > 1 ? `<h3>${esc(partLabel(parts[i], i))}</h3>` : '';
    return heading + transcript(used.size > 1 ? turns.map(turn => ({
      ...turn, speaker: turn.speaker + ' · ' + turn.voice
    })) : turns);
  }).join('');
  return `<details><summary>Read full transcript</summary><p class="muted small">Voices · ${esc(credits.join(' · '))}</p>${text}</details>`;
}

function expandedEssayText(essay) {
  const sections = essay.sections.map(({heading, text}) =>
    `<h3>${esc(heading)}</h3><p>${esc(text)}</p>`).join('');
  const sources = Array.isArray(essay.sources) ? essay.sources.filter(source => source?.url && source.title)
    .map(source => `<li>${link(source.url, source.title)}</li>`).join('') : '';
  return `<details class="expanded-essay-text"><summary>Read the expanded model answer · ${esc(essay.wordCount)} words</summary>
    <div class="answer-text">${sections}${sources ? `<h3>Primary sources</h3><ul>${sources}</ul>` : ''}</div></details>`;
}

function fullPlayer(parts, browse, {title = 'Listen to the full answer', expandedEssay} = {}) {
  const multi = parts.length > 1;
  const first = parts[0];
  const total = audioDuration(parts.reduce((sum, part) => sum + part.seconds, 0));
  const list = multi ? `<ol class="audio-parts">${parts.map((part, index) =>
    `<li><button type="button" data-audio-part="${esc(partMediaUrl(part))}"${index === 0 ? ' aria-current="true"' : ''}>${esc(partLabel(part, index))}</button>
      <span class="count">${audioDuration(part.seconds)}</span></li>`).join('')}</ol>` : '';
  return `<section class="section question-audio" aria-label="${expandedEssay ? 'Expanded essay recording' : 'Full answer recording'}"${multi ? ' data-audio-playlist' : ''}>
    <h2>${esc(title)} <span class="count">${total}</span></h2>
    ${multi ? `<p>All ${parts.length} parts play in order.</p><div class="count" role="status" data-part-status>${esc(partLabel(first, 0))}</div>` : ''}
    ${audioControls(partMediaUrl(first), multi ? partLabel(first, 0) : 'Full model answer')}
    ${list}
    <div class="audio-links">
      ${expandedEssay?.scriptFile ? `<a href="${esc(expandedEssay.scriptFile)}" download>Download expanded essay scripts</a>` : ''}
      ${browse}</div>
    ${expandedEssay ? expandedEssayText(expandedEssay) : ''}
    ${fullTranscript(parts)}</section>`;
}

function audioPanel(s, key) {
  if (!hasQuestionAudio(subject(s))) return '';
  if (!audioBanks[s]) return audioPlaceholder(s, key);
  const {discussions, fullAnswers, expandedEssay} = audioBanks[s];
  const clip = discussions?.[key];
  const earlier = storedEssay(s, key, clip);
  const parts = fullAnswers?.[key]?.parts || (earlier ? [earlier] : []);
  const browse = link(route('subject', s, 'audio', audioGroup(key)), 'Browse question audio');
  const warning = fullAnswers === null || discussions === null ?
    '<p class="notice">Some question audio could not load. Reload this page to try again.</p>' : '';
  const showExpanded = key === subject(s).expandedEssay?.key && expandedEssay?.sections?.length && expandedEssay?.parts?.length;
  const pilot = showExpanded ? fullPlayer(expandedEssay.parts, '', {title: 'Listen to the expanded essay', expandedEssay}) : '';
  const full = pilot + (parts.length ? fullPlayer(parts, browse,
    showExpanded ? {title: 'Listen to the compact answer'} : {}) : '');
  if (!clip) return full + warning;
  const file = discussionFile(s, key);
  return full + `<section class="section question-audio" aria-label="Question audio">
    <h2>Listen to the exam discussion <span class="count">${audioDuration(clip.seconds)}</span></h2>
    <p>${esc(clip.description)}</p>
    ${audioControls(file, 'Exam discussion')}
    ${full ? '' : `<div class="audio-links">${browse}</div>`}
    <details><summary>Read discussion transcript</summary>${transcript(clip.turns.map((text, i) =>
      ({speaker: i % 2 ? 'Tutor' : 'Student', text})))}</details></section>` + warning;
}

function audioEntries(s, group) {
  const bank = answerBank(s);
  if (group === 'past') {
    const additions = [...bank.questions, ...Object.values(bank.problemAnswers)].filter(a => a.paperRefs);
    return additions.map(a => ({
      key: a.part === 'C' ? 'problem-' + a.id : a.id,
      href: a.part === 'C' ? problemUrl(s, a.id) : questionUrl(s, a.id),
      title: a.prompt, label: priority(a.priority) + ' · Part ' + a.part,
      priority: a.priority, pages: new Set(a.paperRefs.map(r => r.page)).size, first: a.paperRefs[0]
    })).sort(paperOrder);
  }
  if (group === 'source') return bank.questions.filter(q => !q.paperRefs).map(q => ({
    key: q.id, href: questionUrl(s, q.id), title: q.prompt, label: q.source + ' · Part ' + q.part
  }));
  if (group === 'C') return subjects[s].problems.map(p => ({
    key: 'problem-' + p.id, href: problemUrl(s, p.id), title: p.title, label: bank.problemAnswers[p.id].source
  }));
  return subjects[s].topics.map(t => ({
    key: group + '-' + t.id, href: answerUrl(s, t.id, group), title: bank.topicAnswers[t.id][group].prompt,
    label: priority(t.priority)
  }));
}

function audioPapers() {
  breadcrumb([['Question audio', route('audio')]]);
  return header(catalog.title, 'Question audio', 'Choose a paper to hear full answers.') +
    `<div class="grid">${catalog.subjects.filter(hasQuestionAudio).map(paper => {
      const bank = answerBank(paper.id);
      const questionCount = paper.bundledAudioQuestions ?? (bank.questions.length + 2 * subjects[paper.id].topics.length + subjects[paper.id].problems.length);
      return `<a class="card card-link" href="${route('subject', paper.id, 'audio', 'source')}"><div class="eyebrow">Paper ${paper.number}</div>
        <h2>${esc(paper.title)}</h2><p>${questionCount} questions</p></a>`;
    }).join('')}</div>`;
}

function audioIndex(s, requested) {
  const group = Object.hasOwn(audioGroups, requested) ? requested : 'source';
  breadcrumb([['Question audio', route('audio')], [subject(s).title, route('subject', s, 'audio', group)]]);
  return header(subject(s).title, 'Question audio', 'Open a question to hear its answer.') +
    (audioBanks[s] ? audioIndexContent(s, group) : audioPlaceholder(s, null, group));
}

function audioIndexContent(s, group) {
  const audioRoute = g => route('subject', s, 'audio', g);
  const paper = subject(s);
  const {discussions, fullAnswers, expandedEssay} = audioBanks[s];
  const tabs = Object.entries(audioGroups).map(([id, name]) =>
    `<a class="answer-chip" href="${audioRoute(id)}"${group === id ? ' aria-current="page"' : ''}>${esc(name)}</a>`).join('');
  const cards = [];
  for (const entry of audioEntries(s, group)) {
    const clip = discussions?.[entry.key];
    const parts = fullAnswers?.[entry.key]?.parts;
    const expanded = entry.key === paper.expandedEssay?.key && expandedEssay?.parts?.length;
    if (!clip && !parts?.length && !expanded) continue;
    const essay = !parts && storedEssay(s, entry.key, clip);
    const timings = [];
    if (expanded) {
      const duration = audioDuration(expandedEssay.parts.reduce((sum, part) => sum + part.seconds, 0));
      timings.push('Expanded essay ' + duration + ' · ' + expandedEssay.wordCount + ' words');
    }
    if (parts?.length) {
      const seconds = parts.reduce((sum, part) => sum + part.seconds, 0);
      timings.push('Full answer ' + audioDuration(seconds) + (parts.length > 1 ? ' · ' + parts.length + ' parts' : ''));
    } else if (essay) timings.push('Full answer ' + audioDuration(essay.seconds));
    if (clip) timings.push('Discussion ' + audioDuration(clip.seconds));
    const keywords = norm([entry.title, entry.label, clip?.description, ...timings].join(' '));
    cards.push(`<a class="card card-link" data-audio-search="${esc(keywords)}" href="${esc(entry.href)}">
      <div class="eyebrow">${esc(entry.label)} · ${esc(timings.join(' · '))}</div><h3>${esc(entry.title)}</h3>
      ${clip ? `<p>${esc(clip.description)}</p>` : ''}</a>`);
  }
  return `${offlinePanel(s)}<nav class="answer-shortcuts" aria-label="Question groups">${tabs}</nav>
    ${discussions === null || fullAnswers === null ? '<p class="notice">Some recordings could not load. Reload this page to try again.</p>' : ''}
    <div class="filter-panel"><label>Find a question<input class="filter-input" id="audio-filter" type="search" placeholder="Search ${esc(audioGroups[group].toLowerCase())}"></label></div>
    <div class="audio-library-meta"><span id="audio-count" class="count" role="status">${cards.length} questions</span>
      <div class="audio-links">${paper.fullAudioFile && fullAnswers ? `<a href="data/audio/${encodeURIComponent(s)}-full-scripts.zip" download>Download full answer scripts</a>` : ''}
      ${paper.audioFile && discussions ? `<a href="data/audio/${encodeURIComponent(s)}-scripts.zip" download>Download discussion scripts</a>` : ''}</div></div>
    <div class="stack">${cards.join('')}</div>`;
}

function filterAudio(value) {
  const words = norm(value).split(' ');
  let count = 0;
  view.querySelectorAll('[data-audio-search]').forEach(card => {
    card.hidden = !words.every(word => card.dataset.audioSearch.includes(word));
    if (!card.hidden) count++;
  });
  $('audio-count').textContent = count ? count + (count === 1 ? ' question' : ' questions') : 'No matching questions.';
}
