#!/usr/bin/env bash
set -e

CHROME_USER_DATA="${HOME}/.config/chrome-zero-token-debug"
CHROME_PORT=9222

echo "Starting Chrome in debug mode on port ${CHROME_PORT}..."
mkdir -p "${CHROME_USER_DATA}"

/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
  --remote-debugging-port=${CHROME_PORT} \
  --user-data-dir="${CHROME_USER_DATA}" \
  --no-first-run \
  --no-default-browser-check \
  https://claude.ai &

echo "Chrome started. Please login to claude.ai in the opened browser window."
echo "Then run: python -m cli.main auth --provider claude"

