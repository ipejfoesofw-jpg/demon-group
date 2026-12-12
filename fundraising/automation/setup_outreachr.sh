#!/usr/bin/env bash
# Outreachr Setup Script for TrustGuard AI Fundraising
# This script sets up the Outreachr CRM with our investor data

set -euo pipefail

echo "🚀 Setting up Outreachr CRM for TrustGuard AI Fundraising"
echo "=========================================================="

# Check if we're in the right directory
OUTREACHR_DIR="/home/x/trustguard-ai/fundraising-tools/outreachr"
FUNDRAISING_DIR="/home/x/trustguard-ai/fundraising"

if [[ ! -d "$OUTREACHR_DIR" ]]; then
    echo "❌ Outreachr not found at $OUTREACHR_DIR"
    exit 1
fi

cd "$OUTREACHR_DIR"

# Check Node.js version (requires >=22.12.0)
NODE_VERSION=$(node --version | sed 's/v//')
REQUIRED_VERSION="22.12.0"

echo "📋 Checking Node.js version..."
echo "   Current: $NODE_VERSION"
echo "   Required: >=$REQUIRED_VERSION"

# Check pnpm
if ! command -v pnpm &> /dev/null; then
    echo "📦 Installing pnpm..."
    npm install -g pnpm@11.18.0
fi

echo "📦 Installing dependencies..."
pnpm install

echo "🔨 Building packages..."
pnpm build:packages

echo "📋 Copying investor CSV for import..."
cp "$FUNDRAISING_DIR/investors/outreachr_investors.csv" "$OUTREACHR_DIR/outreachr_investors.csv"

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Run the desktop app: pnpm dev"
echo "2. Complete founder onboarding (company name, round details)"
echo "3. Import investors: Use the CSV import feature in the UI"
echo "   - File: $OUTREACHR_DIR/outreachr_investors.csv"
echo "4. Set up email connectors (Google/Microsoft) for outreach"
echo "5. Create outreach tasks and track pipeline"
echo ""
echo "📁 Key files:"
echo "   - Investor CSV: $OUTREACHR_DIR/outreachr_investors.csv"
echo "   - Outreachr data dir: ~/.local/share/outreachr (or platform equivalent)"
echo "   - Vault DB: outreachr.sqlite (auto-created on first run)"