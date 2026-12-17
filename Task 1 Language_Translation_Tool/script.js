/* ============ LingoWave AI Translator - script.js ============ */
'use strict';

/* ---------- Config ---------- */
const API_URL = 'https://api.mymemory.translated.net/get';
const API_EMAIL = '';       // Optional: apna email likhein (limit 5,000 se 50,000 chars/day ho jati hai)
const MAX_CHARS = 5000;
const CHUNK_SIZE = 450;     // MyMemory ek request mein max 500 bytes leta hai
const MAX_HISTORY = 50;

const LANGUAGES = [
  { code: 'en',    name: 'English',    flag: 'us', speech: 'en-US' },
  { code: 'ur',    name: 'Urdu',       flag: 'pk', speech: 'ur-PK', rtl: true },
  { code: 'hi',    name: 'Hindi',      flag: 'in', speech: 'hi-IN' },
  { code: 'ar',    name: 'Arabic',     flag: 'sa', speech: 'ar-SA', rtl: true },
  { code: 'fr',    name: 'French',     flag: 'fr', speech: 'fr-FR' },
  { code: 'es',    name: 'Spanish',    flag: 'es', speech: 'es-ES' },
  { code: 'de',    name: 'German',     flag: 'de', speech: 'de-DE' },
  { code: 'zh-CN', name: 'Chinese',    flag: 'cn', speech: 'zh-CN' },
  { code: 'tr',    name: 'Turkish',    flag: 'tr', speech: 'tr-TR' },
  { code: 'pt',    name: 'Portuguese', flag: 'pt', speech: 'pt-PT' },
  { code: 'ru',    name: 'Russian',    flag: 'ru', speech: 'ru-RU' },
  { code: 'ja',    name: 'Japanese',   flag: 'jp', speech: 'ja-JP' },
  { code: 'ko',    name: 'Korean',     flag: 'kr', speech: 'ko-KR' },
  { code: 'it',    name: 'Italian',    flag: 'it', speech: 'it-IT' },
  { code: 'bn',    name: 'Bengali',    flag: 'bd', speech: 'bn-BD' },
  { code: 'pa',    name: 'Punjabi',    flag: 'in', speech: 'pa-IN' },
  { code: 'fa',    name: 'Persian',    flag: 'ir', speech: 'fa-IR', rtl: true },
  { code: 'id',    name: 'Indonesian', flag: 'id', speech: 'id-ID' },
  { code: 'ms',    name: 'Malay',      flag: 'my', speech: 'ms-MY' },
  { code: 'nl',    name: 'Dutch',      flag: 'nl', speech: 'nl-NL' },
  { code: 'sv',    name: 'Swedish',    flag: 'se', speech: 'sv-SE' },
  { code: 'pl',    name: 'Polish',     flag: 'pl', speech: 'pl-PL' },
  { code: 'vi',    name: 'Vietnamese', flag: 'vn', speech: 'vi-VN' },
  { code: 'th',    name: 'Thai',       flag: 'th', speech: 'th-TH' },
  { code: 'el',    name: 'Greek',      flag: 'gr', speech: 'el-GR' },
  { code: 'he',    name: 'Hebrew',     flag: 'il', speech: 'he-IL', rtl: true }
];

/* ---------- Helpers ---------- */
const $ = (id) => document.getElementById(id);
const getLang = (code) => LANGUAGES.find((l) => l.code === code) || LANGUAGES[0];
const flagUrl = (l) => `https://flagcdn.com/w40/${l.flag}.png`;

const store = {
  get(key, fallback) {
    try {
      const v = localStorage.getItem(key);
      return v === null ? fallback : JSON.parse(v);
    } catch (e) { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* ignore */ }
  }
};

function escapeHtml(str) {
  const d = document.createElement('div');
  d.textContent = str;
  return d.innerHTML;
}

function decodeHtml(str) {
  const t = document.createElement('textarea');
  t.innerHTML = str;
  return t.value;
}

