# DEMON GROUP - Quick Reference Card

## Most Used Commands

```bash
# License
demon-group license status          # Check current license
demon-group license activate KEY    # Activate license
demon-group license validate        # Validate with server

# Employees
demon-group employee create engineer -n "Name"
demon-group employee list
demon-group employee org-chart

# Departments
demon-group dept list               # All depts with KPIs
demon-group dept kpi engineering    # View KPI dashboard

# Projects
demon-group project create "Name" --template web-app
demon-group project list

# Verification
demon-group verify create --pr 123
demon-group verify list

# Memory
demon-group memory add "Note" --tags "tag1,tag2"
demon-group memory search "query"

# HR
demon-group hr gaps                 # Skill gap analysis
demon-group hr discover --skills "ts,react"

# Audit
demon-group audit list --limit 20
```

## Role Templates
`ceo, cto, coo, cfo, cmo, cro, ciso, chro, cpo, engineer, designer, pm, qa, devops, security, sales, marketing, hr, legal, finance, ops`

## Project Templates
`web-app, api-service, cli-tool, ml-model, mobile-app, chrome-extension`

## Verification Types
`code-review, security-audit, adversarial-review, architecture-review, performance-review, compliance-review, performance-test, integration-test, acceptance-test`

## License Tiers
| Tier | Monthly | Employees | Best For |
|------|---------|-----------|----------|
| Free | $0 (ads) | 5 | Trial/Personal |
| Starter | $29 | 10 | Small teams |
| Pro | $99 | 50 | Growing companies |
| Ultra | $299 | 200 | Scale-ups |
| Max | $999 | Unlimited | Enterprise |

## Environment Variables
```bash
DEMON_GROUP_LICENSE_API=https://license.demon-group.com
DEMON_GROUP_LOG_LEVEL=info
```

## Offline Mode
```bash
demon-group license offline-token   # Get 12hr token before going offline
# Then work normally - auto-uses cached token
```

## File Locations
```
~/.claude/skills/demon-group/           # Skill install
~/.demon-group/license.json            # Local license cache
~/.demon-group/offline-token.enc       # Encrypted offline token
~/.demon-group/employees/              # Employee data
~/.demon-group/departments/            # Department configs
```
