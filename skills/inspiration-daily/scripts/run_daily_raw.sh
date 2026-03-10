#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT_DIR"

./venv/bin/python cli.py fetch --source all --days 2
./venv/bin/python cli.py digest --mode raw --hours 24
