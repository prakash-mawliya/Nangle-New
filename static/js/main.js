const API_BASE = '/api/v1';
const STREAM_URL = '/stream';
const queueKey = 'dn-sync-queue';
let deferredPrompt = null;

const state = {
  news: [],
  businesses: [],
  gallery: [],
  businessFilters: {
    category: 'all',
    query: '',
  },
};

(async function bootstrap() {
  registerServiceWorker();
  setupInstallPrompt();
  setupContrastToggle();
  setupFab();
  setupTickerControls();
  setupLoadMore();
  setupBusinessFilters();
  setupForms();
  setupVoiceToText();
  initLightbox();
  await Promise.all([loadNews(), loadBusinesses(), loadGallery()]);
  connectRealtime();
})();

function registerServiceWorker() {
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/service-worker.js').catch(console.error);
  }
}

function setupInstallPrompt() {
  const installLink = document.getElementById('installPrompt');
  if (!installLink) return;
  window.addEventListener('beforeinstallprompt', (event) => {
    event.preventDefault();
    deferredPrompt = event;
    installLink.hidden = false;
  });
  installLink.addEventListener('click', async (e) => {
    e.preventDefault();
    if (!deferredPrompt) return;
    deferredPrompt.prompt();
    await deferredPrompt.userChoice;
    deferredPrompt = null;
  });
}

function setupContrastToggle() {
  const toggle = document.querySelector('.contrast-toggle');
  if (!toggle) return;
  toggle.addEventListener('click', () => {
    const isOn = toggle.getAttribute('aria-checked') === 'true';
    const next = !isOn;
    document.documentElement.dataset.theme = next ? 'contrast' : 'light';
    toggle.setAttribute('aria-checked', String(next));
  });
}

function setupFab() {
  const fab = document.querySelector('.fab');
  if (!fab) return;
  const btn = fab.querySelector('.fab__btn');
  btn?.addEventListener('click', () => {
    fab.classList.toggle('open');
    btn.setAttribute('aria-expanded', fab.classList.contains('open'));
  });
}

function setupTickerControls() {
  const ticker = document.querySelector('.ticker__track');
  const pauseBtn = document.getElementById('tickerPause');
  if (!ticker || !pauseBtn) return;
  pauseBtn.addEventListener('click', () => {
    const paused = ticker.classList.toggle('paused');
    pauseBtn.textContent = paused ? 'Play' : 'Pause';
  });
}

function setupLoadMore() {
  const btn = document.getElementById('loadMore');
  if (!btn) return;
  btn.addEventListener('click', () => loadNews({ append: true }));
}

async function loadNews({ append = false } = {}) {
  const params = new URLSearchParams({ limit: append ? 6 : 10 });
  if (append && state.news.length) {
    params.set('before', state.news[state.news.length - 1].date);
  }
  const res = await fetch(`${API_BASE}/news?${params.toString()}`);
  const json = await res.json();
  const items = json.payload.news;
  state.news = append ? [...state.news, ...items] : items;
  renderNews();
  renderHighlights();
  updateTicker();
}

function renderNews() {
  const list = document.getElementById('newsFeed');
  if (!list) return;
  list.innerHTML = state.news
    .map((item) => {
      const image = item.image_url
        ? `<img src="${item.image_url}" alt="${item.title}" loading="lazy" />`
        : '';
      return `
      <article class="news-card">
        ${image}
        <header>
          <h3>${item.title}</h3>
          <time datetime="${item.date}">${new Date(item.date).toLocaleString()}</time>
        </header>
        <p>${item.summary || item.content}</p>
        <div class="card-meta">
          <span>👤 ${item.author}</span>
          <button data-like="${item.id}">❤️ ${item.likes}</button>
        </div>
      </article>`;
    })
    .join('');
}

function updateTicker() {
  const track = document.getElementById('newsTicker');
  if (!track) return;
  track.innerHTML = [...state.news, ...state.news]
    .map((item) => `<span>${item.summary || item.title}</span>`)
    .join('');
}

async function loadBusinesses() {
  const res = await fetch(`${API_BASE}/businesses`);
  const json = await res.json();
  state.businesses = json.payload.businesses;
  renderBusinesses();
  renderCategoryChips();
}

function renderBusinesses() {
  const grid = document.getElementById('businessGrid');
  if (!grid) return;
  const { category, query } = state.businessFilters;
  const filtered = state.businesses.filter((biz) => {
    const matchesCategory = category === 'all' || (biz.category || '').toLowerCase() === category;
    const matchesQuery =
      !query ||
      biz.name.toLowerCase().includes(query) ||
      (biz.owner || '').toLowerCase().includes(query);
    return matchesCategory && matchesQuery;
  });
  grid.innerHTML = filtered
    .map(
      (biz) => `
      <article>
        <div class="card-layer"></div>
        <h3>${biz.name}</h3>
        <p>${biz.category || ''}</p>
        <p><a href="tel:${biz.contact}">${biz.contact}</a></p>
      </article>`
    )
    .join('');
}

function renderCategoryChips() {
  const chips = document.getElementById('categoryChips');
  if (!chips) return;
  const categories = ['all', ...new Set(state.businesses.map((biz) => (biz.category || '').toLowerCase()).filter(Boolean))];
  chips.innerHTML = categories
    .map((cat) => {
      const label = cat === 'all' ? 'All' : cat.replace(/\b\w/g, (c) => c.toUpperCase());
      const active = state.businessFilters.category === cat ? 'active' : '';
      return `<button data-category="${cat}" class="${active}">${label}</button>`;
    })
    .join('');
}