function timeAgo(ts) {
  const s = Math.floor((Date.now() - ts) / 1000);
  if (s < 10) return 'Just now';
  if (s < 60) return `${s} secs ago`;
  const m = Math.floor(s / 60);
  if (m < 60) return `${m} min${m > 1 ? 's' : ''} ago`;
  const h = Math.floor(m / 60);
  if (h < 24) return `${h} hr${h > 1 ? 's' : ''} ago`;
  const d = Math.floor(h / 24);
  if (d < 7) return `${d} day${d > 1 ? 's' : ''} ago`;
  return new Date(ts).toLocaleDateString();
}

/* ---------- State ---------- */
const state = {
  src: 'en',
  tgt: 'ur',
  history: store.get('lw_history', []),
  total: store.get('lw_total', 0),
  langsUsed: store.get('lw_langs', []),
  rate: store.get('lw_rate', 1),
  saveHistory: store.get('lw_save', true),
  theme: store.get('lw_theme', 'dark'),
  view: 'dashboard',
  busy: false,
  lastOutput: '',
  currentId: null
};

/* ---------- Toast ---------- */
function toast(message, type = 'info') {
  const icons = { success: 'fa-circle-check', error: 'fa-circle-exclamation', info: 'fa-circle-info' };
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.innerHTML = `<i class="fa-solid ${icons[type] || icons.info}"></i><span>${escapeHtml(message)}</span>`;
  $('toastWrap').appendChild(el);
  setTimeout(() => {
    el.classList.add('hide');
    setTimeout(() => el.remove(), 320);
  }, 3200);
}

/* ---------- Theme ---------- */
function applyTheme() {
  document.documentElement.setAttribute('data-theme', state.theme);
  const icon = $('themeBtn').querySelector('i');
  icon.className = state.theme === 'dark' ? 'fa-regular fa-sun' : 'fa-regular fa-moon';
  store.set('lw_theme', state.theme);
}
function toggleTheme() {
  state.theme = state.theme === 'dark' ? 'light' : 'dark';
  applyTheme();
}

/* ---------- Language dropdown ---------- */
const dropdowns = [];

function createDropdown(rootId, initial, onChange) {
  const root = $(rootId);
  const btn = root.querySelector('.lang-btn');
  const list = root.querySelector('.lang-list');
  const search = root.querySelector('.lang-search');
  let value = initial;

  function render(filter = '') {
    list.innerHTML = '';
    LANGUAGES.filter((l) => l.name.toLowerCase().includes(filter.toLowerCase())).forEach((l) => {
      const li = document.createElement('li');
      li.className = 'lang-item' + (l.code === value ? ' active' : '');
      li.innerHTML = `<img class="flag" src="${flagUrl(l)}" alt="" /><span>${l.name}</span>`;
      li.addEventListener('click', () => {
        set(l.code);
        root.classList.remove('open');
        if (onChange) onChange(l.code);
      });
      list.appendChild(li);
    });
  }

  function set(code) {
    value = code;
    const l = getLang(code);
    btn.querySelector('.flag').src = flagUrl(l);
    btn.querySelector('.lang-name').textContent = l.name;
    render(search.value);
  }

  btn.addEventListener('click', (e) => {
    e.stopPropagation();
    const willOpen = !root.classList.contains('open');
    dropdowns.forEach((d) => d.close());
    if (willOpen) {
      root.classList.add('open');
      search.value = '';
      render();
      search.focus();
    }
  });
  search.addEventListener('input', () => render(search.value));
  root.querySelector('.lang-menu').addEventListener('click', (e) => e.stopPropagation());

  const api = {
    get value() { return value; },
    set,
    close() { root.classList.remove('open'); }
  };
  dropdowns.push(api);
  set(initial);
  return api;
}

document.addEventListener('click', () => dropdowns.forEach((d) => d.close()));

const srcDD = createDropdown('srcSelect', state.src, (code) => {
  if (code === state.tgt) { state.tgt = state.src; tgtDD.set(state.tgt); }
  state.src = code;
});
const tgtDD = createDropdown('tgtSelect', state.tgt, (code) => {
  if (code === state.src) { state.src = state.tgt; srcDD.set(state.src); }
  state.tgt = code;
});
const ttsFromDD = createDropdown('ttsFromSelect', 'en');
const ttsDD = createDropdown('ttsSelect', 'es');

