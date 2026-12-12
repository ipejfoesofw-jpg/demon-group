# DEMON GROUP - How to Use Guide

## Overview

DEMON GROUP is a commercial AI company operating system that runs as a universal skill for **Claude Code** and **OpenAI Codex**. It provides executive management, HR/auto-recruitment, named AI employees, 13 departments with KPIs, mandatory verification chains, project management, company memory, RBAC, and server-controlled licensing.

## Quick Start

### 1. Install the Skill (Claude Code)

```bash
# One-command install
curl -fsSL https://raw.githubusercontent.com/demon-group/skill/main/install.sh | bash

# Or manual install
git clone https://github.com/demon-group/skill.git ~/.claude/skills/demon-group
cd ~/.claude/skills/demon-group && npm install && npm run build
```

### 2. Install the Skill (OpenAI Codex)

```bash
# Codex tool registry
codex tool add demon-group --from github:demon-group/skill
```

### 3. Get a License

**Free Tier (12-hour access via rewarded ads):**
```bash
demon-group license free
```

**Paid Tiers (Starter/Pro/Ultra/Max):**
- Purchase at https://demon-group.com/pricing
- Or use license key: `demon-group license activate dg_xxxxxxxxxxxxxxxxxxxxxxxx`
- Monthly subscriptions via Stripe/Paddle

## License Plans

| Feature | Free | Starter ($29/mo) | Pro ($99/mo) | Ultra ($299/mo) | Max ($999/mo) |
|---------|------|------------------|--------------|-----------------|---------------|
| Employees | 5 | 10 | 50 | 200 | Unlimited |
| Projects | 1 | 5 | 25 | 100 | Unlimited |
| Departments | 3 | 5 | 10 | 20 | Unlimited |
| Verification | Code Review | + Security | + Adversarial | All Types | All Types |
| HR Recruitment | ❌ | ✅ | ✅ | ✅ | ✅ |
| Auto-hire | ❌ | ❌ | ✅ | ✅ | ✅ |
| GitHub Discovery | ❌ | ❌ | ✅ | ✅ | ✅ |
| API Access | ❌ | ✅ | ✅ | ✅ | ✅ |
| Custom Roles | ❌ | ❌ | ✅ | ✅ | ✅ |
| SSO | ❌ | ❌ | ❌ | ✅ | ✅ |
| On-premise | ❌ | ❌ | ❌ | ❌ | ✅ |

## Core Commands (Claude Code)

### License Management
```bash
# Check current license status
demon-group license status

# Activate a license key
demon-group license activate dg_abc123...

# Validate with server
demon-group license validate

# View entitlements
demon-group license entitlements

# Deactivate current device
demon-group license deactivate

# Get offline token (12hr grace)
demon-group license offline-token
```

### Employee Management
```bash
# Create from role template
demon-group employee create engineer -n "Jane Smith"

# List all employees
demon-group employee list

# Show specific employee
demon-group employee show <employee-id>

# Update employee
demon-group employee update <id> --skills "python,ml,aws"

# Fire/remove employee
demon-group employee remove <id>

# View org chart
demon-group employee org-chart
```

**Role Templates:** ceo, cto, coo, cfo, cmo, cro, ciso, chro, cpo, engineer, designer, pm, qa, devops, security, sales, marketing, hr, legal, finance, ops

### Department Management
```bash
# List departments with KPIs
demon-group dept list

# Show department details
demon-group dept show engineering

# View KPI dashboard
demon-group dept kpi engineering

# Assign employee to department
demon-group dept assign engineering <employee-id>

# Set department budget
demon-group dept budget engineering --set 50000
```

### Project Management
```bash
# Create project from template
demon-group project create "My App" --template web-app

# List projects
demon-group project list

# Show project details
demon-group project show <project-id>

# Available templates: web-app, api-service, cli-tool, ml-model, mobile-app, chrome-extension
```

### Verification Chain (Mandatory)
```bash
# Create verification chain for PR
demon-group verify create --pr 123 --types "code-review,security-audit"

# List pending verifications
demon-group verify list

# Assign reviewer
demon-group verify assign <verification-id> <employee-id>

# Complete verification
demon-group verify complete <id> --approve --notes "LGTM"
```

### Company Memory
```bash
# Store memory entry
demon-group memory add "Architecture decision: Use PostgreSQL for licensing" --tags "architecture,db" --access department

# Search memory
demon-group memory search "PostgreSQL"

# List memories
demon-group memory list --tag architecture

# Link memories
demon-group memory link <id1> <id2> --type "related"
```