function setupBusinessFilters() {
  const search = document.getElementById('infoSearch');
  if (search) {
    search.addEventListener('input', (event) => {
      state.businessFilters.query = event.target.value.toLowerCase();
      renderBusinesses();
    });
  }
  const chips = document.getElementById('categoryChips');
  if (chips) {
    chips.addEventListener('click', (event) => {
      const btn = event.target.closest('button[data-category]');
      if (!btn) return;
      state.businessFilters.category = btn.dataset.category;
      renderCategoryChips();
      renderBusinesses();
    });
  }
}

async function loadGallery() {
  const res = await fetch(`${API_BASE}/gallery`);
  const json = await res.json();
  state.gallery = json.payload.gallery;
  renderGallery();
}

function renderGallery() {
  const grid = document.getElementById('galleryGrid');
  if (!grid) return;
  grid.innerHTML = state.gallery
    .map(
      (item) => `
      <figure data-image="${item.image_url}" data-caption="${item.caption}">
        <img src="${item.image_url}" alt="${item.caption}" loading="lazy" />
        <figcaption>${item.caption}</figcaption>
      </figure>`
    )
    .join('');
}

function setupForms() {
  const forms = document.querySelectorAll('form[data-sync]');
  forms.forEach((form) => {
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const endpoint = form.dataset.sync;
      const note = form.querySelector('.offline-note');
      const setNote = (message) => {
        if (note) {
          note.textContent = message;
        }
      };
      const formData = new FormData(form);

      if (!navigator.onLine) {
        try {
          enqueueForm(endpoint, formData);
          setNote('Offline — queued');
        } catch (err) {
          setNote(err.message);
        }
        return;
      }

      try {
        await submitForm(endpoint, formData);
        form.reset();
        setNote('Synced ✅');
      } catch (err) {
        try {
          enqueueForm(endpoint, formData);
          setNote('Network error — queued');
        } catch (queueErr) {
          setNote(queueErr.message);
        }
      }
    });
  });

  window.addEventListener('online', flushQueue);
}

async function submitForm(endpoint, formData) {
  const res = await fetch(`${API_BASE}/${endpoint}`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) throw new Error('Failed');
  return res.json();
}

function enqueueForm(endpoint, formData) {
  const queue = JSON.parse(localStorage.getItem(queueKey) || '[]');
  const data = {};
  formData.forEach((value, key) => {
    if (value instanceof File && value.size > 0) {
      throw new Error('Need connection for uploads');
    }
    data[key] = value;
  });
  queue.push({ endpoint, data });
  localStorage.setItem(queueKey, JSON.stringify(queue));
}

async function flushQueue() {
  const queue = JSON.parse(localStorage.getItem(queueKey) || '[]');
  const remaining = [];
  for (const item of queue) {
    const fd = new FormData();
    Object.entries(item.data).forEach(([key, value]) => fd.append(key, value));
    try {
      await submitForm(item.endpoint, fd);
    } catch (err) {
      remaining.push(item);
    }
  }
  localStorage.setItem(queueKey, JSON.stringify(remaining));
}

function connectRealtime() {
  if ('EventSource' in window) {
    const source = new EventSource(STREAM_URL);
    source.onmessage = (event) => {
      const data = JSON.parse(event.data);
      handleRealtime(data.event, data.payload);
    };
  }
  if (window.io) {
    const socket = io();
    socket.onAny((event, payload) => handleRealtime(event, payload));
  }
}

function handleRealtime(event, payload) {
  if (event === 'news_added') {
    state.news = [payload, ...state.news].slice(0, 20);
    renderNews();
    renderHighlights();
    updateTicker();
  }
  if (event === 'business_added') {
    state.businesses = [payload, ...state.businesses];
    renderBusinesses();
  }
  if (event === 'photo_added') {
    state.gallery = [payload, ...state.gallery];
    renderGallery();
  }
}

function initLightbox() {
  const dialog = document.getElementById('lightbox');
  const closeBtn = document.getElementById('closeLightbox');
  if (!dialog) return;
  document.addEventListener('click', (event) => {
    const figure = event.target.closest('#galleryGrid figure');
    if (!figure) return;
    event.preventDefault();
    dialog.showModal();
    dialog.querySelector('img').src = figure.dataset.image;
    dialog.querySelector('.caption').textContent = figure.dataset.caption;
  });
  closeBtn?.addEventListener('click', () => dialog.close());
}

function renderHighlights() {
  const container = document.getElementById('highlightStream');
  if (!container) return;
  const top = state.news.slice(0, 3);
  container.innerHTML = top
    .map(
      (item) => `
      <article>
        <p class="eyebrow">${new Date(item.date).toLocaleDateString()}</p>
        <h3>${item.title}</h3>
        <p>${item.summary || item.content}</p>
      </article>`
    )
    .join('');
}

function setupVoiceToText() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) return;
  const form = document.getElementById('news-form');
  if (!form) return;
  const textarea = form.querySelector('textarea[name="content"]');
  if (!textarea) return;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'btn ghost voice-btn';
  button.textContent = '🎙 Dictate';
  textarea.insertAdjacentElement('afterend', button);
  const recognition = new SpeechRecognition();
  recognition.lang = 'hi-IN';
  recognition.interimResults = false;
  button.addEventListener('click', () => {
    recognition.start();
    button.textContent = 'Listening…';
  });
  recognition.addEventListener('result', (event) => {
    const transcript = Array.from(event.results)
      .map((result) => result[0].transcript)
      .join(' ');
    textarea.value = `${textarea.value} ${transcript}`.trim();
  });
  recognition.addEventListener('end', () => {
    button.textContent = '🎙 Dictate';
  });
}
