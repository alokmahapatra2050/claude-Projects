#!/bin/bash
set -euo pipefail

# Only run in remote (web) environments
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

# Install Node.js dependencies
if [ -f "package.json" ]; then
  echo "Installing Node.js dependencies..."
  npm install
fi

# Install Python dependencies (pip)
if [ -f "requirements.txt" ]; then
  echo "Installing Python dependencies (pip)..."
  pip install -r requirements.txt
fi

# Install Python dependencies (Poetry)
if [ -f "pyproject.toml" ] && command -v poetry &>/dev/null; then
  echo "Installing Python dependencies (poetry)..."
  poetry install --no-interaction
fi

# Install Ruby dependencies
if [ -f "Gemfile" ]; then
  echo "Installing Ruby dependencies..."
  bundle install
fi

# Install Go dependencies
if [ -f "go.mod" ]; then
  echo "Downloading Go dependencies..."
  go mod download
fi

echo "Session start hook complete."
