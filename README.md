# Industrial Alarm Analyzer

AI-powered industrial alarm analysis system, organized as two top-level apps:

```
.
├── backend/    # FastAPI + Qwen 2.5 7B service (Python)
└── frontend/   # React + Vite + TypeScript console (production-grade UI)
```

Both apps run independently and talk to each other via HTTP.

---

## 1. Backend (port 8000)

```bash
./backend/start_api.sh        # HuggingFace transformers backend
# or
./backend/start_ollama_api.sh # Ollama backend
```

- Swagger docs: http://localhost:8000/docs
- Health:       http://localhost:8000/api/v1/health

See [`backend/README.md`](backend/README.md) for details and endpoints.

## 2. Frontend (port 5173)

```bash
cd frontend
npm install   # only the first time
npm run dev
```

Then open http://localhost:5173.

The dev server proxies `/api/*` to `http://localhost:8000`, so no CORS setup
is needed. To point the frontend at a different API host, copy
`frontend/.env.example` → `frontend/.env` and set `VITE_API_BASE`.

See [`frontend/README.md`](frontend/README.md) for details.

---

## Typical workflow

1. **Terminal 1** — start the backend:

   ```bash
   ./backend/start_api.sh
   ```

2. **Terminal 2** — start the frontend:

   ```bash
   cd frontend && npm run dev
   ```

3. Open http://localhost:5173 — pick a tab (Single / Batch / Stream), edit
   the JSON payload, click **Send**, and inspect the rich response or raw
   JSON.

## Project documentation

- [`QUICKSTART.md`](QUICKSTART.md) – quick start guide
- [`backend/OLLAMA_README.md`](backend/OLLAMA_README.md) – Ollama setup notes
- [`1.md`](1.md), [`2.md`](2.md) – original design notes
