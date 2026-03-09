# Jarvis Deployment Guide

Quick reference for deploying Jarvis to agent-lab infrastructure.

## Prerequisites

1. ✅ Agent-lab infrastructure deployed (EC2, S3, IAM)
2. ✅ Telegram bot created via @BotFather
3. ✅ Anthropic API key

## Deployment Steps

### 1. Store Secrets in SSM

```bash
# Store Telegram bot token
aws ssm put-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --value "YOUR_TELEGRAM_BOT_TOKEN" \
  --type "SecureString" \
  --region us-east-1

# Store Anthropic API key
aws ssm put-parameter \
  --name "/agent-lab/anthropic-api-key" \
  --value "YOUR_ANTHROPIC_API_KEY" \
  --type "SecureString" \
  --region us-east-1

# Verify
aws ssm get-parameters-by-path \
  --path "/agent-lab/" \
  --region us-east-1
```

### 2. Connect to EC2 Instance

```bash
# Get instance ID from infrastructure repo
cd ~/projects/agent-lab-infra
terraform output instance_id

# Connect via SSM
aws ssm start-session --target <instance-id> --region us-east-1
```

### 3. Deploy Jarvis

```bash
# Clone repository
cd /opt/agent-lab/services
sudo git clone https://github.com/reddcloudops/agent-lab-runtime.git jarvis
cd jarvis

# Create minimal .env (secrets come from SSM)
sudo tee /opt/agent-lab/config/.env > /dev/null <<EOF
TELEGRAM_ENABLED=true
MODEL_PROVIDER=anthropic
MODEL_NAME=claude-3-5-sonnet-20241022
AWS_REGION=us-east-1
EOF

# Build and start
sudo docker-compose build
sudo docker-compose up -d

# Check status
sudo docker-compose ps
```

### 4. Verify Deployment

```bash
# Check logs
sudo docker-compose logs -f jarvis-telegram

# Should see:
# "Telegram bot initialized"
# "Telegram bot polling started"

# Check core service
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","agent":"Jarvis",...}
```

### 5. Test Telegram Bot

1. Open Telegram
2. Search for your bot username
3. Send `/start`
4. Send a test message
5. Verify response

### 6. Check Memory

```bash
# View session logs
ls -la /opt/agent-lab/memory/sessions/

# View today's session
cat /opt/agent-lab/memory/sessions/$(date +%Y-%m-%d)-session.md

# View core memory
cat /opt/agent-lab/memory/decisions.md
cat /opt/agent-lab/memory/next-actions.md
```

## Troubleshooting

### Telegram bot not responding

```bash
# Check logs
sudo docker-compose logs jarvis-telegram

# Verify token
aws ssm get-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --with-decryption \
  --region us-east-1

# Test token
curl https://api.telegram.org/bot<TOKEN>/getMe

# Restart
sudo docker-compose restart jarvis-telegram
```

### API errors

```bash
# Check Anthropic key
aws ssm get-parameter \
  --name "/agent-lab/anthropic-api-key" \
  --with-decryption \
  --region us-east-1

# Check logs
sudo docker-compose logs jarvis-core
```

### Memory not persisting

```bash
# Check permissions
ls -la /opt/agent-lab/memory/

# Should be owned by ubuntu:ubuntu
# If not:
sudo chown -R ubuntu:ubuntu /opt/agent-lab/memory/
sudo docker-compose restart
```

## Updating Jarvis

```bash
cd /opt/agent-lab/services/jarvis

# Pull latest
sudo git pull

# Rebuild
sudo docker-compose build

# Restart
sudo docker-compose up -d

# Check logs
sudo docker-compose logs -f
```

## Updating Secrets

```bash
# Update Telegram token
aws ssm put-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --value "NEW_TOKEN" \
  --type "SecureString" \
  --overwrite \
  --region us-east-1

# Restart to pick up new token
cd /opt/agent-lab/services/jarvis
sudo docker-compose restart jarvis-telegram
```

## Monitoring

### Check service status
```bash
sudo docker-compose ps
```

### View logs
```bash
# All services
sudo docker-compose logs -f

# Telegram only
sudo docker-compose logs -f jarvis-telegram

# Core only
sudo docker-compose logs -f jarvis-core
```

### Check memory usage
```bash
sudo docker stats
```

### Check disk usage
```bash
df -h /opt/agent-lab/
du -sh /opt/agent-lab/memory/
du -sh /opt/agent-lab/logs/
```

## Backup

Memory and logs are automatically backed up to S3 every 6 hours via the agent-lab infrastructure backup timer.

Manual backup:
```bash
sudo /usr/local/bin/agent-lab-backup.sh
```

## Stopping Jarvis

```bash
cd /opt/agent-lab/services/jarvis
sudo docker-compose down
```

## Complete Removal

```bash
# Stop services
cd /opt/agent-lab/services/jarvis
sudo docker-compose down

# Remove code
cd /opt/agent-lab/services
sudo rm -rf jarvis

# Memory and logs remain in /opt/agent-lab/memory and /opt/agent-lab/logs
# Delete SSM parameters if desired
aws ssm delete-parameter --name "/agent-lab/telegram-bot-token" --region us-east-1
aws ssm delete-parameter --name "/agent-lab/anthropic-api-key" --region us-east-1
```

## Quick Reference

```bash
# Start
cd /opt/agent-lab/services/jarvis && sudo docker-compose up -d

# Stop
cd /opt/agent-lab/services/jarvis && sudo docker-compose down

# Restart
cd /opt/agent-lab/services/jarvis && sudo docker-compose restart

# Logs
cd /opt/agent-lab/services/jarvis && sudo docker-compose logs -f

# Status
cd /opt/agent-lab/services/jarvis && sudo docker-compose ps

# Rebuild
cd /opt/agent-lab/services/jarvis && sudo docker-compose build && sudo docker-compose up -d
```
