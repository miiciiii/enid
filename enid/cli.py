#!/usr/bin/env python3
import os
import sys
import shutil
from pathlib import Path

# ----------------------------
# CONFIGURATION
# ----------------------------
ROOT = Path("D:/")
PROJECTS_DIR = ROOT / "Projects"
PLAYGROUND_DIR = ROOT / "Playground"

BANNER = r"""
███████╗ ███╗   ██╗ ████████╗ ███████╗ 
██╔════╝ ████╗  ██║    ██╔══╝ ██╔═══██╗
█████╗   ██╔██╗ ██║    ██║    ██║   ██║
██╔══╝   ██║╚██╗██║    ██║    ██║   ██║
███████╗ ██║ ╚████║ ████████╗ ███████╔╝
╚══════╝ ╚═╝  ╚═══╝   ╚═════╝  ╚═════╝
"""

# ----------------------------
# HELPER FUNCTIONS
# ----------------------------
def print_banner():
    print(BANNER)

def confirm_prompt(message="Continue? (Y/N): "):
    return input(message).strip().lower() == "y"

def create_folder(path: Path):
    if path.exists():
        print(f"⚠ Folder already exists: {path}")
        if not confirm_prompt("Do you want to continue? (Y/N): "):
            return False
    path.mkdir(parents=True, exist_ok=True)
    print(f"✔ Created: {path}")
    return True

def move_to_archive(src: Path, dest: Path):
    if not src.exists():
        print(f"❌ Source does not exist: {src}")
        return False
    archive_path = dest / src.name
    if archive_path.exists():
        print(f"⚠ Archive already exists: {archive_path}")
        if not confirm_prompt("Do you want to overwrite? (Y/N): "):
            return False
        shutil.rmtree(archive_path)
    shutil.move(str(src), str(dest))
    print(f"✅ Moved {src} → {dest}")
    return True

def list_subfolders(path: Path):
    if not path.exists():
        print(f"❌ Path does not exist: {path}")
        return
    for p in path.iterdir():
        if p.is_dir():
            print(p.name)

# ----------------------------
# CORE FUNCTIONS
# ----------------------------
def init_enid():
    print_banner()
    print("ENID will create the full folder architecture at:", ROOT)
    if not confirm_prompt():
        print("❌ Initialization cancelled.")
        return

    # Projects/ folder
    create_folder(PROJECTS_DIR)
    
    # Playground/ folder
    create_folder(PLAYGROUND_DIR)
    create_folder(PLAYGROUND_DIR / "Active")
    create_folder(PLAYGROUND_DIR / "Archive")

    # Personal/
    for folder in ["Photos", "Videos", "Documents", "Misc"]:
        create_folder(ROOT / "Personal" / folder)

    # Media/
    for folder in ["Music", "Movies", "Graphics"]:
        create_folder(ROOT / "Media" / folder)

    # SystemFiles/
    for folder in ["Program Files", "Drivers", "Installers", "Backups", "Configs"]:
        create_folder(ROOT / "SystemFiles" / folder)

    # Downloads/Sorted
    create_folder(ROOT / "Downloads" / "Sorted")

    # Stagging/
    create_folder(ROOT / "Stagging")

    print("\n✅ Folder architecture initialized at", ROOT)

# ----------------------------
# CLIENT FUNCTIONS
# ----------------------------
def create_client(name: str):
    print_banner()
    cwd = Path.cwd()
    if cwd != PROJECTS_DIR:
        print(f"⚠ You must be inside {PROJECTS_DIR} to create a client.")
        if not confirm_prompt("Do you want to continue anyway? (Y/N): "):
            print("❌ Command cancelled.")
            return

    client_path = PROJECTS_DIR / name
    create_folder(client_path)
    create_folder(client_path / "Active")
    create_folder(client_path / "Archive")
    create_folder(client_path / "Legacy")

def list_clients():
    print_banner()
    print("Clients:")
    list_subfolders(PROJECTS_DIR)

# ----------------------------
# PROJECT FUNCTIONS
# ----------------------------
def create_project(name: str):
    print_banner()
    cwd = Path.cwd()
    if cwd.parent.parent != PROJECTS_DIR or cwd.name != "Active":
        print("⚠ You must be inside a client’s Active folder to create a project.")
        if not confirm_prompt("Do you want to continue anyway? (Y/N): "):
            print("❌ Command cancelled.")
            return

    project_path = cwd / name
    create_folder(project_path)
    create_folder(project_path / "Documentation")
    create_folder(project_path / "Src")
    create_folder(project_path / "Legacy")

