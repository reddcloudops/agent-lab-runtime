# Jarvis Architecture

## Overview

Jarvis is a personal AI agent designed with simplicity and extensibility in mind. It follows a clean architecture pattern that separates concerns and allows for easy provider switching.

## Core Components

### 1. FastAPI Application (`app.py`)
- Main entry point
- Serves web UI
- Includes API router
- Handles startup initialization

### 2. API Router (`router.py`)
- `/api/chat` - Chat endpoint
- `/api/memory` - Memory retrieval
- Orchestrates the agent loop

### 3. Memory Manager (`memory_manager.py`)
- Manages structured markdown files
- Creates memory directory structure
- Loads/saves core memory files:
  - `decisions.md` - Important decisions
  - `next-actions.md` - Action items
  - `inbox.md` - Temporary notes
  - `projects/agent-lab.md` - Project documentation

### 4. Session Manager (`session_manager.py`)
- Manages daily conversation logs
- Saves to `sessions/YYYY-MM-DD-session.md`
- Provides session history for context

### 5. Provider Router (`provider_router.py`)
- Routes requests to configured LLM provider
- Abstracts provider-specific logic
- Easy to switch providers via config

### 6. Provider Interface (`providers/`)
- `base.py` - Abstract base class
- `anthropic_provider.py` - Anthropic Claude implementation
- `openai_provider.py` - OpenAI placeholder
- Future: Gemini, local models

## Agent Loop

```
User Message
    ↓
Load Memory Context
    ↓
Load Session History
    ↓
Build LLM Messages
    ↓
Call Provider (Anthropic/OpenAI)
    ↓
Generate Response
    ↓
Save to Session
    ↓
Return to User
```

## Memory System

### Structure
```
/opt/agent-lab/memory/
├── sessions/           # Daily conversation logs
├── projects/           # Project documentation
├── summaries/          # Session summaries (future)
├── decisions.md        # Important decisions
├── next-actions.md     # Action items
└── inbox.md            # Temporary notes
```

### Memory Loading
On each chat request, Jarvis loads:
1. Core memory files (decisions, actions, inbox, projects)
2. Today's session history (last 2000 chars)
3. Combines into context for LLM

### Memory Persistence
- All memory stored as markdown files
- Human-readable and editable
- Backed up to S3 every 6 hours (via agent-lab infrastructure)
- Survives container restarts

## Provider Abstraction

### Why Provider Abstraction?
- Easy to switch between Anthropic, OpenAI, Gemini, local models
- No vendor lock-in
- Test different models without code changes

### How to Add a New Provider

1. **Create provider class:**
```python
# jarvis/providers/gemini_provider.py
from .base import BaseProvider

class GeminiProvider(BaseProvider):
    def generate(self, messages, max_tokens, temperature):
        # Implement Gemini API call
        pass
    
    def get_provider_name(self):
        return "gemini"
```

2. **Update provider router:**
```python
# jarvis/provider_router.py
elif provider_name == "gemini":
    return GeminiProvider()
```

3. **Update config:**
```bash
MODEL_PROVIDER=gemini
GEMINI_API_KEY=your-key
```

## Configuration

### Environment Variables
- `ANTHROPIC_API_KEY` - Anthropic API key
- `OPENAI_API_KEY` - OpenAI API key
- `MODEL_PROVIDER` - Provider to use (anthropic, openai, gemini, local)
- `MODEL_NAME` - Model name (e.g., claude-3-5-sonnet-20241022)
- `AGENT_NAME` - Agent name (default: Jarvis)
- `MAX_TOKENS` - Max response tokens (default: 4096)
- `TEMPERATURE` - Model temperature (default: 0.7)

### Paths
- Memory: `/app/memory` (mounted from `/opt/agent-lab/memory`)
- Logs: `/app/logs` (mounted from `/opt/agent-lab/logs`)
- Config: `/opt/agent-lab/config/.env`

## Web UI

### Features
- Real-time chat interface
- Memory sidebar showing:
  - Next Actions
  - Decisions
  - Inbox
- Auto-refresh memory every 30 seconds
- Dark theme optimized for readability

### Technology
- Pure HTML/CSS/JavaScript
- No frontend framework
- Served by FastAPI
- Jinja2 templates

## Deployment

### Docker
- Runs as non-root user (appuser)
- Health checks enabled
- Auto-restart on failure
- Volumes mounted for persistence

### Integration with Agent Lab Infrastructure
- Uses shared memory directory
- Uses shared logs directory
- Reads config from shared .env
- Backed up to S3 automatically

## Future Enhancements

### Phase 2: Session Summarization
- Automatically summarize long sessions
- Store summaries in `memory/summaries/`
- Load summaries instead of full history

### Phase 3: Multi-Agent Coordination
- Jarvis becomes control-plane agent
- Routes tasks to specialized agents
- Maintains system-wide context

### Phase 4: Tool/Function Calling
- Allow Jarvis to call tools
- AWS operations
- Code execution
- Web search

