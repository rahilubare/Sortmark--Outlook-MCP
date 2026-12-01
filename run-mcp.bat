@echo off
REM Hosted MCP server on Windows. Run it in the same folder as the dashboard so both share mail.db.
REM Edit the values below first. For a public server use run-mcp.sh on Linux instead.
set MCP_PUBLIC_URL=http://localhost:8001
set DASHBOARD_USER=admin
set DASHBOARD_PASS=test123
set MCP_STATIC_TOKEN=change-me-long-random
set PORT=8001
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
pip install -q -r requirements.txt
python mcp_remote.py
