# DEMON GROUP - Private Distribution Guide

## Keep Repository Private ✅

Your repo at `https://github.com/ipejfoesofw-jpg/demon-group` stays **PRIVATE**. Only you and invited collaborators can access it.

---

## Option 1: Add as GitHub Collaborator (Recommended for Family/Testers)

### For you (Owner):
1. Go to: `https://github.com/ipejfoesofw-jpg/demon-group/settings/access`
2. Click **"Invite a collaborator"**
3. Enter their GitHub username or email
4. Choose **"Read"** access (they can clone, not push)
5. They accept the invitation via email

### For Mom/Tester:
1. They accept GitHub invitation email
2. They clone the skill:
   ```bash
   git clone https://github.com/ipejfoesofw-jpg/demon-group.git
   cd demon-group/skill
   npm install && npm run build
   ```
3. They get free license from you (see below)

---

## Option 2: Private npm Package (For Customers)

```bash
# In skill directory
npm login --scope=@demon-group --registry=https://npm.pkg.github.com
npm publish --registry=https://npm.pkg.github.com
```

Customers install with:
```bash
npm install @demon-group/skill --registry=https://npm.pkg.github.com
```

---

## Option 3: One-Command Installer (For Customers)

Create `install.sh` that uses a **Personal Access Token** with `repo` scope:

```bash
#!/bin/bash
# install.sh - Private repo installer
# Usage: curl -fsSL https://raw.githubusercontent.com/ipejfoesofw-jpg/demon-group/main/install.sh | GH_TOKEN=xxx bash

REPO="ipejfoesofw-jpg/demon-group"
BRANCH="main"

if [ -z "$GH_TOKEN" ]; then
  echo "Error: GH_TOKEN required (Personal Access Token with repo scope)"
  exit 1
fi

git clone -b "$BRANCH" "https://$GH_TOKEN@github.com/$REPO.git" ~/.demon-group-temp
cd ~/.demon-group-temp/skill
npm install && npm run build
mkdir -p ~/.claude/skills
cp -r . ~/.claude/skills/demon-group
rm -rf ~/.demon-group-temp
echo "✅ DEMON GROUP skill installed to ~/.claude/skills/demon-group"
```

**Security:** Never commit tokens. Users provide their own PAT at runtime.

---

## Giving Free Access to Mom/Tester

### 1. Start Your Servers
```bash
# Terminal 1 - Licensing Backend
cd backend && npm run dev

# Terminal 2 - Owner Dashboard
cd owner-dashboard && npm run dev
```

### 2. Open Dashboard & Grant Access
1. Open `http://localhost:3001`
2. Login: `owner` / `demo123` (change in production!)
3. Click **"Free Access"** tab → **"Grant Free Access"**
4. Fill in:
   - **Email:** `mom@example.com`
   - **Name:** `Mom`
   - **Reason:** `family`
   - **Duration:** `12` hours
5. Click **"Grant Access"**
6. Copy the **License Key** (format: `dg_xxxxxxxxxxxxxxxxxxxxxxxx`)

### 3. Send to Mom
```
Hey Mom! Here's your DEMON GROUP access:

License Key: dg_abc123xyz...
Expires: 12 hours from now

To use it:
1. Install the skill (see below)
2. Run: demon-group license activate dg_abc123xyz...
3. That's it! You have 12 hours of full access.
```

---

## Mom's Installation Steps (Easiest)

### If she has GitHub access (Option 1):
```bash
# One-time setup
git clone https://github.com/ipejfoesofw-jpg/demon-group.git
cd demon-group/skill
npm install && npm run build

# Activate license
node dist/claude-code/main.js license activate dg_abc123xyz...
```

### If NO GitHub access - Send her the built skill:
```bash
# On YOUR machine - package the built skill
cd skill
npm run build
tar -czf demon-group-skill.tar.gz dist/ package.json manifest.json config/ lib/ claude-code/ codex/

# Send the .tar.gz file via email, Signal, etc.
```

### Mom extracts and uses:
```bash
# On HER machine
tar -xzf demon-group-skill.tar.gz
cd demon-group-skill
npm install --production  # Only production deps

# Activate license
node dist/claude-code/main.js license activate dg_abc123xyz...

# Use with Claude Code
# The skill auto-loads from ~/.claude/skills/demon-group
```

---

## For Codex Users

Same license key works:
```bash
# Install Codex tool
codex tool add demon-group --from github:ipejfoesofw-jpg/demon-group#main

# Or if using packaged version
codex tool add demon-group --from ./demon-group-skill

# Activate
demon-group license activate dg_abc123xyz...
```

---

## Production Checklist

Before real customers:
- [ ] Change default admin password (`owner` / `demo123`)
- [ ] Set `ADMIN_SESSION_SECRET` env var (32+ chars)
- [ ] Set `SIGNING_SECRET` for licensing backend (32+ chars)
- [ ] Configure `STRIPE_WEBHOOK_SECRET` / `PADDLE_WEBHOOK_SECRET`
- [ ] Use PostgreSQL (`DATABASE_URL`) instead of SQLite
- [ ] Set `CORS_ORIGIN` to your dashboard domain
- [ ] Enable HTTPS (reverse proxy with certs)
- [ ] Set up monitoring/alerts

---

## Security Notes

| What | Private? |
|------|----------|
| Source code | ✅ Yes (private repo) |
| License keys | ✅ Only you + recipient |
| Admin dashboard | ✅ Local only (or behind VPN) |
| Customer data | ✅ In your DB only |
| Payment keys | ✅ Env vars only |
| Git history | ✅ No secrets (audited) |

**Never share:**
- GitHub PAT tokens
- `SIGNING_SECRET`
- Stripe/Paddle webhook secrets
- Database files (`.db`, `.sqlite`)
- `node_modules/`, `dist/`

---

## Quick Reference

| Task | Command |
|------|---------|
| Grant free access | Dashboard → Free Access → Grant Free Access |
| List grants | Dashboard → Free Access |
| Revoke access | Dashboard → Free Access → Revoke |
| View stats | Dashboard → Dashboard |
| Manage customers | Dashboard → Customers |
| Create paid license | Dashboard → Licenses → Create License |
