#!/bin/bash
# Jalankan mcp-stata sebagai HTTP server (tanpa Claude)
# Connect dari VS Code atau tool lain ke http://localhost:8000

source ~/gis-env/bin/activate
export STATA_PATH=/Applications/StataNow

python3 -m mcp_stata --transport streamable-http --host 127.0.0.1 --port 8000
