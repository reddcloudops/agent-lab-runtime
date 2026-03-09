# Jarvis - Personal AI Agent

Jarvis is your personal AI assistant accessible via **Telegram** and web UI. It helps with planning, architecture decisions, and system coordination while maintaining persistent memory across conversations.

## Features

- **Telegram bot** - Primary interface for phone and desktop
- **Web UI** - Optional admin/debug interface
- **Structured markdown memory** for persistent context
- **Session logging** with daily conversation files
- **Provider abstraction** for easy model switching (Anthropic, OpenAI, etc.)
- **Docker Compose deployment** on EC2

## Quick Start

### 1. Create Telegram Bot

1. Open Telegram and message [@BotFather](https://t.me/botfather)
2. Send `/newbot`
3. Follow prompts to name your bot
4. Copy the bot token (looks like `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Create local directories
mkdir -p memory/sessions memory/projects memory/summaries logs

# Create .env file
cat > .env << EOF
ANTHROPIC_API_KEY=your-anthropic-key-here
TELEGRAM_BOT_TOKEN=your-telegram-bot-token-here
TELEGRAM_ENABLED=true
MODEL_PROVIDER=anthropic
MODEL_NAME=claude-3-5-sonnet-20241022
EOF

# Run Jarvis core (web UI)
uvicorn jarvis.app:app --reload

# In another terminal, run Telegram bot
python -m jarvis.telegram_bot
```

Visit http://localhost:8000 for web UI

### 3. Deploy to Agent Lab

```bash
# On your agent-lab EC2 instance
cd /opt/agent-lab/services
git clone https://github.com/reddcloudops/agent-lab-runtime.git jarvis
cd jarvis

# Store secrets in SSM Parameter Store (recommended)
aws ssm put-parameter \
  --name "/agent-lab/anthropic-api-key" \
  --value "your-anthropic-key" \
  --type "SecureString" \
  --region us-east-1

aws ssm put-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --value "your-telegram-bot-token" \
  --type "SecureString" \
  --region us-east-1

# Or add to /opt/agent-lab/config/.env (not recommended):
# sudo nano /opt/agent-lab/config/.env
# ANTHROPIC_API_KEY=your-key
# TELEGRAM_BOT_TOKEN=your-bot-token
# TELEGRAM_ENABLED=true

# Build and start
docker-compose build
docker-compose up -d

# Check logs
docker-compose logs -f jarvis-telegram
```

### 4. Chat with Jarvis

Open Telegram, find your bot, and send `/start`

## Project Structure

```
agent-lab-runtime/
├── jarvis/
│   ├── app.py                 # FastAPI application
│   ├── router.py              # API endpoints
│   ├── chat_service.py        # Shared chat logic
│   ├── telegram_bot.py        # Telegram adapter
│   ├── config.py              # Configuration
│   ├── logger.py              # Logging setup
│   ├── memory_manager.py      # Memory management
│   ├── session_manager.py     # Session logging
│   ├── provider_router.py     # Provider routing
│   └── providers/
│       ├── base.py            # Provider interface
│       ├── anthropic_provider.py
│       └── openai_provider.py
├── templates/
│   └── index.html             # Web UI
├── static/                    # Static assets
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Memory Structure

Jarvis maintains structured memory in `/opt/agent-lab/memory/`:

```
memory/
├── sessions/                  # Daily conversation logs
│   └── YYYY-MM-DD-session.md
├── projects/                  # Project documentation
│   └── agent-lab.md
├── summaries/                 # Session summaries
├── decisions.md               # Important decisions
├── next-actions.md            # Action items
└── inbox.md                   # Temporary notes
```

## Interfaces

### Telegram (Primary)
- Direct messages to your bot
- Works on phone and desktop
- Persistent conversations
- `/start` - Start conversation
- `/help` - Show help

### Web UI (Admin/Debug)
- http://localhost:8000
- Chat interface
- Memory sidebar
- View decisions, actions, inbox

### API (Programmatic)
```bash
# Health check
curl http://localhost:8000/health

# Chat
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello Jarvis"}'

# Get memory
curl http://localhost:8000/api/memory
```

## Environment Variables

Secrets can be stored in **AWS SSM Parameter Store** (recommended) or in `.env` file.

### SSM Parameter Store (Recommended)

```bash
# Store secrets in SSM
aws ssm put-parameter \
  --name "/agent-lab/anthropic-api-key" \
  --value "your-key" \
  --type "SecureString" \
  --region us-east-1

aws ssm put-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --value "your-token" \
  --type "SecureString" \
  --region us-east-1
```

See [SECRETS.md](SECRETS.md) for complete guide.

### .env File (Alternative)

```bash
# Required
ANTHROPIC_API_KEY=your-key-here
TELEGRAM_BOT_TOKEN=your-bot-token-here

# Telegram Config
TELEGRAM_ENABLED=true
TELEGRAM_POLLING=true

# Model Config
MODEL_PROVIDER=anthropic
MODEL_NAME=claude-3-5-sonnet-20241022
AGENT_NAME=Jarvis
MAX_TOKENS=4096
TEMPERATURE=0.7
```

## Docker Services

### jarvis-core
- FastAPI web service
- Port 8000
- Health checks enabled
- Web UI and API

### jarvis-telegram
- Telegram bot
- Polling mode
- Shares memory with core
- Auto-restart

Both services:
- Mount `/opt/agent-lab/memory`
- Mount `/opt/agent-lab/logs`
- Read `/opt/agent-lab/config/.env`
- Use same configuration

## How It Works

### Message Flow
```
Telegram DM
    ↓
telegram_bot adapter
    ↓
chat_service (shared)
    ↓
Load memory context
    ↓
Load session history
    ↓
Call LLM provider
    ↓
Generate response
    ↓
Save to session
    ↓
Return to Telegram
```

### Shared Logic
Both Telegram and web UI use `chat_service.py`:
- No duplicate business logic
- Same memory access
- Same session logging
- Same provider calls

## Switching Providers

To switch from Anthropic to OpenAI:

1. Update `.env`:
```bash
MODEL_PROVIDER=openai
OPENAI_API_KEY=your-key-here
```

2. Implement `OpenAIProvider` in `jarvis/providers/openai_provider.py`

3. Restart services:
```bash
docker-compose restart
```

## Troubleshooting

### Check Telegram bot logs
```bash
docker-compose logs -f jarvis-telegram
```

### Check core logs
```bash
docker-compose logs -f jarvis-core
```

### Test Telegram bot token
```bash
curl https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getMe
```

### Restart services
```bash
docker-compose restart
```

### Check memory
```bash
ls -la /opt/agent-lab/memory/
```

## Production Notes

- Telegram bot runs 24/7 in polling mode
- All conversations saved to daily session files
- Memory backed up to S3 every 6 hours (via agent-lab infrastructure)
- Logs to `/opt/agent-lab/logs/jarvis-{date}.log`
- Auto-restart on failure
- Non-root container user

## Future Enhancements

- Session summarization
- Multi-agent coordination
- Tool/function calling
- Vector search for memory
- Additional providers (Gemini, local models)
- Webhook mode for Telegram (instead of polling)

## See Also

- [ARCHITECTURE.md](ARCHITECTURE.md) - Detailed architecture
- [agent-lab-infra](https://github.com/reddcloudops/agent-lab-infra) - Infrastructure repo