/* ---------- Output helpers ---------- */
function setOutput(text, rtl) {
  const out = $('outputText');
  if (text) {
    out.textContent = text;
    out.classList.remove('is-empty');
    out.classList.toggle('rtl', !!rtl);
  } else {
    out.innerHTML = '<span class="placeholder">Translation will appear here...</span>';
    out.classList.add('is-empty');
    out.classList.remove('rtl');
  }
  state.lastOutput = text || '';
  updateFavButton();
}

function updateCounter() {
  const len = $('inputText').value.length;
  const c = $('charCount');
  c.textContent = `${len} / ${MAX_CHARS}`;
  c.classList.toggle('warn', len > MAX_CHARS * 0.9);
}

function updateFavButton() {
  const item = state.history.find((h) => h.id === state.currentId);
  const btn = $('favOutBtn');
  const fav = !!(item && item.fav);
  btn.classList.toggle('starred', fav);
  btn.querySelector('i').className = fav ? 'fa-solid fa-star' : 'fa-regular fa-star';
}

/* ---------- Translation API ---------- */
function splitIntoChunks(text) {
  const sentences = text.match(/[^.!?؟۔]+[.!?؟۔]*\s*/g) || [text];
  const chunks = [];
  let cur = '';
  sentences.forEach((part) => {
    let s = part;
    while (s.length > CHUNK_SIZE) {
      if (cur) { chunks.push(cur); cur = ''; }
      chunks.push(s.slice(0, CHUNK_SIZE));
      s = s.slice(CHUNK_SIZE);
    }
    if ((cur + s).length > CHUNK_SIZE) { chunks.push(cur); cur = s; }
    else { cur += s; }
  });
  if (cur.trim()) chunks.push(cur);
  return chunks.filter((c) => c.trim());
}

function friendlyApiError(detail) {
  const d = String(detail || '').toUpperCase();
  if (d.includes('USED ALL AVAILABLE FREE TRANSLATIONS')) {
    return 'Daily free translation limit reached. Please try again later (or add your email in script.js to increase the limit).';
  }
  if (d.includes('DISTINCT LANGUAGES')) return 'Please select two different languages.';
  if (d.includes('INVALID') || d.includes('LANGPAIR')) return 'This language pair is not supported by the translation service.';
  return detail ? `Translation failed: ${detail}` : 'Translation is unavailable for this text. Please try again.';
}

async function translateChunk(text, src, tgt) {
  let url = `${API_URL}?q=${encodeURIComponent(text)}&langpair=${encodeURIComponent(src + '|' + tgt)}`;
  if (API_EMAIL) url += `&de=${encodeURIComponent(API_EMAIL)}`;

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 15000);
  let res;
  try {
    res = await fetch(url, { signal: controller.signal });
  } catch (err) {
    if (err.name === 'AbortError') throw new Error('The request timed out. Please check your connection and try again.');
    throw new Error('Network error. Please check your internet connection.');
  } finally {
    clearTimeout(timer);
  }

  if (!res.ok) throw new Error(`Translation server error (${res.status}). Please try again later.`);

  let data;
  try { data = await res.json(); }
  catch (e) { throw new Error('Received an invalid response from the translation server.'); }

  const status = Number(data.responseStatus);
  const out = data.responseData && data.responseData.translatedText;

  if (/MYMEMORY WARNING/i.test(out || '')) throw new Error(friendlyApiError(out));
  if (status !== 200 || !out || !out.trim()) throw new Error(friendlyApiError(data.responseDetails || out));
  return decodeHtml(out);
}

async function translateText(text, src, tgt) {
  const lines = text.split('\n');
  const result = [];
  for (const line of lines) {
    if (!line.trim()) { result.push(''); continue; }
    const parts = [];
    for (const chunk of splitIntoChunks(line)) {
      parts.push((await translateChunk(chunk, src, tgt)).trim());
    }
    result.push(parts.join(' '));
  }
  return result.join('\n');
}

/* ---------- Translate action ---------- */
function setLoading(on) {
  state.busy = on;
  const btn = $('translateBtn');
  btn.disabled = on;
  btn.classList.toggle('loading', on);
  btn.querySelector('.btn-label').textContent = on ? 'Translating...' : 'Translate';
}

