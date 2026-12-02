<p align="center">
  <img src="assets/banner.svg" alt="Sortmark: Outlook folders to department inboxes to AI tools" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-6366f1?style=for-the-badge" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/MCP-ready-8b5cf6?style=for-the-badge" alt="MCP ready">
  <img src="https://img.shields.io/badge/Windows-classic%20Outlook-0078D4?style=for-the-badge&logo=windows&logoColor=white" alt="Windows, classic Outlook">
</p>

<h3 align="center">Turn the folders you already have in Outlook into department inboxes on a web dashboard,<br>and let AI assistants search and route your mail through MCP.</h3>

<p align="center">
  <a href="#-features">Features</a> ·
  <a href="#-how-it-works">How it works</a> ·
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-use-it-from-ai-tools-mcp">MCP tools</a> ·
  <a href="#-how-routing-works">Routing</a> ·
  <a href="#-configuration">Config</a> ·
  <a href="#-roadmap">Roadmap</a>
</p>

---

<p align="center">
  <img src="assets/dashboard.svg" alt="Sortmark dashboard preview (sample data)" width="90%">
  <br><sub>Dashboard preview with sample data</sub>
</p>

## ✨ Features

| | |
|---|---|
| 📂 **Folders become departments** | Every Outlook mail folder is detected automatically. Nothing to configure by hand. |
| 🧠 **Learns your routing rules** | Keywords and sender domains are learned from mail you have already filed, then used to route new Inbox mail. |
| 🔑 **No Microsoft API, no credentials** | Reads the Outlook app you are already signed in to, using local COM automation. No Azure app, no Graph fees. |
| 🔄 **Reliable sync** | Reads only new mail, notices when an email is moved or deleted, and retries failed pushes to the website automatically. |
| 🤖 **MCP server included** | Seven local tools, plus a hosted server with sign-in and an inbox widget that works inside claude.ai and ChatGPT. |
| 🔒 **Secure dashboard** | Signed-cookie login, rate-limited sign-in, XSS-safe rendering of email text, and a token-protected ingest endpoint. |
| 🔎 **Built for daily triage** | Overview with a 14-day chart, search, filters by how mail was routed, bulk routing, and keyboard shortcuts (`/` search, `j` `k` move, `Esc` clear). Manual routes are never overwritten by automatic ones. |

## 🧩 How it works

<p align="center">
  <img src="assets/flow.svg" alt="Architecture: Outlook, bridge agent, routing engine, website, local and hosted MCP servers, AI assistants" width="100%">
</p>

1. **Bridge agent** reads Outlook locally through COM and walks every mail folder (Inbox subfolders and root-level folders).
2. **Routing engine** treats each folder as a department. Emails inside a folder belong to it. Emails still in the Inbox are scored against rules learned from your filed mail, and stay under *Inbox* if nothing matches well enough.
3. **Website** receives new and changed emails over HTTPS and shows one view per department.
4. **MCP servers** let AI assistants use it. The local one reads Outlook on your PC. The hosted one, with OAuth sign-in and an inbox widget inside the chat, reads only the website's database.

## 🚀 Quick start

> **Requirements:** Windows, **classic** Outlook (the "new Outlook" has no COM interface), open and signed in, and Python 3.10 or newer.

Try everything on one PC:

```powershell
git clone https://github.com/rahilubare/sortmark.git
cd sortmark
.\run-local.bat
```

Then open **http://localhost:8000** and sign in with `admin` / `test123` (local testing only, change it before sharing).

`run-local.bat` creates a virtual environment, installs the dependencies, starts the sync agent in a second window, and runs the dashboard. The first sync reads every folder and can take a minute.

<details>
<summary><b>Troubleshooting</b></summary>

- **"only one usage of each socket address"**: port 8000 is already in use, usually by an old dashboard window. Close it, or find it with `netstat -ano | findstr :8000` and stop it with `taskkill /PID <pid> /F`.
- **"Fatal error in launcher: Unable to create process"**: a virtual environment was copied or the folder was renamed. Close the terminal (a stale `(.venv)` may still be active), delete the `.venv` folder, and run `.\run-local.bat` again. The scripts now rebuild a broken environment automatically.
- **`Outlook.Application` / `pywintypes` errors**: Outlook is not running, or you are using the new Outlook.
- **A security prompt appears**: allow access. If your IT policy blocks programmatic access to Outlook, the sync window shows the error.
- **A folder should not be a department**: set `EXCLUDE_FOLDERS="Folder A,Folder B"`.

</details>

### Run it on two machines