### HR & Recruitment
```bash
# Analyze skill gaps
demon-group hr gaps

# Discover GitHub candidates
demon-group hr discover --skills "typescript,react" --min-stars 100

# Auto-hire candidate
demon-group hr hire <candidate-id> --role engineer

# View workforce analytics
demon-group hr analytics
```

### Permissions (RBAC)
```bash
# List roles
demon-group perm roles

# Assign role to employee
demon-group perm assign <employee-id> --role engineering-lead

# Create custom role (Pro+)
demon-group perm create-role "tech-lead" --permissions "project:write,dept:read"

# Check permission
demon-group perm check <employee-id> project:write
```

### Audit Logging
```bash
# View recent audit events
demon-group audit list --limit 50

# Filter by type
demon-group audit list --type license_validation

# Export audit log
demon-group audit export --format csv --since 2024-01-01
```

### Configuration
```bash
# View current config
demon-group config show

# Set license server URL
demon-group config set licenseServerUrl https://license.demon-group.com

# Set log level
demon-group config set logLevel debug
```

## Running the Licensing Backend (Self-Hosted)

### Development
```bash
cd backend
npm install
npm run dev  # Runs on localhost:3000 with SQLite
```

### Production (Docker)
```bash
docker run -d \
  -p 3000:3000 \
  -e SIGNING_SECRET="your-secret" \
  -e DATABASE_URL="postgresql://user:pass@db:5432/licensing" \
  -e STRIPE_WEBHOOK_SECRET="whsec_xxx" \
  -e PADDLE_WEBHOOK_SECRET="pdl_xxx" \
  -v ./data:/app/.demon-group \
  demon-group/licensing-server
```

### Environment Variables
```bash
PORT=3000
HOST=0.0.0.0
DB_TYPE=postgres
DATABASE_URL=postgresql://...
SIGNING_SECRET=your-256-bit-secret
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_WEBHOOK_ENDPOINT=/webhooks/stripe
PADDLE_WEBHOOK_SECRET=pdl_...
PADDLE_WEBHOOK_ENDPOINT=/webhooks/paddle
CORS_ORIGIN=https://app.demon-group.com,https://dashboard.demon-group.com
LOG_LEVEL=info
```

## API Reference

### Validate License
```bash
curl -X POST https://license.demon-group.com/api/v1/license/validate \
  -H "Content-Type: application/json" \
  -d '{"licenseKey":"dg_xxx","deviceId":"device_123"}'
```

### Activate Device
```bash
curl -X POST https://license.demon-group.com/api/v1/device/activate \
  -H "Content-Type: application/json" \
  -d '{"licenseKey":"dg_xxx","deviceId":"device_123"}'
```

### Get Entitlements
```bash
curl -X POST https://license.demon-group.com/api/v1/license/entitlements \
  -H "Content-Type: application/json" \
  -d '{"licenseKey":"dg_xxx"}'
```

### Admin: Create License
```bash
curl -X POST https://license.demon-group.com/api/v1/admin/license \
  -H "Content-Type: application/json" \
  -d '{"plan":"pro","customerId":"cust_1","customerEmail":"user@example.com","customerName":"User"}'
```

## Offline Usage

Licenses support 12-hour offline grace period:

1. Device activates online → receives offline token
2. Token cached locally (encrypted)
3. Can validate offline for 12 hours
4. Must reconnect before token expires

```bash
# Get offline token (run before going offline)
demon-group license offline-token

# Validate offline (automatic when no connection)
demon-group license validate --offline
```

## Troubleshooting

### "License key not found"
- Verify key format: `dg_[32 alphanumeric chars]`
- Check key exists in backend admin

### "Device limit exceeded"
- Max 1 device per license (enforced)
- Deactivate old device: `demon-group license deactivate`
- Or contact support for multi-device (Ultra/Max)

### "Offline token expired"
- Reconnect to internet
- Run `demon-group license validate` to refresh

### "Failed to fetch entitlements"
- Check `DEMON_GROUP_LICENSE_API` env var
- Verify server is running: `curl https://license.demon-group.com/health`
- Check network/firewall

## Support

- **Documentation:** https://docs.demon-group.com
- **Email:** support@demon-group.com
- **Discord:** https://discord.gg/demon-group
- **Status:** https://status.demon-group.com

## License

Proprietary - DEMON GROUP Inc. All rights reserved.