async function handleTranslate() {
  if (state.busy) return;
  const input = $('inputText');
  const text = input.value.trim();

  if (!text) {
    toast('Please enter some text to translate.', 'error');
    const panel = input.closest('.panel');
    panel.classList.add('shake');
    setTimeout(() => panel.classList.remove('shake'), 450);
    input.focus();
    return;
  }
  if (state.src === state.tgt) {
    toast('Please select two different languages.', 'error');
    return;
  }

  setLoading(true);
  try {
    const translated = await translateText(text, state.src, state.tgt);
    setOutput(translated, getLang(state.tgt).rtl);

    state.total += 1;
    store.set('lw_total', state.total);
    [state.src, state.tgt].forEach((c) => { if (!state.langsUsed.includes(c)) state.langsUsed.push(c); });
    store.set('lw_langs', state.langsUsed);

    state.currentId = addHistory({ src: state.src, tgt: state.tgt, srcText: text, outText: translated });
    renderAll();
    toast('Translation completed!', 'success');
  } catch (err) {
    toast(err.message || 'Something went wrong. Please try again.', 'error');
  } finally {
    setLoading(false);
  }
}

/* ---------- History ---------- */
function addHistory(entry) {
  if (!state.saveHistory) return null;
  const item = {
    id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
    ...entry,
    fav: false,
    time: Date.now()
  };
  state.history.unshift(item);
  state.history = state.history.slice(0, MAX_HISTORY);
  store.set('lw_history', state.history);
  return item.id;
}

function saveHistory() { store.set('lw_history', state.history); }

function renderHistory() {
  const titles = { dashboard: 'Recent Translations', history: 'Translation History', favorites: 'Favorite Translations' };
  $('historyTitle').textContent = titles[state.view] || 'Recent Translations';
  $('viewAllBtn').hidden = state.view !== 'dashboard';
  $('clearHistoryBtn').hidden = state.view === 'dashboard';

  let items = state.history;
  if (state.view === 'favorites') items = items.filter((h) => h.fav);
  if (state.view === 'dashboard') items = items.slice(0, 3);

  const list = $('historyList');
  if (!items.length) {
    const msg = state.view === 'favorites' ? 'No favorites yet. Tap the star on a translation.' : 'No translations yet. Your history will appear here.';
    list.innerHTML = `<div class="empty-state"><i class="fa-regular fa-clock"></i><p>${msg}</p></div>`;
    return;
  }

  list.innerHTML = items.map((h) => {
    const s = getLang(h.src), t = getLang(h.tgt);
    return `
      <div class="h-row" data-id="${h.id}">
        <div class="h-src"><strong>${escapeHtml(h.srcText)}</strong><small>${s.name} → ${t.name}</small></div>
        <i class="fa-solid fa-arrow-right h-arrow"></i>
        <span class="h-out ${t.rtl ? 'rtl' : ''}" dir="auto">${escapeHtml(h.outText)}</span>
        <span class="h-time">${timeAgo(h.time)}</span>
        <div class="h-actions">
          <button class="icon-btn flat" data-action="copy" title="Copy"><i class="fa-regular fa-copy"></i></button>
          <button class="icon-btn flat ${h.fav ? 'starred' : ''}" data-action="fav" title="Favorite"><i class="${h.fav ? 'fa-solid' : 'fa-regular'} fa-star"></i></button>
          <button class="icon-btn flat" data-action="delete" title="Delete"><i class="fa-regular fa-trash-can"></i></button>
        </div>
      </div>`;
  }).join('');
}

$('historyList').addEventListener('click', (e) => {
  const row = e.target.closest('.h-row');
  if (!row) return;
  const item = state.history.find((h) => h.id === row.dataset.id);
  if (!item) return;
  const btn = e.target.closest('[data-action]');

  if (!btn) {              // row click -> load into translator
    state.src = item.src; state.tgt = item.tgt;
    srcDD.set(item.src); tgtDD.set(item.tgt);
    $('inputText').value = item.srcText;
    updateCounter();
    state.currentId = item.id;
    setView('translator');
    setOutput(item.outText, getLang(item.tgt).rtl);
    return;
  }

  const action = btn.dataset.action;
  if (action === 'copy') copyToClipboard(item.outText);
  if (action === 'fav') {
    item.fav = !item.fav;
    saveHistory();
    renderAll();
    toast(item.fav ? 'Added to favorites' : 'Removed from favorites', 'success');
  }
  if (action === 'delete') {
    state.history = state.history.filter((h) => h.id !== item.id);
    if (state.currentId === item.id) state.currentId = null;
    saveHistory();
    renderAll();
    toast('Translation deleted', 'info');
  }
});

