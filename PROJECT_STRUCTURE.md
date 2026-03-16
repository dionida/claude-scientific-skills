# Project Structure

## Overview
`claude-scientific-skills` is a unified repository for scientific skills, Claude Code integrations, and automation tools.

## Root Directory Layout

### Core Directories

#### `/apps/`
- **ai-code-execution**: AI-powered code execution framework

#### `/scientific-skills/`
Large collection of scientific and analytical skills, organized alphabetically:
- Domain: Biology, Chemistry, Finance, Data Science, etc.
- Each skill has:
  - `SKILL.md` — Skill definition with frontmatter
  - `references/` — Reference materials and documentation
  - `scripts/` — Implementation and supporting code
- Notable skills: alphafold-database, primer-design, msds-lookup, hypothesis-generation, etc.

#### `/mcp-servers/`
MCP (Model Context Protocol) server implementations:
- **team-orchestrator**: Task orchestration and team coordination

#### `/claude-telegram-bot/`
Telegram bot integration:
- Bot startup, session management, message handling
- Files: `bot_startup.log`, `sessions.db`

#### `/docs/`
Project documentation:
- `scientific-skills.md` — Overview of available skills
- `examples.md` — Usage examples
- `open-source-sponsors.md` — Sponsorship information

#### `/hooks/`
Git and Claude Code hooks:
- Custom automation on commit/session events

#### `/issues/`
Issue tracking and documentation:
- `asana-desktop-vs-mcp.md` — Asana integration notes
- `local-env-portability.md` — Environment setup

### Configuration Files

- **CLAUDE.md** — Project-specific Claude Code instructions
- **README.md** — Main project documentation
- **LICENSE.md** — MIT License
- **install.sh** — Bootstrap/installation script
- **.gitattributes** — Git LFS configuration
- **.gitignore** — Git ignore rules
- **.github/workflows/** — CI/CD pipelines

### Build Artifacts

- `/output/` — Generated outputs (build, tests, etc.)

### Hidden Directories

- `/.claude/` — Claude Code local configuration
  - `.claude/skills/` — Local skill definitions
- `/.claude-plugin/` — Claude plugin metadata
- `/.vscode/` — VS Code settings
- `/.git/` — Git repository data

## Key Files

- **asana_complete.py** — Asana task automation script
- **console.log(t.gid** — Debug/log file (cleanup candidate)

## Development Workflow

1. **Skills Development**: Add new science/data skills under `/scientific-skills/{skill-name}/`
2. **MCP Servers**: Extend protocol servers in `/mcp-servers/`
3. **Telegram Integration**: Update bot logic in `/claude-telegram-bot/`
4. **Documentation**: Update `/docs/` for user-facing docs

## Environment Setup

Run `install.sh` to bootstrap configuration and hooks.
