# SyntheticMemory

> AI that remembers everything — Your personal knowledge graph for life and work.

[![GitHub stars](https://img.shields.io/github/stars/yourname/syntheticmemory?style=social)](https://github.com/yourname/syntheticmemory)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Privacy: Local-First](https://img.shields.io/badge/Privacy-Local%20First-green)](https://github.com/yourname/syntheticmemory)

SyntheticMemory is a personal memory layer that watches everything you do, builds a knowledge graph of your interests, projects, and relationships, and surfaces relevant context exactly when you need it.

## 🎯 The Problem

- **SuperMemory** (18k stars): Stores vectors. Not your life story.
- **ChatGPT**: Forgets everything between sessions.
- **You**: Remember fixing a bug 3 months ago, but not the solution.
- **Your AI assistant**: Starts fresh every time. No continuity.

SyntheticMemory is **Project NOMAD** meets **SuperMemory** — offline, self-contained, and deeply personal.

## 🚀 Quick Start

```bash
# Install
pip install syntheticmemory

# Initialize (creates local encrypted database)
synmem init

# Start watching (filesystem + browser)
synmem watch --start

# Query your memory
synmem recall "What was I working on last Tuesday?"

# Get context for current task
synmem context --preload "auth bug"
```

## 🧠 How It Works

```
┌─────────────────────────────────────────────────────────────┐
│                     YOUR DIGITAL LIFE                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│   Code      Browser    Documents   Conversations            │
│     │           │           │            │                  │
│     ▼           ▼           ▼            ▼                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                 WATCHERS                             │   │
│  │  • File system events    • Browser history           │   │
│  │  • IDE activity          • Slack/Discord messages    │   │
│  │  • Terminal commands     • Calendar events           │   │
│  └──────────────────────┬──────────────────────────────┘   │
│                         ▼                                    │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           KNOWLEDGE GRAPH ENGINE                     │   │
│  │                                                      │   │
│  │   Entities: People, Projects, Files, Ideas           │   │
│  │   Relations: worked_on, mentioned_in, fixed,         │   │
│  │              depends_on, similar_to                  │   │
│  │   Temporal: When things happened, in what order      │   │
│  │                                                      │   │
│  └──────────────────────┬──────────────────────────────┘   │
│                         ▼                                    │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              CONTEXT SURFACING                       │   │
│  │                                                      │   │
│  │   You: "Fix the auth bug"                            │   │
│  │   AI:  "You worked on OAuth2 issues in Slack        │   │
│  │         last Thursday. Here's that thread.           │   │
│  │         Also, you fixed a similar bug in            │   │
│  │         auth/middleware.py 3 months ago."            │   │
│  │                                                      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 📖 Usage

### Initialize

```bash
# Create encrypted local database
synmem init --location ~/.synmem

# Configure what to watch
synmem config --watch-code --watch-browser --watch-terminal
```

### Watch & Index

```bash
# Start watching (runs in background)
synmem daemon start

# Index specific directories
synmem index ~/Projects ~/Documents

# Import browser history
synmem import browser --chrome --firefox
```

### Recall & Query

```bash
# Natural language queries
synmem recall "What did I discuss with Sarah about the API?"
synmem recall "Show me my recent Python projects"
synmem recall "When did I last work on authentication?"

# Time-based queries
synmem recall "What was I doing last Tuesday afternoon?"
synmem recall "Show me everything from March"

# Context-aware
synmem context --for "database migration"
```

### MCP Server (Claude Code Integration)

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "syntheticmemory": {
      "command": "synmem",
      "args": ["serve", "--stdio"]
    }
  }
}
```

Then in Claude Code:
```
/recall "What was I working on yesterday?"
/context --preload "auth module"
```

## 🔒 Privacy-First Design

```
┌─────────────────────────────────────────────────────────────┐
│   ☁️  Cloud Memory    vs    💻 SyntheticMemory (Local)      │
├─────────────────────────────────────────────────────────────┤
│   Data on their servers     │   Data on your machine        │
│   Privacy policy changes    │   You own everything          │
│   Subscription required     │   Open source, free forever   │
│   Vendor lock-in            │   Export anytime              │
│   Trained on your data      │   Never leaves your device    │
└─────────────────────────────────────────────────────────────┘
```

- **Local-first**: All data stays on your machine
- **Encrypted**: Database encrypted at rest
- **No cloud**: Optional sync only via end-to-end encryption
- **Exportable**: Your data, your control

## 🏗️ Architecture

### Knowledge Graph Schema

```python
# Entities
class Project:
    name: str
    path: str
    language: str
    created_at: datetime
    last_accessed: datetime

class Person:
    name: str
    email: str
    mentions: List[Conversation]
    related_projects: List[Project]

class File:
    path: str
    project: Project
    content_hash: str
    last_modified: datetime
    related_concepts: List[Concept]

class Concept:
    name: str
    occurrences: int
    related: List[Concept]
    first_seen: datetime
    last_seen: datetime

# Relations
RELATIONS = [
    "worked_on",      # Person -> Project
    "mentioned_in",   # Person -> Conversation
    "depends_on",     # Project -> Project
    "similar_to",     # Concept -> Concept
    "fixed",          # Person -> Bug
    "authored",       # Person -> File
    "references",     # File -> File
]
```

### Watchers

| Source | Data Captured | Privacy |
|--------|---------------|---------|
| **Filesystem** | File changes, project structure | Local only |
| **Browser** | Page titles, bookmarks (not content) | Local only |
| **IDE** | File opens, git commits, errors | Local only |
| **Terminal** | Commands (not outputs), directories | Local only |
| **Slack/Discord** | Channel names, your messages only | Opt-in |

## 🛠️ Installation

```bash
# From PyPI
pip install syntheticmemory

# From source
git clone https://github.com/yourname/syntheticmemory.git
cd syntheticmemory
pip install -e ".[dev]"
```

## 🎯 Examples

### Developer Workflow

```bash
# You're debugging an issue
$ synmem context --for "stripe webhook"
🔍 Loading context...

📅 Last worked on: 3 days ago
💬 Related Slack thread: #payments (Jan 15)
📁 Modified files:
   • payments/webhooks.py
   • config/stripe.py
🐛 Similar issues:
   • webhook-signature-verification (fixed Dec 2025)

Would you like me to:
1. Show the previous fix
2. Load the Slack discussion
3. Display recent webhook logs
```

### Meeting Prep

```bash
# Before a meeting with someone
$ synmem recall "What did I discuss with Alex recently?"

📊 Last interactions:
   • Jan 20: Q1 roadmap discussion (meeting notes)
   • Jan 15: API performance concerns (Slack)
   • Jan 10: Code review on auth PR (GitHub)

🔥 Hot topics:
   • Database migration timeline
   • OAuth2 implementation
   • Team offsite planning
```

### Project Continuity

```bash
# Coming back to a project after vacation
$ synmem recall "What's the status of the migration project?"

📋 Project: database-migration
├─ Started: Dec 15, 2025
├─ Last active: Jan 10, 2026
├─ Status: Phase 2 in progress
├─ Blockers:
│  └─ Need approval for downtime window (email Jan 8)
├─ Next steps:
│  └─ Test migration on staging (assigned to you)
└─ Related docs:
   └─ migration-plan.md (edited Jan 5)
```

## 🏗️ Project Structure

```
syntheticmemory/
├── core/
│   ├── knowledge_graph.py   # Graph database
│   ├── entities.py          # Entity definitions
│   ├── relations.py         # Relation types
│   └── context.py           # Context surfacing
├── watchers/
│   ├── filesystem.py        # File system watcher
│   ├── browser.py           # Browser history
│   ├── ide.py               # IDE integration
│   └── terminal.py          # Terminal watcher
├── integrations/
│   ├── mcp_server.py        # Claude Code integration
│   ├── vscode.py            # VS Code extension
│   └── slack.py             # Slack integration
├── cli.py                   # Command-line interface
└── daemon.py                # Background service
```

## 🎯 Roadmap

- [x] Core knowledge graph engine
- [x] Filesystem watcher
- [ ] Browser history import
- [ ] IDE extensions (VS Code, JetBrains)
- [ ] MCP server for Claude Code
- [ ] Semantic search
- [ ] Timeline visualization
- [ ] Mobile companion app
- [ ] End-to-end encrypted sync
- [ ] AI-assisted memory curation

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📜 License

MIT License - see [LICENSE](LICENSE) file.

---

**Built for humans who forget things. Powered by AI that doesn't.**

*If SyntheticMemory helps you remember, give us a ⭐ and tell your fellow developers!*