/* ---------- Stats ---------- */
function renderStats() {
  $('statTotal').textContent = state.total.toLocaleString();
  const minutes = Math.round(state.total * 0.6);
  $('statTime').textContent = minutes >= 60 ? `${(minutes / 60).toFixed(1)} hrs` : `${minutes} min`;
  $('statFav').textContent = state.history.filter((h) => h.fav).length;
  $('statLangs').textContent = state.langsUsed.length;
}

function renderAll() {
  renderStats();
  renderHistory();
  updateFavButton();
}

/* ---------- Clipboard / Download / Share ---------- */
async function copyToClipboard(text) {
  if (!text) { toast('Nothing to copy yet. Translate something first.', 'error'); return; }
  try {
    await navigator.clipboard.writeText(text);
    toast('Copied to clipboard!', 'success');
  } catch (err) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand('copy');
      toast('Copied to clipboard!', 'success');
    } catch (e) {
      toast('Copy failed. Please copy manually.', 'error');
    }
    ta.remove();
  }
}

function downloadTranslation() {
  if (!state.lastOutput) { toast('Nothing to download yet. Translate something first.', 'error'); return; }
  const content =
    `LingoWave AI Translator\n` +
    `${getLang(state.src).name} -> ${getLang(state.tgt).name}\n\n` +
    `--- Original ---\n${$('inputText').value}\n\n` +
    `--- Translation ---\n${state.lastOutput}\n`;
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'lingowave-translation.txt';
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(a.href);
  toast('Translation downloaded!', 'success');
}

async function shareTranslation() {
  if (!state.lastOutput) { toast('Nothing to share yet. Translate something first.', 'error'); return; }
  if (navigator.share) {
    try { await navigator.share({ title: 'LingoWave Translation', text: state.lastOutput }); }
    catch (e) { /* user cancelled */ }
  } else {
    copyToClipboard(state.lastOutput);
  }
}

/* ---------- Text to Speech ---------- */
let voices = [];
let ttsAudio = null;
let ttsToken = 0;

function loadVoices() {
  if ('speechSynthesis' in window) voices = window.speechSynthesis.getVoices() || [];
}
if ('speechSynthesis' in window) {
  loadVoices();
  window.speechSynthesis.addEventListener('voiceschanged', loadVoices);
  setTimeout(loadVoices, 500);
  setTimeout(loadVoices, 1500);
}

function normLang(l) { return String(l).replace('_', '-').toLowerCase(); }

function findVoice(lang) {
  loadVoices();
  const full = lang.speech.toLowerCase();
  const base = full.split('-')[0];
  return (
    voices.find((v) => normLang(v.lang) === full) ||
    voices.find((v) => normLang(v.lang).split('-')[0] === base) ||
    null
  );
}

function stopSpeech() {
  ttsToken++;
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  if (ttsAudio) { ttsAudio.pause(); ttsAudio = null; }
}

function splitForSpeech(text, max = 180) {
  const sentences = text.match(/[^.!?؟۔。！？\n]+[.!?؟۔。！？]*/g) || [text];
  const chunks = [];
  let cur = '';
  sentences.forEach((part) => {
    let s = part.trim();
    if (!s) return;
    while (s.length > max) {
      if (cur) { chunks.push(cur); cur = ''; }
      let cut = s.lastIndexOf(' ', max);
      if (cut < max * 0.5) cut = max;
      chunks.push(s.slice(0, cut).trim());
      s = s.slice(cut).trim();
    }
    if ((cur + ' ' + s).trim().length > max) { chunks.push(cur); cur = s; }
    else { cur = (cur + ' ' + s).trim(); }
  });
  if (cur) chunks.push(cur);
  return chunks.filter((c) => c.trim());
}

