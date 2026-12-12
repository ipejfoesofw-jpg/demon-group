# Fundraising Automation Scripts

This directory contains automation scripts for the TrustGuard AI fundraising pipeline.

## Scripts

### 1. `setup_outreachr.sh`
Sets up the Outreachr CRM with TrustGuard AI investor data.

**Usage:**
```bash
chmod +x setup_outreachr.sh
./setup_outreachr.sh
```

**What it does:**
- Installs pnpm and dependencies
- Builds Outreachr packages
- Copies investor CSV for import
- Prepares the vault database

### 2. `followup_reminders.py`
Generates follow-up reminders based on the outreach cadence from FUNDRAISING_STRATEGY.md.

**Usage:**
```bash
# Find your vault location first (run Outreachr once to create it)
# Typical locations:
#   Linux: ~/.local/share/outreachr/outreachr.sqlite
#   macOS: ~/Library/Application Support/outreachr/outreachr.sqlite
#   Windows: %APPDATA%/outreachr/outreachr.sqlite

python followup_reminders.py --vault ~/.local/share/outreachr/outreachr.sqlite
python followup_reminders.py --vault ~/.local/share/outreachr/outreachr.sqlite --format json --output followups.json
```

**Cadence Rules (from FUNDRAISING_STRATEGY.md):**
- Day 0: Initial outbound
- Day 4-5: Follow-up #1 with one new data point
- Day 10-12: Follow-up #2 with clean close
- >14 days no response: Mark overdue, consider "not_now"

**Output:** Table or JSON with actionable follow-up items.

### 3. `weekly_review.py`
Generates a weekly fundraising pipeline review report.

**Usage:**
```bash
python weekly_review.py --vault ~/.local/share/outreachr/outreachr.sqlite --output ~/fundraising_review_$(date +%Y-%m-%d).md
```

**Report includes:**
- Executive summary with key metrics
- Pipeline breakdown by stage
- Activity summary (emails sent, replies, bounces, reply rate)
- Top 5 opportunities with next actions
- Recommendations based on pipeline health
- Next week focus checklist

### 4. `cron_setup.sh` (Optional)
Sets up cron jobs for automated reminders and weekly reviews.

**Usage:**
```bash
chmod +x cron_setup.sh
./cron_setup.sh
```

## Vault Location

The Outreachr vault (`outreachr.sqlite`) is created on first run of the desktop app.

**Typical locations by platform:**
- **Linux:** `~/.local/share/outreachr/outreachr.sqlite`
- **macOS:** `~/Library/Application Support/outreachr/outreachr.sqlite`
- **Windows:** `%APPDATA%\outreachr\outreachr.sqlite`

To find yours:
```bash
find ~ -name "outreachr.sqlite" 2>/dev/null
```

## Integration with Outreachr

These scripts read directly from the Outreachr SQLite vault. They don't modify data — only generate reports and reminders.

To use with Outreachr:
1. Run `setup_outreachr.sh` to prepare the CRM
2. Launch Outreachr: `cd /home/x/trustguard-ai/fundraising-tools/outreachr && pnpm dev`
3. Complete onboarding (founder profile, round details)
4. Import investors via CSV (File: `/home/x/trustguard-ai/fundraising/investors/outreachr_investors.csv`)
5. Add contacts, set pipeline stages, log outreach
6. Run automation scripts against the vault

## Scheduling (Cron)

Add to crontab for automated runs:
```bash
# Daily follow-up check (9 AM)
0 9 * * * /home/x/trustguard-ai/fundraising/automation/followup_reminders.py --vault ~/.local/share/outreachr/outreachr.sqlite >> ~/fundraising_followups_$(date +\%Y-\%m-\%d).log 2>&1

# Weekly review (Monday 9 AM)
0 9 * * 1 /home/x/trustguard-ai/fundraising/automation/weekly_review.py --vault ~/.local/share/outreachr/outreachr.sqlite --output ~/fundraising_review_$(date +\%Y-\%m-\%d).md
```

## Dependencies

- Python 3.8+
- sqlite3 (standard library)
- argparse, json, datetime, pathlib, typing (standard library)

No external packages required.