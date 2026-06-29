#!/usr/bin/env bash
# Start the local Kokoro TTS server. Creates a venv on first run.
set -e
cd "$(dirname "$0")"
if [ ! -d venv ]; then
  python3 -m venv venv
  ./venv/bin/pip install --upgrade pip
  ./venv/bin/pip install -r requirements.txt
fi
echo "Starting Kokoro TTS server on http://localhost:${KOKORO_PORT:-8081}"
exec ./venv/bin/python server.py