/* Online voice (fallback) - works for Chinese, Spanish, etc. */
function speakOnline(chunks, lang, token) {
  let i = 0;
  const playNext = () => {
    if (token !== ttsToken || i >= chunks.length) return;
    const url =
      'https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=' +
      encodeURIComponent(lang.code) + '&q=' + encodeURIComponent(chunks[i]);
    const audio = new Audio(url);
    audio.playbackRate = state.rate;
    ttsAudio = audio;
    audio.onended = () => { i++; playNext(); };
    audio.onerror = () => {
      if (token === ttsToken) toast(`Could not play ${lang.name} speech. Check your internet connection.`, 'error');
    };
    audio.play().catch(() => {
      if (token === ttsToken) toast(`Could not play ${lang.name} speech. Check your internet connection.`, 'error');
    });
  };
  playNext();
}

/* Browser voice (preferred) */
function speakBrowser(chunks, lang, voice, token) {
  let fellBack = false;
  chunks.forEach((chunk) => {
    const u = new SpeechSynthesisUtterance(chunk);
    u.lang = lang.speech;
    u.rate = state.rate;
    u.voice = voice;
    u.onerror = (e) => {
      if (e.error === 'canceled' || e.error === 'interrupted') return;
      if (!fellBack && token === ttsToken) {
        fellBack = true;
        window.speechSynthesis.cancel();
        speakOnline(chunks, lang, token);
      }
    };
    window.speechSynthesis.speak(u);
  });
}

function speak(text, langCode) {
  if (!text || !text.trim()) { toast('There is no text to speak.', 'error'); return; }

  const lang = getLang(langCode);
  stopSpeech();
  const token = ttsToken;
  const chunks = splitForSpeech(text.trim());
  const voice = 'speechSynthesis' in window ? findVoice(lang) : null;

  // small delay: Chrome ignores speak() right after cancel()
  setTimeout(() => {
    if (token !== ttsToken) return;
    if (voice) {
      speakBrowser(chunks, lang, voice, token);
    } else {
      toast(`Using online voice for ${lang.name}...`, 'info');
      speakOnline(chunks, lang, token);
    }
  }, 120);
}
/* ---------- Voice input (microphone) ---------- */
const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;

function toggleMic() {
  const btn = $('micBtn');
  if (!SpeechRec) { toast('Voice input is not supported in this browser. Please use Chrome or Edge.', 'error'); return; }

  if (recognition) { recognition.stop(); return; }

  recognition = new SpeechRec();
  recognition.lang = getLang(state.src).speech;
  recognition.interimResults = false;

  recognition.onstart = () => { btn.classList.add('active'); toast('Listening... speak now', 'info'); };
  recognition.onresult = (e) => {
    const spoken = e.results[0][0].transcript;
    const input = $('inputText');
    input.value = (input.value ? input.value + ' ' : '') + spoken;
    updateCounter();
  };
  recognition.onerror = (e) => {
    const msg = e.error === 'not-allowed' ? 'Microphone permission denied.' : e.error === 'no-speech' ? 'No speech detected. Please try again.' : 'Voice input error. Please try again.';
    toast(msg, 'error');
  };
  recognition.onend = () => { btn.classList.remove('active'); recognition = null; };
  recognition.start();
}
/* ---------- Views / Navigation ---------- */
function setView(view) {
  state.view = view;
  document.querySelectorAll('.nav-item').forEach((b) => {
    b.classList.toggle('active', b.dataset.view === view);
  });
  document.querySelectorAll('[data-views]').forEach((s) => {
    const show = s.dataset.views.split(' ').includes(view);
    s.removeAttribute('hidden');
    s.classList.toggle('is-hidden', !show);
  });
  renderHistory();
  closeSidebar();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function closeSidebar() { $('app').classList.remove('open'); }

/* ---------- Event listeners ---------- */
$('translateBtn').addEventListener('click', handleTranslate);

$('inputText').addEventListener('input', updateCounter);
$('inputText').addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); handleTranslate(); }
});

$('swapBtn').addEventListener('click', () => {
  const oldSrc = state.src;
  state.src = state.tgt;
  state.tgt = oldSrc;
  srcDD.set(state.src);
  tgtDD.set(state.tgt);
  if (state.lastOutput) {
    $('inputText').value = state.lastOutput;
    updateCounter();
    setOutput('');
    state.currentId = null;
    updateFavButton();
  }
});

