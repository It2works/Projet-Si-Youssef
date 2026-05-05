# Industrial Alarm Analysis API - Ollama Edition 🚀

**AI-powered industrial alarm analysis using Ollama and Qwen 2.5 7B**

## 🎯 What's Different with Ollama?

**Ollama is superior for production use:**
- ⚡ **Fast startup** (seconds vs. minutes)
- 🎯 **Better resource management**
- 🔧 **Easier maintenance**
- 📈 **More reliable for 24/7 operation**
- 🛠️ **Simpler deployment**

## 🚀 Quick Start (5 minutes)

### Prerequisites
- ✅ Ollama installed (with Qwen 2.5 7B)
- ✅ Python 3.9+
- ✅ Your alarm CSV file

### Step 1: Start Ollama
```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Verify model is available
ollama list
# If qwen2.5:7b is not there:
ollama pull qwen2.5:7b
```

### Step 2: Start the API
```bash
# Terminal 3: Start the API
./start_ollama_api.sh
```

### Step 3: Test the System
```bash
# Terminal 4: Run tests
python test_ollama_api.py
```

### Step 4: Access the API
```bash
# API Documentation
http://localhost:8000/docs

# Health Check
curl http://localhost:8000/api/v1/health

# Test Analysis
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "variable_name": "FP_ALM_TRF_DB222_DD8",
    "bit_number": 24,
    "timestamp": "2026-04-24T14:30:00Z",
    "additional_context": "Emergency stop activated"
  }'
```

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | Check system health |
| `/api/v1/analyze` | POST | Analyze single alarm |
| `/api/v1/analyze/batch` | POST | Analyze multiple alarms |
| `/api/v1/monitor/stream` | POST | Real-time stream analysis |
| `/api/v1/alarms/{variable}/{bit}` | GET | Lookup alarm info |
| `/api/v1/system/info` | GET | System information |

## 📊 System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  CSV Alarm Data │───▶│  Knowledge Base │───▶│  Alarm Context  │
│  (320+ alarms)  │    │  (Python Dict)   │    │  + Domain Info  │
└─────────────────┘    └─────────────────┘    └────────┬────────┘
                                                        │
┌─────────────────┐    ┌─────────────────┐             │
│  JSON Input     │───▶│   FastAPI       │◀────────────┘
│  (Real-time)    │    │   Endpoints     │
└─────────────────┘    └────────┬────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │  Prompt Builder │───▶│  Ollama Service │
                       │  (Few-shot)     │    │  (Qwen 2.5 7B) │
                       └─────────────────┘    └────────┬────────┘
                                                       │
                       ┌─────────────────┐             │
                       │ Response Parser │◀────────────┘
                       │ (Structured JSON)│
                       └────────┬────────┘
                                │
                       ┌────────▼────────┐
                       │  API Response   │
                       │  + Recommendations│
                       └─────────────────┘
```

## 🎯 Example Usage

### Single Alarm Analysis
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "variable_name": "FP_ALM_GEN_DB222_DD0",
    "bit_number": 24,
    "timestamp": "2026-04-24T14:30:00Z",
    "additional_context": "Emergency stop in main control room",
    "operator_notes": "System shows emergency stop button pressed"
  }'
```

**Response:**
```json
{
  "alarm_id": "FP_ALM_GEN_DB222_DD0_24",
  "severity": "critical",
  "system": "GEN",
  "description": "Arret d'Urgence General",
  "recommendations": [
    {
      "type": "maintenance",
      "title": "Inspect emergency stop system",
      "description": "Check emergency stop button activation and identify triggering condition",
      "priority": "immediate"
    }
  ],
  "safety_procedures": [
    {
      "procedure_type": "Precaution",
      "description": "Do not reset emergency stop until root cause is identified",
      "required": true
    }
  ],
  "processing_time_ms": 2345
}
```

### Batch Analysis
```bash
curl -X POST "http://localhost:8000/api/v1/analyze/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "alarms": [
      {
        "variable_name": "FP_ALM_GEN_DB222_DD0",
        "bit_number": 24,
        "timestamp": "2026-04-24T14:30:00Z"
      },
      {
        "variable_name": "FP_ALM_TRF_DB222_DD8",
        "bit_number": 24,
        "timestamp": "2026-04-24T14:31:00Z"
      }
    ],
    "analysis_mode": "correlated"
  }'
```

### Real-time Monitoring
```python
import requests
import time
from datetime import datetime

def monitor_alarms():
    """Continuous alarm monitoring"""
    while True:
        # Get latest alarm from your system
        alarm_data = get_latest_alarm_from_scada()

        # Analyze with our API
        response = requests.post(
            "http://localhost:8000/api/v1/monitor/stream",
            json=alarm_data
        )

        if response.status_code == 200:
            analysis = response.json()

            # Take automated action
            if analysis['requires_immediate_attention']:
                alert_maintenance_team(analysis)
                create_work_order(analysis)

        time.sleep(5)  # Check every 5 seconds
```

