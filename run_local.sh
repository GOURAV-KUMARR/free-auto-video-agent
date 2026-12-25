#!/bin/bash
set -euo pipefail

echo "Setting up environment..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

source .venv/bin/activate

echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Create data directory if not exists
mkdir -p data

echo "Running Pipeline..."
python3 -m src.main "$@"