Keep Outlook on the Windows PC and host the website anywhere you like.

**Windows PC** (reads Outlook, pushes to your site): edit `WEBSITE_URL` and `INGEST_TOKEN` in `run-windows.bat`, then run it.

**Website server** (Linux or any host with Python): edit `INGEST_TOKEN` (same value), `DASHBOARD_USER` and `DASHBOARD_PASS` in `run-website.sh`, then run:

```bash
./run-website.sh
```

Put HTTPS in front of the website (for example a reverse proxy). The Windows PC only makes outgoing requests, so it never needs to be reachable from the internet.

## 🤖 Use it from AI tools (MCP)

Add the server to **Claude Desktop** (`%APPDATA%\Claude\claude_desktop_config.json`). Use the virtual environment's Python so the dependencies are found:

```json
{
  "mcpServers": {
    "sortmark": {
      "command": "C:\\path\\to\\sortmark\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\sortmark\\mcp_server.py"],
      "env": { "WEBSITE_URL": "https://mail.example.com", "INGEST_TOKEN": "change-me" }
    }
  }
}
```

For **Claude Code**: `claude mcp add sortmark -- C:\path\to\sortmark\.venv\Scripts\python.exe C:\path\to\sortmark\mcp_server.py`

Other MCP clients (Cursor, VS Code and similar) accept the same command and arguments in their MCP settings.

| Tool | What it does |
|---|---|
| `outlook_sync_inbox` | Sync every Outlook folder (newest N per folder) and route new Inbox mail |
| `outlook_list_departments` | List the departments (your Outlook folders plus *Inbox*) |
| `outlook_list_emails` | List or search emails, filter by department, paginated |
| `outlook_route_email` | Reroute one email. It is also tagged in Outlook with a category |
| `outlook_discover_folders` | Show which Outlook folders were detected |
| `outlook_learn_rules` | Re-learn keywords and sender domains from your folders |
| `outlook_show_rules` | Show the active routing rules |

Try asking: *"Sync my mailbox and show me what is new in Crew"* or *"Move the invoice from Northwind to Finance."*

> ⚠️ `mcp_server.py` is for **local** MCP clients only. Do not expose it to the internet: it has no authentication and can read your mailbox. For web clients use the hosted server below.

## ☁️ Hosted MCP server (claude.ai, ChatGPT, Claude Code, Cursor)

`mcp_remote.py` runs next to the website and reads the website's database, so Outlook stays private on your PC and never accepts incoming connections.

1. Edit the values in `run-mcp.sh` (Linux) or `run-mcp.bat` (Windows), run it, and put it behind HTTPS on its own address, for example `https://mcp.example.com`.
2. Connect a client:
   - **claude.ai / ChatGPT:** add a custom connector with the URL `https://mcp.example.com/mcp`. A Sortmark sign-in page opens; sign in with your dashboard login and choose *Allow access*. Menu names change, so follow each app's current instructions for custom MCP connectors.
   - **Claude Code:** `claude mcp add --transport http sortmark https://mcp.example.com/mcp --header "Authorization: Bearer <MCP_STATIC_TOKEN>"`
   - **Cursor:** `{"mcpServers": {"sortmark": {"url": "https://mcp.example.com/mcp", "headers": {"Authorization": "Bearer <MCP_STATIC_TOKEN>"}}}}`

| Tool | What it does |
|---|---|
| `list_departments` | Departments with the number of emails in each |
| `search_emails` | Search by department and words, newest first, short previews only |
| `route_email` | Move one email to a department |
| `show_inbox` | Opens an **interactive inbox board inside the chat** (MCP app widget) where you can route emails with a dropdown |

**Security:** OAuth 2.1 with PKCE and dynamic client registration. Tokens are stored hashed and expire (1 hour, refresh up to 30 days). Two permissions: `mail:read` and `mail:route`. Each connection is limited to 60 calls a minute, reroutes are recorded in an `audit` table, and there are no delete or send tools. The static token is for private use by you, not for sharing.

## 🎯 How routing works

1. **Departments** are your Outlook folders. Names are cleaned (`__Crew` becomes *Crew*), and system folders such as Sent, Deleted, Junk and sync-issue folders are skipped. Folders with the same name get their parent in brackets, for example *Archive (Inbox)*.
2. **Learning.** For each folder the most recent mail is analysed. Subject words that are common in one folder but rare in the others become that folder's keywords. A sender domain is kept when it appears often and mostly in that folder. Free mail domains such as gmail.com are ignored.
3. **Scoring** of an Inbox email, using subject, preview and sender name:

| Signal | Points |
|---|---|
| A word from the folder's own name | 3 each |
| Sender domain that belongs to the folder | 3 |
| Keyword from `custom_rules.json` | 2 each |
| Learned subject word | 1 each |

The best-scoring department wins if it reaches `MIN_SCORE` (default 2). Otherwise the email stays in *Inbox*. Rules are relearned every 24 hours, and a manual reroute always wins.

Optional `custom_rules.json` for extra hints:

```json
{ "Crew": { "keywords": ["roster", "sign on"], "domains": ["agency.example.com"] } }
```

## ⚙️ Configuration

| Variable | Default | Purpose |
|---|---|---|
| `WEBSITE_URL` | empty | Where the bridge pushes mail. Empty means local only |
| `INGEST_TOKEN` | empty | Shared secret between the bridge and the website |
| `DASHBOARD_USER` / `DASHBOARD_PASS` | `admin` / none | Dashboard login. The password must be set |
| `SESSION_SECRET` | random per start | Keeps logins valid across restarts |
| `SYNC_PER_FOLDER` | `200` | Newest emails read per folder (max 500) |
| `SYNC_SECONDS` | `60` | Seconds between syncs |
| `LEARN_HOURS` | `24` | Hours between relearning rules |
| `MIN_SCORE` | `2` | Score needed to leave *Inbox* |
| `EXCLUDE_FOLDERS` | empty | Folders to ignore, comma separated |
| `INCLUDE_FOLDERS` | empty | System folders to include, for example `Sent Items` |
| `DB_PATH` | `mail.db` | SQLite file |
| `MCP_PUBLIC_URL` | `http://localhost:8001` | Public HTTPS address of the hosted MCP server |
| `MCP_STATIC_TOKEN` | empty | Optional bearer token for Claude Code and Cursor |
| `PORT` | `8001` | Port of the hosted MCP server |

## 🗂️ Project structure

```
sortmark/
├── core.py            # Outlook reader, folder discovery, learning, routing, sync, push
├── mcp_server.py      # MCP tools for local clients (stdio)
├── mcp_remote.py      # hosted MCP server: OAuth, tools, in-chat widget
├── widgets/           # the inbox widget shown inside AI chats
├── agent.py           # background sync loop
├── web.py             # FastAPI site: login, dashboard API, ingest endpoint
├── pages.py           # login page and dashboard UI
├── assets/            # README graphics
├── run-local.bat      # one-PC test
├── run-windows.bat    # bridge for a remote site
└── run-website.sh     # website server
```

## 🔒 Security and privacy

- Dashboard sessions use HMAC-signed, HttpOnly, SameSite cookies. Sign-in is rate limited (5 failed attempts per 5 minutes per address).
- Email text is untrusted and is always inserted as plain text, never as HTML.
- The ingest endpoint needs a bearer token and compares it in constant time. API docs are disabled.
- Your database and learned rules contain real email data and are listed in `.gitignore`. **Never commit `mail.db` or `learned_rules.json`.**
- Anything an MCP tool returns is sent to your AI provider. Check your organisation's policy before connecting a work mailbox.
- Emails can contain instructions aimed at AI assistants (prompt injection). The tools here only list and route mail, and cannot delete or send.

## ⚠️ Limitations

- Classic Outlook for Windows only, and Outlook must be running while syncing.
- Reads the default mailbox only, not shared mailboxes or extra data files.
- Previews are the first 300 characters. Attachments are not shown.
- Rerouting on the website does not change Outlook. Rerouting through the MCP tool tags the email in Outlook.
- The dashboard has one shared login, not per-user accounts.

## 🛣️ Roadmap

- [x] Automatic folder discovery and rule learning
- [x] Incremental sync with move and delete detection, and retrying pushes
- [x] Dashboard with login, search and manual routing
- [x] MCP server with seven tools
- [x] Hosted MCP server with OAuth sign-in and an in-chat inbox widget
- [ ] Two-way routing: tag or move the email in Outlook from the website
- [ ] Learn from manual corrections
- [ ] Faster sync using Outlook new-mail events
- [ ] Demo mode with sample data, tests, CI and a Docker setup
- [ ] Optional Microsoft Graph or IMAP source

## 🤝 Contributing

Issues and pull requests are welcome. If you report a bug, include the sync window output and your Outlook version, and remove any real email content first.

## 📄 License

MIT. See [LICENSE](LICENSE).

---

<p align="center">Built by <a href="https://github.com/rahilubare"><b>Rahil Ubare</b></a> · If this saves you time, a ⭐ helps others find it.</p>