# Digital Nangle — Futuristic Village Portal

Production-ready Flask + MongoDB + Vanilla JS stack delivering realtime community updates with PWA polish.

## Stack

- Flask 3 + Flask-SocketIO (eventlet) for REST + realtime transport
- MongoDB Atlas via PyMongo with change-stream friendly schema
- Vanilla HTML/CSS/JS with glassmorphism UI, lazy loading, FAB quick actions
- PWA shell (service worker, manifest, offline fallback, install prompt)
- SSE fallback alongside Socket.IO for light clients

## Getting Started

1. **Install dependencies**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Configure environment** (copy `.env.example` → `.env` and fill secrets).
3. **Run the dev server**
   ```powershell
   set FLASK_ENV=development
   flask --app wsgi.py run
   ```
   For realtime via Socket.IO + eventlet:
   ```powershell
   python wsgi.py
   ```
4. **Seed sample data** (optional): `flask --app wsgi.py seed`

## Features

- **Realtime feeds**: `/stream` SSE endpoint + Socket.IO broadcast `news_added`, `business_added`, `photo_added` events.
- **REST API**: `/api/v1/news|businesses|gallery` (JSON contract `{status,payload}`) with upload handling + AI stubs.
- **Frontend UX**: hero parallax, live ticker, highlight cards, inline submissions with offline queue (text-only forms), gallery lightbox.
- **PWA**: caching strategies (cache-first assets, network-first news), offline fallback page, install prompt.
- **Accessibility**: keyboardable FAB, ticker pause, high-contrast toggle, aria landmarks.
- **AI hooks**: `app/services/ai.py` summarization + tagging placeholders ready for API integration.

## Realtime Strategy

`app/services/realtime.py` maintains an in-memory broadcaster that dual-emits to SSE + Socket.IO. Swap with Redis/Message Queue by configuring `SOCKETIO_MESSAGE_QUEUE` for multi-instance deployments.

## Offline + Sync

- Service worker caches shell + CSS/JS assets, handles offline navigation fallback.
- Forms fall back to local queue (text-only) when offline; files prompt user to reconnect.
- Background flush on `online` event replays queued submissions.

## Security Checklist

- File uploads validated via extension whitelist + `secure_filename`; stored under `static/uploads`.
- Env-driven secrets, optional Sentry DSN, rate limiting can be attached via Flask middlewares.
- CORS limited to API + stream endpoints; production should tighten origins + enforce HTTPS/HSTS.

## Future Enhancements

1. Wire real AI services (OpenAI / Azure / custom) inside `app/services/ai.py` for summaries, tagging, moderation.
2. Enable MongoDB change streams to push realtime events without manual emit.
3. Add CI (GitHub Actions) to lint/test + deploy (Render/Heroku) with environment-specific configs.
4. Extend user accounts + reaction endpoints (likes) with rate limits + auth tokens.
5. Integrate image CDN (S3/Cloudinary) with signed upload URLs for production scale.

## Testing

- Add pytest suite for API contracts and file upload boundaries.
- Lighthouse audit target >80 on performance/accessibility.

---
Developed by Prakash 💻 — Digital Nangle Collective.
