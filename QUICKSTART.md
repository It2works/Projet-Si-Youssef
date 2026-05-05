# 🚀 Quick Start Guide - Ollama Edition

## ⚡ 5-Minute Setup

### 1. Install Dependencies (1 minute)
```bash
./backend/install_ollama.sh
```

### 2. Start Ollama (1 minute)
```bash
# Terminal 1
ollama serve
```

### 3. Start API (1 minute)
```bash
# Terminal 2
./backend/start_ollama_api.sh
```

### 4. Test System (2 minutes)
```bash
# Terminal 3
cd backend && python test_ollama_api.py
```

### 5. (Optional) Start the React console
```bash
# Terminal 4
cd frontend && npm install && npm run dev
# Then open http://localhost:5173
```

### 5. Access API
```bash
# Browser
http://localhost:8000/docs

# Or test with curl
curl http://localhost:8000/api/v1/health
```

## 🎯 Test the System

### Single Alarm Analysis
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "variable_name": "FP_ALM_TRF_DB222_DD8",
    "bit_number": 24,
    "timestamp": "2026-04-24T14:30:00Z",
    "additional_context": "Emergency stop in transformer cabin"
  }'
```

### Expected Response
```json
{
  "alarm_id": "FP_ALM_TRF_DB222_DD8_24",
  "severity": "critical",
  "system": "TRF",
  "description": "Arret d'Urgence Cabine Transformateur",
  "recommendations": [
    {
      "type": "maintenance",
      "title": "Inspect transformer cabin for fire or damage",
      "description": "Check for smoke, fire, or physical damage in transformer cabin",
      "priority": "immediate"
    }
  ],
  "safety_procedures": [
    {
      "procedure_type": "Precaution",
      "description": "Use arc flash PPE Category 3+ when approaching equipment",
      "required": true
    }
  ]
}
```

## 🔧 What's Running?

- **FastAPI**: Web framework (port 8000)
- **Ollama**: AI model runtime (port 11434)
- **Qwen 2.5 7B**: Language model
- **Knowledge Base**: Your 320+ industrial alarms

## 📁 Project Structure
```
Projet_Si_Youssef/
├── backend/
│   ├── api/                    # FastAPI application
│   ├── services/               # Business logic + Ollama
│   ├── prompts/                # Expert prompts
│   ├── utils/                  # Configuration
│   ├── logs/                   # Application logs
│   ├── Export_Alarme_FP_01.csv # Your alarm data
│   ├── install_ollama.sh       # Installation script
│   ├── start_ollama_api.sh     # Startup script
│   ├── test_ollama_api.py      # Test script
│   └── OLLAMA_README.md        # Full documentation
└── frontend/                   # React + Vite UI
```

## 🛠️ Troubleshooting

### Ollama not running?
```bash
ollama serve
```

### Model not found?
```bash
ollama pull qwen2.5:7b
```

### Port 8000 in use?
```bash
./start_ollama_api.sh  # Will auto-find available port
```

### Want to see logs?
```bash
tail -f backend/logs/api.log
```

## 📚 Next Steps

1. **Read full docs**: `cat backend/OLLAMA_README.md`
2. **Test all endpoints**: http://localhost:8000/docs
3. **Customize prompts**: Edit `backend/prompts/system_prompts.py`
4. **Add more alarms**: Update CSV file (`backend/Export_Alarme_FP_01.csv`)
5. **Integrate with systems**: Connect to SCADA/PLC

## 🎉 You're Ready!

Your AI-powered industrial alarm analysis system is running and ready to provide expert recommendations for:

- 🔧 **Maintenance**: What to repair and how
- ⚠️ **Safety**: Critical procedures and warnings
- ⚙️ **Operations**: Process improvements

**Response time: 2-5 seconds per alarm**

---

**Questions? Check OLLAMA_README.md for comprehensive documentation.**