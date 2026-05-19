# Alarm Analyzer · Frontend

A production-grade React (Vite + TypeScript + Tailwind) console for the
Industrial Alarm Analysis API.

## Features

- Beautiful, modern UI with light theme and gradient hero
- Three modes: **Single**, **Batch**, **Stream**
- JSON request editor with live validation, formatting, Tab indent
- Three response views: **Pretty** (rich UI cards), **Tree** (collapsible),
  **Raw** (formatted JSON)
- Live health badge polling `/api/v1/health` every 15s
- One-click example payloads, Copy & Download response

## Run

The API must be running on `http://localhost:8000` (default in this repo).

```bash
cd frontend
npm install
npm run dev
```

Then open http://localhost:5173.

The dev server proxies `/api/*` requests to the FastAPI backend at port 8000,
so you don't need to worry about CORS.

### Custom API base

To point the frontend to a different API, copy `.env.example` to `.env` and
set:

```
VITE_API_BASE=https://your-api.example.com
```

## Build

```bash
npm run build
npm run preview
```
