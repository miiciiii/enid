# ENID

**E**nvironment **N**avigator & **I**ntegrated **D**evelopment

A Python CLI tool for organizing your development workspace with a structured folder hierarchy and project management commands.

## Overview

ENID helps developers maintain a clean, organized filesystem by creating a standardized folder structure and providing commands to manage clients, projects, and experimental code. It enforces best practices for project organization and makes it easy to archive completed work.

## Features

- **Structured Folder Hierarchy** - Automatically creates and manages organized directories
- **Client Management** - Create and track client-specific projects
- **Project Lifecycle** - Manage active, archived, and legacy projects
- **Playground Mode** - Dedicated space for experimental and learning projects
- **Archive System** - Easy archiving of completed projects
- **Interactive Prompts** - Safe operations with confirmation prompts
- **Quick Navigation** - Jump to any project directory with interactive selection
- **Portable Claude Code Setup** - Carry your settings, skills, hooks and plugins to every device

## Installation

### Set Up a New Device

Install [Git](https://git-scm.com), [Python 3.10+](https://www.python.org) and
[Claude Code](https://claude.com/claude-code), then:

```bash
git clone https://github.com/miiciiii/enid.git
cd enid
pip install -e .
enid init
```

Keep the cloned folder: ENID runs from it, and your Claude setup is saved in it.

`enid init` creates your folders, sets up `enid jump`, and offers to restore the saved Claude setup.

### PowerShell

`enid jump` needs PowerShell to allow local scripts. If `enid init` says it does not, run this once in
PowerShell and then run `enid init` again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Quick Start

### 1. Initialize Your Workspace

```bash
enid init
```

ENID picks the drive like this, and shows it before creating anything:

| You run | Drive used |
|---|---|
| `enid init` from `E:` (any drive except `C:`) | `E:` |
| `enid init` from `C:` | `D:`, or `C:` if there is no `D:` |
| `enid init F:` | `F:` |

Running it again is safe: existing folders are left as they are. It creates:

```
D:/
├── Projects/           # Client-based projects
├── Playground/         # Experimental projects
│   ├── Active/
│   ├── Archive/
│   └── Legacy/
├── Personal/           # Personal files
│   ├── Photos/
│   ├── Videos/
│   ├── Documents/
│   └── Misc/
├── Media/              # Media files
│   ├── Music/
│   ├── Movies/
│   └── Graphics/
├── SystemFiles/        # System-related files
│   ├── Program Files/
│   ├── Drivers/
│   ├── Installers/
│   ├── Backups/
│   └── Configs/
├── Downloads/
│   └── Sorted/
└── Stagging/          # Temporary staging area
```

### 2. Create a Client

Navigate to the Projects directory and create a client:

```bash
cd D:/Projects
enid create client MyClient
```

This creates:

```
Projects/MyClient/
├── Active/     # Active projects
├── Archive/    # Completed projects
└── Legacy/     # Old/deprecated projects
```

### 3. Create a Project

Navigate to the client's Active folder and create a project:

```bash
cd D:/Projects/MyClient/Active
enid create project MyProject
```

This creates:

```
MyProject/
├── Documentation/
├── Src/
└── Legacy/
```

### 4. Create a Playground Project

For experimental or learning projects:

```bash
cd D:/Playground/Active
enid create playground TestProject
```

### 5. Archive a Project

When a project is complete, archive it from within the Active folder:

```bash
cd D:/Projects/MyClient/Active
enid archive MyProject
```

## Commands Reference

### Initialize

```bash
enid init                                    # Set up this device
enid init <drive>                            # Set up on a specific drive, e.g. enid init E:
enid init --yes                              # Skip the questions
```

### Claude Code Setup

```bash
enid claude sync                             # Back up, commit and push to GitHub
enid claude backup                           # Only save this device's Claude setup into the repo
enid claude restore                          # Put the saved setup on this device
```

Backup copies `CLAUDE.md`, `settings.json`, `keybindings.json`, `skills`, `agents`, `commands`,
`workflows`, `hooks`, `rules`, `output-styles` and the list of installed plugins into `claude/`.

**It syncs by itself:** the saved settings include a hook that runs `enid-py claude sync --auto` in the
background after each Claude reply. If nothing changed, it does nothing. It only commits and pushes the
`claude/` folder, and stops with a message instead of guessing when it finds a possible secret, a removed
file or plugin, or newer changes from another device.

To bring changes to another device, run `git pull` in this folder, then `enid claude restore`.

- Not copied: login credentials, chat history, memory, MCP servers, and skills synced from claude.ai.
- Backup stops if it finds something that looks like a password or key. It cannot catch everything, so
  review the changes before pushing to a public repo.
- Restore keeps a copy of every file it replaces in `~/.claude/backups/`.

### Create

```bash
enid create client <name>                    # Create a new client
enid create project <name>                   # Create a new project (in client's Active/)
enid create playground <name>                # Create a playground project
```

### List

```bash
enid client list                             # List all clients
enid project list                            # List all projects across all clients
enid active list                             # List all active projects
enid archive list                            # List all archived projects
enid archive list <client_name>              # List archived projects for a client
enid legacy list [client_name]               # List legacy projects
enid playground list                         # List playground projects
```

### Archive

```bash
enid archive <project_name>                  # Archive a project
enid archive list [client_name]              # List archived projects
```

### Legacy

```bash
enid legacy                                  # Move the current project's Src files into its Legacy folder
```

### Navigation

```bash
enid jump                                    # Pick a project and go to it
enid jump clients                            # Pick a client and go to its Active folder
enid jump playground                         # Go to Playground/Active
```

Works in Command Prompt and PowerShell.

### Environment Files

```bash
enid env collect                             # Copy .env files from active projects to "Environment Variables"
```

## Configuration

`enid init` remembers the chosen drive in `~/.enid/config.json`. To change it, run `enid init <drive>`.

## Workflow Example

```bash
# 1. Initialize workspace
enid init

# 2. Create a client
cd D:/Projects
enid create client Acme

# 3. Create a project
cd Acme/Active
enid create project WebsiteRedesign

# 4. Work on the project...
cd WebsiteRedesign/Src

# 5. Quickly jump to another project
enid jump
# Select from interactive list:
# 1. Acme/WebsiteRedesign
# 2. Acme/MobileApp
# 3. Playground/TestApp
# Enter: 2
# -> Now you're in D:/Projects/Acme/Active/MobileApp

# 6. When complete, archive it
cd ..  # Back to Active/
enid archive WebsiteRedesign

# 7. Check archived projects
enid archive list Acme
```

## Requirements

- Python 3.10 or higher
- Works on Windows

## License

MIT License - feel free to use and modify as needed.

## Author

Justin John Mico Villaflor (micovillaflor.comsci.dev@gmail.com)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