def list_projects():
    print_banner()
    print("All Projects:")
    for client in PROJECTS_DIR.iterdir():
        if client.is_dir():
            print(f"\n{client.name}:")
            list_subfolders(client / "Active")

def list_active_projects(client_name=None):
    print_banner()
    if client_name:
        path = PROJECTS_DIR / client_name / "Active"
        print(f"Active Projects for {client_name}:")
        list_subfolders(path)
    else:
        print("Active Projects for all clients:")
        for client in PROJECTS_DIR.iterdir():
            if client.is_dir():
                print(f"\n{client.name}:")
                list_subfolders(client / "Active")

def archive_project(name: str):
    print_banner()
    cwd = Path.cwd()
    if cwd.parent.parent == PROJECTS_DIR and cwd.name == "Active":
        dest = cwd.parent / "Archive"
    elif cwd.parent == PLAYGROUND_DIR and cwd.name == "Active":
        dest = PLAYGROUND_DIR / "Archive"
    else:
        print("⚠ You must be inside a client’s Active folder or Playground/Active to archive a project.")
        if not confirm_prompt("Do you want to continue anyway? (Y/N): "):
            print("❌ Command cancelled.")
            return
        dest = cwd  # fallback

    src = cwd / name
    move_to_archive(src, dest)

def list_archived_projects(client_name=None):
    print_banner()
    if client_name:
        path = PROJECTS_DIR / client_name / "Archive"
        print(f"Archived Projects for {client_name}:")
        list_subfolders(path)
    else:
        print("Archived Projects for all clients:")
        for client in PROJECTS_DIR.iterdir():
            if client.is_dir():
                print(f"\n{client.name}:")
                list_subfolders(client / "Archive")
    print("\nPlayground Archive:")
    list_subfolders(PLAYGROUND_DIR / "Archive")

# ----------------------------
# PLAYGROUND FUNCTIONS
# ----------------------------
def create_playground(name: str):
    print_banner()
    cwd = Path.cwd()
    if cwd != PLAYGROUND_DIR / "Active":
        print(f"⚠ You must be inside {PLAYGROUND_DIR / 'Active'} to create a playground project.")
        if not confirm_prompt("Do you want to continue anyway? (Y/N): "):
            print("❌ Command cancelled.")
            return

    project_path = cwd / name
    create_folder(project_path)
    create_folder(project_path / "Documentation")
    create_folder(project_path / "Src")
    create_folder(project_path / "Legacy")

def list_playground():
    print_banner()
    print("Playground Active Projects:")
    list_subfolders(PLAYGROUND_DIR / "Active")
    print("\nPlayground Archived Projects:")
    list_subfolders(PLAYGROUND_DIR / "Archive")

# ----------------------------
# CLI MAIN
# ----------------------------
def main():
    args = sys.argv[1:]

    if not args:
        print("Usage:\n  enid init\n  enid create client|project|playground <name>\n  enid archive <project_name>\n  enid <client|project|active|archive|playground> list")
        return

    cmd = args[0].lower()

    # INIT
    if cmd == "init":
        init_enid()

    # CREATE
    elif cmd == "create":
        if len(args) < 3:
            print("Usage: enid create client|project|playground <name>")
            return
        typ, name = args[1].lower(), args[2]
        if typ == "client":
            create_client(name)
        elif typ == "project":
            create_project(name)
        elif typ == "playground":
            create_playground(name)
        else:
            print("Invalid type. Must be client, project, or playground.")

    # ARCHIVE
    elif cmd == "archive":
        if len(args) == 2:
            archive_project(args[1])
        elif len(args) > 1 and args[1].lower() == "list":
            client_name = args[2] if len(args) > 2 else None
            list_archived_projects(client_name)
        else:
            print("Usage:\n  enid archive <project_name>\n  enid archive list [client_name]")

    # GLOBAL LIST COMMANDS
    elif len(args) == 2 and args[1].lower() == "list":
        list_type = cmd
        if list_type == "client":
            list_clients()
        elif list_type == "project":
            list_projects()
        elif list_type == "active":
            list_active_projects()
        elif list_type == "archive":
            list_archived_projects()
        elif list_type == "playground":
            list_playground()
        else:
            print("Unknown list command:", list_type)

    else:
        print("Unknown command:", " ".join(args))