## ⚙️ Configuration

### Environment Variables (.env)
```bash
# API Settings
PORT=8000
DEBUG=true
ENVIRONMENT=development

# Ollama Settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b

# Processing Settings
MAX_BATCH_SIZE=10
DEFAULT_ANALYSIS_MODE=correlated

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/api.log
```

### Model Selection in Ollama
```bash
# List available models
ollama list

# Use different model (edit services/ollama_service.py):
# self.model = "llama3:70b"  # More powerful
# self.model = "qwen2.5:14b"  # Larger Qwen
# self.model = "gemma:7b"     # Google's model
```

## 🔧 System Components

### 1. Knowledge Base (`services/knowledge_base.py`)
- Parses your CSV file (320+ alarms)
- Organizes into 9 categories
- Provides technical context

### 2. Alarm Analyzer (`services/alarm_analyzer.py`)
- Core business logic
- Determines severity
- Extracts recommendations

### 3. Ollama Service (`services/ollama_service.py`)
- Connects to Ollama API
- Manages model inference
- Handles errors gracefully

### 4. FastAPI Application (`api/main.py`)
- REST API endpoints
- Request validation
- Error handling

### 5. System Prompts (`prompts/system_prompts.py`)
- Expert domain knowledge
- Few-shot examples
- Safety protocols

## 📈 Performance

### Expected Response Times
- **Single alarm**: 2-5 seconds
- **Batch (10 alarms)**: 15-30 seconds
- **Stream monitoring**: 1-3 seconds per alarm

### Resource Usage
- **CPU**: 20-40% during analysis
- **RAM**: ~1-2GB (Python + Ollama)
- **GPU**: Managed by Ollama (your RTX 3050)
- **Disk**: ~100MB for application

## 🛠️ Troubleshooting

### "Ollama connection refused"
```bash
# Start Ollama
ollama serve

# Check it's running
curl http://localhost:11434/api/tags
```

### "Model not found"
```bash
# List available models
ollama list

# Pull Qwen 2.5 7B
ollama pull qwen2.5:7b

# Or use a different model
ollama pull llama3:8b
```

### "Port 8000 already in use"
```bash
# Use different port
python -m uvicorn api.main:app --port 8001
```

### "Slow response times"
```bash
# Check Ollama is using GPU
ollama ps

# Reduce context size in services/ollama_service.py
# Change: "num_predict": 1024  # instead of 2048
```

## 🎯 Supported Alarm Systems

| Code | System | Alarms |
|------|--------|--------|
| GEN | General | 32 alarms |
| SST | Substation | 32 alarms |
| TRF | Transformer | 32 alarms |
| COM | Commutator | 32 alarms |
| SID | Hydraulic | 32 alarms |
| FUM | Fume | 32 alarms |
| RAF | Cooling | 32 alarms |
| REL | Electrode | 32 alarms |
| ADD | Additive | 64 alarms |

## 🚀 Production Deployment

### Systemd Service
```bash
# /etc/systemd/system/alarm-api.service
[Unit]
Description=Industrial Alarm Analysis API
After=network.target ollama.service

[Service]
Type=simple
User=alarmuser
WorkingDirectory=/home/ghassen/Desktop/Projet_Si_Youssef
ExecStart=/home/ghassen/Desktop/Projet_Si_Youssef/venv/bin/python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

### Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name alarm-api.yourcompany.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🎉 Key Benefits

1. **⚡ Fast Setup**: 5 minutes to running
2. **🧠 Expert Knowledge**: 320+ industrial patterns
3. **🛡️ Safety Focused**: Critical procedures included
4. **📈 Scalable**: Real-time streams + batch processing
5. **🔧 Easy Integration**: REST API + JSON responses
6. **💡 Accurate**: Latest Qwen 2.5 7B model
7. **🌐 Multi-language**: French/English support
8. **💪 Production Ready**: Error handling + logging

## 📚 Next Steps

1. **Test the API**: `python test_ollama_api.py`
2. **Access Documentation**: http://localhost:8000/docs
3. **Integrate with SCADA**: Connect to your monitoring systems
4. **Customize Prompts**: Edit `prompts/system_prompts.py`
5. **Add More Alarms**: Update the CSV file

---

**Your Ollama-powered Industrial Alarm Analysis System is ready!** 🎉

The system combines expert domain knowledge with cutting-edge AI to provide intelligent, actionable recommendations for maintaining safe and efficient industrial operations.