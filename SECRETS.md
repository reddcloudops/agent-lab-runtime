# Secrets Management with AWS SSM Parameter Store

Jarvis can load secrets from AWS SSM Parameter Store instead of storing them in `.env` files.

## Why SSM Parameter Store?

- ✅ Secrets encrypted at rest
- ✅ Not stored in files or git
- ✅ Centralized secret management
- ✅ IAM-controlled access
- ✅ Audit trail of access
- ✅ Already integrated with agent-lab infrastructure

## Setup

### 1. Store Telegram Bot Token

```bash
aws ssm put-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --value "123456789:ABCdefGHIjklMNOpqrsTUVwxyz" \
  --type "SecureString" \
  --region us-east-1
```

### 2. Store Anthropic API Key

```bash
aws ssm put-parameter \
  --name "/agent-lab/anthropic-api-key" \
  --value "sk-ant-..." \
  --type "SecureString" \
  --region us-east-1
```

### 3. Verify Parameters

```bash
# List parameters
aws ssm get-parameters-by-path \
  --path "/agent-lab/" \
  --region us-east-1

# Get specific parameter (decrypted)
aws ssm get-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --with-decryption \
  --region us-east-1 \
  --query 'Parameter.Value' \
  --output text
```

## How It Works

Jarvis config loads secrets in this order:

1. **Check environment variable** (from `.env` file)
2. **If not found, check SSM Parameter Store**
3. **If not found, use empty string**

### Example Flow

```python
# In jarvis/config.py
if not self.telegram_bot_token:
    self.telegram_bot_token = get_ssm_parameter("/agent-lab/telegram-bot-token")
```

## Configuration Options

### Option 1: SSM Only (Recommended)

**`.env` file:**
```bash
TELEGRAM_ENABLED=true
MODEL_PROVIDER=anthropic
AWS_REGION=us-east-1
```

**SSM Parameters:**
- `/agent-lab/telegram-bot-token`
- `/agent-lab/anthropic-api-key`

### Option 2: Mixed (SSM + .env)

**`.env` file:**
```bash
TELEGRAM_BOT_TOKEN=123456789:ABC...
TELEGRAM_ENABLED=true
MODEL_PROVIDER=anthropic
```

**SSM Parameters:**
- `/agent-lab/anthropic-api-key`

### Option 3: .env Only (Not Recommended)

**`.env` file:**
```bash
TELEGRAM_BOT_TOKEN=123456789:ABC...
ANTHROPIC_API_KEY=sk-ant-...
TELEGRAM_ENABLED=true
```

## IAM Permissions

The EC2 instance already has SSM Parameter Store read access via the `ssm-parameter-access` policy:

```json
{
  "Effect": "Allow",
  "Action": [
    "ssm:GetParameter",
    "ssm:GetParameters",
    "ssm:GetParametersByPath"
  ],
  "Resource": "arn:aws:ssm:us-east-1:*:parameter/agent-lab/*"
}
```

## Update Existing Parameters

```bash
aws ssm put-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --value "new-token-here" \
  --type "SecureString" \
  --overwrite \
  --region us-east-1
```

## Delete Parameters

```bash
aws ssm delete-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --region us-east-1
```

## Troubleshooting

### Check if Jarvis can access SSM

```bash
# Connect to instance
aws ssm start-session --target <instance-id> --region us-east-1

# Test SSM access
aws ssm get-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --with-decryption \
  --region us-east-1
```

### Check Jarvis logs

```bash
docker-compose logs jarvis-telegram | grep "SSM"
```

### Verify IAM role

```bash
# Check instance role
aws ec2 describe-instances \
  --instance-ids <instance-id> \
  --query 'Reservations[0].Instances[0].IamInstanceProfile' \
  --region us-east-1
```

## Security Best Practices

1. ✅ **Use SSM for secrets** - Don't store in .env
2. ✅ **Use SecureString type** - Encrypted at rest
3. ✅ **Least privilege IAM** - Only /agent-lab/* prefix
4. ✅ **Rotate secrets** - Update parameters periodically
5. ✅ **Audit access** - CloudTrail logs SSM access
6. ✅ **Don't commit .env** - Already in .gitignore

## Migration from .env to SSM

If you already have secrets in `.env`:

```bash
# 1. Extract values from .env
TELEGRAM_TOKEN=$(grep TELEGRAM_BOT_TOKEN /opt/agent-lab/config/.env | cut -d'=' -f2)
ANTHROPIC_KEY=$(grep ANTHROPIC_API_KEY /opt/agent-lab/config/.env | cut -d'=' -f2)

# 2. Store in SSM
aws ssm put-parameter \
  --name "/agent-lab/telegram-bot-token" \
  --value "$TELEGRAM_TOKEN" \
  --type "SecureString" \
  --region us-east-1

aws ssm put-parameter \
  --name "/agent-lab/anthropic-api-key" \
  --value "$ANTHROPIC_KEY" \
  --type "SecureString" \
  --region us-east-1

# 3. Remove from .env
sed -i '/TELEGRAM_BOT_TOKEN/d' /opt/agent-lab/config/.env
sed -i '/ANTHROPIC_API_KEY/d' /opt/agent-lab/config/.env

# 4. Restart Jarvis
cd /opt/agent-lab/services/jarvis
docker-compose restart
```

## Cost

SSM Parameter Store standard parameters are **free**:
- First 10,000 parameters: Free
- API calls: Free for standard parameters

No additional cost for using SSM!
