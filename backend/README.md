# Backend · Industrial Alarm Analysis API

FastAPI service that analyzes industrial alarms using a Qwen 2.5 7B model.

## Layout

```
backend/
├── api/                 # FastAPI app, routes, Pydantic models
├── services/            # Alarm analyzer, Ollama service, knowledge base
├── utils/               # Config, logger
├── prompts/             # LLM prompt templates
├── data/                # Auxiliary data
├── logs/                # Runtime logs (created on first run)
├── venv/                # Python virtual environment
├── Export_Alarme_FP_01.csv   # Knowledge base CSV
├── requirements.txt
├── .env / .env.example
├── start_api.sh         # Start (HuggingFace transformers backend)
├── start_ollama_api.sh  # Start (Ollama backend)
├── install.sh
├── install_ollama.sh
└── test_api.py / test_ollama_api.py
```

## Run

From the project root (or anywhere — the scripts `cd` to their own folder):

```bash
./backend/start_api.sh        # transformers + Qwen
# or
./backend/start_ollama_api.sh # Ollama edition
```

The API listens on `http://0.0.0.0:8000`.

- Swagger UI: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health

## Endpoints

| Method | Path                                       | Purpose                             |
| ------ | ------------------------------------------ | ----------------------------------- |
| GET    | `/api/v1/health`                           | Service + model + KB status         |
| POST   | `/api/v1/analyze`                          | Analyze a single alarm              |
| POST   | `/api/v1/analyze/batch`                    | Correlated batch analysis (≤ 50)    |
| POST   | `/api/v1/monitor/stream`                   | Real-time stream alarm assessment   |
| GET    | `/api/v1/system/info`                      | System / model / KB statistics      |
| GET    | `/api/v1/alarms/{variable_name}/{bit}`     | Look up an alarm in the KB          |

See `api/models.py` for full request/response schemas, or open `/docs`.
