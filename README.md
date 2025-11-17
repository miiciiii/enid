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

## Installation

### From Source

```bash
git clone https://github.com/miiciiii/enid.git
cd enid
pip install -e .
```

This will install ENID and make the `enid` command globally available.

### Setting Up Quick Navigation (Windows Only)

Quick directory navigation is automatically enabled during installation. Simply run `enid init` to set up the command.

## Quick Start

### 1. Initialize Your Workspace

```bash
enid init
```

This creates the following structure at your configured root (default: `D:/`):

```
D:/
├── Projects/           # Client-based projects
├── Playground/         # Experimental projects
│   ├── Active/
│   └── Archive/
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
enid init                                    # Initialize folder structure
```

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
enid playground list                         # List playground projects
```

### Archive

```bash
enid archive <project_name>                  # Archive a project
enid archive list [client_name]              # List archived projects
```

### Navigation

```bash
enid jump                                    # Interactive navigation with automatic CD
```

**Note:** The `enid jump` command allows you to select a project and automatically changes your Command Prompt directory to it.

## Configuration

To customize the root directory and paths, edit the configuration section in `enid/cli.py`:

```python
ROOT = Path("D:/")
PROJECTS_DIR = ROOT / "Projects"
PLAYGROUND_DIR = ROOT / "Playground"
```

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