function clearText() {
  $('inputText').value = '';
  updateCounter();
  setOutput('');
  state.currentId = null;
  updateFavButton();
  stopSpeech();
  $('inputText').focus();
}
$('clearBtn').addEventListener('click', () => { clearText(); toast('Text cleared', 'info'); });
$('clearAllBtn').addEventListener('click', () => { clearText(); toast('Everything cleared', 'info'); });

$('copyBtn').addEventListener('click', () => copyToClipboard(state.lastOutput));
$('copyIconBtn').addEventListener('click', () => copyToClipboard(state.lastOutput));
$('downloadBtn').addEventListener('click', downloadTranslation);
$('shareBtn').addEventListener('click', shareTranslation);
$('ttsBtn').addEventListener('click', () => speak(state.lastOutput, state.tgt));
$('speakOutBtn').addEventListener('click', () => speak(state.lastOutput, state.tgt));
$('speakSrcBtn').addEventListener('click', () => speak($('inputText').value, state.src));
$('micBtn').addEventListener('click', toggleMic);

$('favOutBtn').addEventListener('click', () => {
  const item = state.history.find((h) => h.id === state.currentId);
  if (!item) { toast('Translate something first to add it to favorites.', 'error'); return; }
  item.fav = !item.fav;
  saveHistory();
  renderAll();
  toast(item.fav ? 'Added to favorites' : 'Removed from favorites', 'success');
});

/* TTS view */
$('ttsSpeakBtn').addEventListener('click', () => speak($('ttsInput').value, ttsDD.value));
$('ttsStopBtn').addEventListener('click', stopSpeech);
/* History buttons */
$('viewAllBtn').addEventListener('click', () => setView('history'));
$('clearHistoryBtn').addEventListener('click', () => {
  if (!state.history.length) { toast('History is already empty.', 'info'); return; }
  if (confirm('Delete all translation history?')) {
    state.history = [];
    state.currentId = null;
    saveHistory();
    renderAll();
    toast('History cleared', 'success');
  }
});

/* Settings */
function applySettingsUI() {
  $('rateRange').value = state.rate;
  $('rateValue').textContent = `${Number(state.rate).toFixed(1)}x`;
  $('saveHistoryToggle').classList.toggle('on', state.saveHistory);
}
$('rateRange').addEventListener('input', (e) => {
  state.rate = parseFloat(e.target.value);
  $('rateValue').textContent = `${state.rate.toFixed(1)}x`;
  store.set('lw_rate', state.rate);
});
$('saveHistoryToggle').addEventListener('click', () => {
  state.saveHistory = !state.saveHistory;
  store.set('lw_save', state.saveHistory);
  applySettingsUI();
  toast(state.saveHistory ? 'History saving enabled' : 'History saving disabled', 'info');
});
$('resetDataBtn').addEventListener('click', () => {
  if (!confirm('This will delete all history, favorites and statistics. Continue?')) return;
  state.history = []; state.total = 0; state.langsUsed = []; state.currentId = null;
  store.set('lw_history', []); store.set('lw_total', 0); store.set('lw_langs', []);
  renderAll();
  toast('All data has been reset', 'success');
});

/* Sidebar, theme & header buttons */

$('collapseBtn').addEventListener('click', () => $('app').classList.toggle('collapsed'));
$('menuBtn').addEventListener('click', () => $('app').classList.add('open'));
$('overlay').addEventListener('click', closeSidebar);
$('themeToggle').addEventListener('click', toggleTheme);
$('themeBtn').addEventListener('click', toggleTheme);
$('upgradeBtn').addEventListener('click', () => toast('Premium plans are coming soon. Enjoy free translations!', 'info'));
$('proBtn').addEventListener('click', () => toast('LingoWave Pro is coming soon!', 'info'));
$('bellBtn').addEventListener('click', () => toast('You have no new notifications.', 'info'));
$('userBtn').addEventListener('click', () => toast('Signed in as Admin (demo account).', 'info'));

/* ---------- Init ---------- */
applyTheme();
applySettingsUI();
updateCounter();
setOutput('');
renderAll();
setView('dashboard');
setInterval(renderHistory, 60000);   // "x mins ago" refresh