### Phase 5: Vector Search
- Add vector database for memory
- Semantic search across sessions
- Better context retrieval

## Design Principles

1. **Simplicity First** - Start minimal, add complexity only when needed
2. **Human-Readable Memory** - Markdown files, not databases
3. **Provider Agnostic** - Easy to switch LLM providers
4. **Production Ready** - Logging, health checks, error handling
5. **Extensible** - Clean architecture for future enhancements

## Security

- API keys in environment variables (not code)
- No secrets in logs
- Non-root container user
- No inbound network access (SSM only)
- Memory backed up encrypted to S3

## Performance

- Lightweight FastAPI
- Minimal dependencies
- Fast startup (<5 seconds)
- Low memory footprint (~100MB)
- Suitable for t3.micro instance

## Monitoring

- Health endpoint: `/health`
- Logs: `/opt/agent-lab/logs/jarvis-{date}.log`
- Docker health checks
- Session files for conversation history

## Troubleshooting

### Check logs
```bash
docker-compose logs -f jarvis-core
```

### Check memory
```bash
ls -la /opt/agent-lab/memory/
```

### Test API
```bash
curl http://localhost:8000/health
```

### Restart service
```bash
docker-compose restart jarvis-core
```


## Telegram Integration

### Overview
Telegram is the primary user-facing interface for Jarvis. The web UI remains available for admin/debug purposes.

### Architecture

```
┌─────────────────┐
│  Telegram User  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ telegram_bot.py │  (Adapter Layer)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ chat_service.py │  (Shared Business Logic)
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌──────────┐
│ Memory │ │ Provider │
└────────┘ └──────────┘
```

### Components

#### telegram_bot.py
- Telegram adapter layer
- Handles Telegram-specific logic
- Commands: `/start`, `/help`
- Forwards messages to `chat_service`
- Returns responses to Telegram

#### chat_service.py
- Shared business logic
- Used by both Telegram and FastAPI
- Loads memory context
- Calls LLM provider
- Saves to session
- No duplicate logic

### Message Flow

```
1. User sends Telegram message
2. telegram_bot receives update
3. Extracts message text
4. Calls chat_service.process_message()
5. chat_service loads memory
6. chat_service calls provider
7. chat_service saves session
8. Returns response
9. telegram_bot sends to Telegram
```

### Docker Services

#### jarvis-core
- FastAPI application
- Web UI on port 8000
- API endpoints
- Health checks

#### jarvis-telegram
- Telegram bot
- Polling mode
- No exposed ports
- Shares memory/logs with core

Both services:
- Mount same volumes
- Read same .env
- Use same memory files
- Write to same session logs

### Configuration

```bash
# Enable Telegram
TELEGRAM_ENABLED=true

# Bot token from @BotFather
TELEGRAM_BOT_TOKEN=123456789:ABCdef...

# Polling mode (vs webhook)
TELEGRAM_POLLING=true
```

### Creating a Telegram Bot

1. Open Telegram
2. Message [@BotFather](https://t.me/botfather)
3. Send `/newbot`
4. Choose bot name and username
5. Copy the bot token
6. Add to `.env`:
   ```
   TELEGRAM_BOT_TOKEN=your-token-here
   TELEGRAM_ENABLED=true
   ```

### Telegram Commands

- `/start` - Welcome message and introduction
- `/help` - Show available commands
- Any text message - Chat with Jarvis

### Session Logging

All Telegram conversations are logged to the same session files as web UI:
- `memory/sessions/YYYY-MM-DD-session.md`
- User ID format: `telegram_{username}` or `telegram_{user_id}`
- Same format as API conversations

### Advantages

1. **Mobile Access** - Chat from phone anywhere
2. **Desktop Access** - Telegram desktop app
3. **Notifications** - Push notifications for responses
4. **Persistent** - Conversation history in Telegram
5. **Familiar** - Users already know Telegram
6. **No Auth** - Telegram handles authentication

### Deployment

```bash
# Build and start both services
docker-compose up -d

# Check Telegram bot logs
docker-compose logs -f jarvis-telegram

# Restart Telegram bot
docker-compose restart jarvis-telegram
```

### Testing Locally

```bash
# Terminal 1: Run core
uvicorn jarvis.app:app --reload

# Terminal 2: Run Telegram bot
python -m jarvis.telegram_bot

# Terminal 3: Test
# Open Telegram and message your bot
```

### Troubleshooting

**Bot not responding:**
```bash
# Check logs
docker-compose logs jarvis-telegram

# Verify token
curl https://api.telegram.org/bot<TOKEN>/getMe

# Check config
docker-compose exec jarvis-telegram env | grep TELEGRAM
```

**Messages not saving:**
```bash
# Check memory directory
ls -la /opt/agent-lab/memory/sessions/

# Check permissions
docker-compose exec jarvis-telegram ls -la /app/memory/
```

### Future Enhancements

- Webhook mode (instead of polling)
- Group chat support
- Inline queries
- Callback buttons for actions
- File/image support
- Voice message transcription
