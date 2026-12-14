#!/bin/sh
# Optional scheduled check. Keep DATABASE_URL outside the repository.
set -eu
cd "$(dirname "$0")"
exec .venv/bin/python pipeline.py
