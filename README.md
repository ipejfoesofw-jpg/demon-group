# DEMON GROUP

> Proprietary commercial AI company operating system and universal Claude Code / Codex skill.

## Overview

DEMON GROUP is a complete AI company framework that runs inside **Claude Code** and **OpenAI Codex**. Customers purchase monthly subscriptions or earn 12-hour free access through rewarded advertisements, then connect DEMON GROUP to their preferred AI coding assistant to operate their own independent AI companies with:

- **Executive management**: CEO, COO, CTO, CFO
- **HR & automatic recruitment**: Named AI employees with stable identities, skills, and work history
- **Department management**: Engineering, Product, Marketing, Sales, Operations, Finance, Legal, Security
- **Independent Verification Department**: Mandatory adversarial review of all completed work
- **Project Management Office**: Multi-project coordination with real tracking
- **Company memory**: Persistent organizational knowledge across sessions
- **Permission management**: Role-based access control for every employee
- **Independent customer projects**: Isolated workspaces per client engagement

## License Plans

| Plan | Payment | Duration | Device Limit |
|------|---------|----------|--------------|
| **Starter** | Monthly subscription | 1 month | 1 active device |
| **Pro** | Monthly subscription | 1 month | 1 active device |
| **Ultra** | Monthly subscription | 1 month | 1 active device |
| **Max** | Monthly subscription | 1 month | 1 active device |
| **Free** | Rewarded advertisement | 12 hours | 1 active device |

All paid plans feature configurable limits for: employees, departments, projects, agent usage, HR capabilities, verification capabilities, integrations, and usage quotas.

## Architecture

```
demon-group/
├── skill/              # Universal Claude Code & Codex skill entrypoint
├── platforms/          # Platform-specific adapters (Claude Code, Codex)
├── licensing/          # License creation, validation, activation, revocation
├── backend/            # Server-controlled licensing & entitlement API
├── customer-portal/    # Customer-facing dashboard (license, billing, ads)
├── owner-dashboard/    # Private admin dashboard (customers, analytics, config)
├── installers/         # One-command installers per platform
├── docs/               # Documentation (HOW_TO_USE.md, QUICK_REFERENCE.md)
├── tests/              # Test suites
├── scripts/            # Operational scripts
├── .gitignore
├── README.md
└── CHANGELOG.md
```

## Quick Start

See **[HOW_TO_USE.md](docs/HOW_TO_USE.md)** for complete usage guide, or **[QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md)** for a command cheat sheet.

```bash
# Install skill (Claude Code)
curl -fsSL https://raw.githubusercontent.com/demon-group/skill/main/install.sh | bash

# Get free 12-hour license
demon-group license free

# Or activate paid license
demon-group license activate dg_xxxxxxxxxxxxxxxxxxxxxxxx
```

## Security

- **Zero secrets in repository**: All signing keys, payment credentials, and admin secrets remain server-side
- **Server-protected functionality**: Valuable proprietary logic runs on the licensing backend, not in distributed skill files
- **One-device enforcement**: Hardware-bound license activation with secure device transfer flow
- **Audit trail**: Complete license lifecycle logging (creation, activation, validation, revocation, renewal)

## Installation

```bash
# One-command install (after license purchase)
curl -fsSL https://install.demon-group.com | bash
```

## Development

```bash
# Clone (private repository - requires access)
git clone https://github.com/ipejfoesofw-jpg/demon-group.git
cd demon-group

# Run tests
make test

# Build installers
make build-installers
```

## License

**Proprietary — All rights reserved.** DEMON GROUP is a commercial product owned by the repository owner. Unauthorized copying, distribution, or reverse engineering is prohibited.

## Support

- **Customer portal**: https://portal.demon-group.com
- **Owner dashboard**: https://admin.demon-group.com (authorized access only)
- **Documentation**: See `/docs` directory