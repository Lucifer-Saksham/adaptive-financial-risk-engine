#!/bin/zsh
set -e
cd "$(dirname "$0")"
export LOKY_MAX_CPU_COUNT=1
exec .venv/bin/python -m streamlit run afrie/app.py --server.address=127.0.0.1 --server.headless=false --browser.gatherUsageStats=false
