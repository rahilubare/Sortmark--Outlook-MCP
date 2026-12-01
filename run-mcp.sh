#!/usr/bin/env bash
# Hosted MCP server for ChatGPT, claude.ai, Claude Code and Cursor. Run it in the same folder as the website. Edit first.
export MCP_PUBLIC_URL=https://mcp.example.com      # public HTTPS address of THIS server
export DASHBOARD_USER=admin DASHBOARD_PASS=change-me  # the sign-in shown when an AI app connects
export MCP_STATIC_TOKEN=change-me-long-random       # optional: Authorization: Bearer <token> for Claude Code / Cursor
export PORT=8001
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
python mcp_remote.py
