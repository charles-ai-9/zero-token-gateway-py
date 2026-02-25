#!/usr/bin/env bash
set -e

echo "Setting up Zero Token Gateway..."

if ! command -v python3 &>/dev/null; then
  echo "Error: python3 is required"
  exit 1
fi

python3 -m venv .venv
source .venv/bin/activate

pip install -q --upgrade pip
pip install -q -r requirements.txt
playwright install chromium

cp -n .env.example .env 2>/dev/null || true

echo ""
echo "✓ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env and set GATEWAY_TOKEN to a secure value"
echo "  2. Authenticate a provider:"
echo "       source .venv/bin/activate"
echo "       python -m cli.main auth --provider deepseek"
echo "  3. Start the gateway:"
echo "       python -m cli.main start"

