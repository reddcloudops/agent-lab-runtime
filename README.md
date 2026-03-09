# Agent Lab Runtime

Minimal Dockerized Python service for running AI agents on agent-lab infrastructure.

## Features

- FastAPI web service with `/health` and `/chat` endpoints
- Markdown-based memory storage in `/opt/agent-lab/memory`
- Structured logging to `/opt/agent-lab/logs`
- Environment config from `/opt/agent-lab/config/.env`
- Docker Compose deployment
- Production-ready with health checks

## Project Structure

```
agent-lab-runtime/
├── app/
│   ├── main.py       # FastAPI application
│   ├── config.py     # Configuration management
│   ├── logger.py     # Logging setup
│   └── memory.py     # Memory storage
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Create local directories
mkdir -p memory logs config
echo "API_KEY=test" > config/.env

# Run locally
uvicorn app.main:app --reload
```

## Deployment to Agent Lab

1. **Clone to your agent-lab host:**
```bash
git clone https://github.com/reddcloudops/agent-lab-runtime.git
cd agent-lab-runtime
```

2. **Copy docker-compose.yml to agent-lab services:**
```bash
sudo cp docker-compose.yml /opt/agent-lab/services/
```

3. **Build and start:**
```bash
cd /opt/agent-lab/services
sudo docker-compose build
sudo docker-compose up -d
```

4. **Check status:**
```bash
sudo docker-compose ps
sudo docker-compose logs -f
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### Chat
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "session_id": "user123"}'
```

### Get Memory
```bash
curl http://localhost:8000/memory/session_user123
```

### List Memory Keys
```bash
curl http://localhost:8000/memory
```

## Environment Variables

Create `/opt/agent-lab/config/.env`:

```bash
# API Keys
API_KEY=your-api-key-here

# Add your custom config here
```

## Memory Storage

Conversations are stored as markdown files in `/opt/agent-lab/memory/`:
- `session_{session_id}.md` - Chat history per session
- Automatically backed up to S3 every 6 hours

## Logs

Logs are written to `/opt/agent-lab/logs/`:
- `agent-{date}.log` - Daily log files
- Automatically backed up to S3 every 6 hours

## Customization

Replace the echo logic in `app/main.py` with your actual agent implementation:

```python
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    # Your agent logic here
    response_text = your_agent_function(request.message)
    
    # Save to memory
    memory.append(f"session_{request.session_id}", ...)
    
    return ChatResponse(...)
```

## Production Notes

- Service runs as non-root user (appuser)
- Health checks enabled
- Automatic restart on failure
- Logs to both file and console
- Memory persists across container restarts
