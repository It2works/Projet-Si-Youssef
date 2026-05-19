# Projet SI — El Floudah

Deux applications indépendantes pour la supervision et l'analyse des alarmes
du four à arc d'El Floudah.

```
.
├── dashboard/         # Tableau de bord KPI (Node.js + React)
└── Alarm Analysis/    # Analyseur IA des alarmes (FastAPI + React TS)
```

---

## 1 · `dashboard/` — Tableau de bord alarmes

Visualisation des KPI (ALARME / NORMAL, durées, zones, heatmap…) à partir
du CSV `FP_05_05_26_simplified.csv`.

**Backend (port 4000)**

```bash
cd dashboard/backend
npm install
npm start
```

**Frontend (port 5173)**

```bash
cd dashboard/frontend
npm install
npm run dev
```

Ouvrir <http://localhost:5173>.

---

## 2 · `Alarm Analysis/` — Analyseur IA des alarmes

API FastAPI propulsée par Qwen 2.5 7B + interface React/TypeScript.

**Backend (port 8000)**

```bash
# Option A — Ollama (recommandé)
./"Alarm Analysis"/backend/start_ollama_api.sh

# Option B — HuggingFace transformers
./"Alarm Analysis"/backend/start_api.sh
```

Swagger : <http://localhost:8000/docs>

**Frontend (port 5173)**

```bash
cd "Alarm Analysis/frontend"
npm install
npm run dev
```

Ouvrir <http://localhost:5173>.

> Les deux frontends utilisent le port `5173` — lance un seul à la fois,
> ou démarre l'un d'eux avec un port alternatif :
>
> ```bash
> npm run dev -- --port 5174
> ```

---

## Lancement simultané — quatre terminaux

| Terminal | Commande |
|---|---|
| 1 — Dashboard API | `cd dashboard/backend && npm start` |
| 2 — Dashboard UI | `cd dashboard/frontend && npm run dev` |
| 3 — Analyse IA API | `./"Alarm Analysis"/backend/start_ollama_api.sh` |
| 4 — Analyse IA UI | `cd "Alarm Analysis/frontend" && npm run dev -- --port 5174` |

Ouvrir ensuite <http://localhost:5173> (dashboard) et
<http://localhost:5174> (analyse IA).
