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
    try:
        print(BANNER)
    except UnicodeEncodeError:
        # Fallback for terminals that don't support Unicode
        print("\n=== ENID ===\nEnvironment Navigator & Integrated Development\n")

def confirm_prompt(message="Continue? (Y/N): "):
    return input(message).strip().lower() == "y"

def create_folder(path: Path):
    if path.exists():
        print(f"WARNING: Folder already exists: {path}")
        if not confirm_prompt("Do you want to continue? (Y/N): "):
            return False
    path.mkdir(parents=True, exist_ok=True)
    print(f"Created: {path}")
    return True

def move_to_archive(src: Path, dest: Path):
    if not src.exists():
        print(f"ERROR: Source does not exist: {src}")
        return False
    archive_path = dest / src.name
    if archive_path.exists():
        print(f"WARNING: Archive already exists: {archive_path}")
        if not confirm_prompt("Do you want to overwrite? (Y/N): "):
            return False
        shutil.rmtree(archive_path)
    shutil.move(str(src), str(dest))
    print(f"SUCCESS: Moved {src} -> {dest}")
    return True

def list_subfolders(path: Path):
    if not path.exists():
        print(f"ERROR: Path does not exist: {path}")
        return
    for p in path.iterdir():
        if p.is_dir():
            print(p.name)

def setup_jump_command():
    """Setup enid.bat in Python Scripts directory for easy access."""
    print("\nSetting up enid jump command...")

    # Find the enid package directory
    package_dir = Path(__file__).parent

    # Find Python Scripts directory (where enid-py.exe is located)
    scripts_dir = Path(sys.executable).parent / "Scripts"

    if not scripts_dir.exists():
        print(f"WARNING: Python Scripts directory not found at {scripts_dir}")
        return

    # Install enid.bat wrapper (primary entry point)
    enid_bat_locations = [
        package_dir.parent / "enid.bat",  # Development mode (pip install -e .)
        package_dir / "enid.bat",         # Installed with package
    ]

    enid_bat_file = None
    for location in enid_bat_locations:
        if location.exists():
            enid_bat_file = location
            break

    if enid_bat_file:
        try:
            shutil.copy2(str(enid_bat_file), str(scripts_dir / "enid.bat"))
            print(f"SUCCESS: enid.bat wrapper installed to {scripts_dir}")
        except Exception as e:
            print(f"WARNING: Failed to copy enid.bat: {e}")
    else:
        print(f"WARNING: enid.bat not found")

    print(f"Note: You can now use 'enid jump' from anywhere in Command Prompt!")

# ----------------------------
# CORE FUNCTIONS
# ----------------------------
def init_enid():
    print_banner()
    print("ENID will create the full folder architecture at:", ROOT)
    if not confirm_prompt():
        print("ERROR: Initialization cancelled.")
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

    print("\nSUCCESS: Folder architecture initialized at", ROOT)

    # Setup enid-jump.bat
    setup_jump_command()

# ----------------------------
# CLIENT FUNCTIONS
# ----------------------------
def create_client(name: str):
    print_banner()
    cwd = Path.cwd()
    if cwd != PROJECTS_DIR:
        print(f"WARNING: You must be inside {PROJECTS_DIR} to create a client.")
        if not confirm_prompt("Do you want to continue anyway? (Y/N): "):
            print("ERROR: Command cancelled.")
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
        print("WARNING: You must be inside a client's Active folder to create a project.")
        if not confirm_prompt("Do you want to continue anyway? (Y/N): "):
            print("ERROR: Command cancelled.")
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
        print("WARNING: You must be inside a client's Active folder or Playground/Active to archive a project.")
        if not confirm_prompt("Do you want to continue anyway? (Y/N): "):
            print("ERROR: Command cancelled.")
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
        print(f"WARNING: You must be inside {PLAYGROUND_DIR / 'Active'} to create a playground project.")
        if not confirm_prompt("Do you want to continue anyway? (Y/N): "):
            print("ERROR: Command cancelled.")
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
# JUMP FUNCTION
# ----------------------------
def jump_to_project():
    """Interactive project selector that outputs the selected project path."""
    print_banner()

    # Collect all projects
    projects = []

    # Collect client projects
    for client in PROJECTS_DIR.iterdir():
        if client.is_dir():
            active_path = client / "Active"
            if active_path.exists():
                for project in active_path.iterdir():
                    if project.is_dir():
                        projects.append({
                            'name': f"{client.name}/{project.name}",
                            'path': project
                        })

    # Collect playground projects
    playground_active = PLAYGROUND_DIR / "Active"
    if playground_active.exists():
        for project in playground_active.iterdir():
            if project.is_dir():
                projects.append({
                    'name': f"Playground/{project.name}",
                    'path': project
                })

    if not projects:
        print("ERROR: No projects found.")
        return

    # Display projects
    print("Select a project to jump to:\n")
    for i, proj in enumerate(projects, 1):
        print(f"{i}. {proj['name']}")

    # Get user selection
    print()
    try:
        choice = input("Enter project number (or 'q' to quit): ").strip().lower()
        if choice == 'q':
            print("Cancelled.")
            return

        choice_num = int(choice)
        if 1 <= choice_num <= len(projects):
            selected = projects[choice_num - 1]
            # Write path to temp file for batch script to read
            temp_file = Path(os.environ.get('TEMP', '.')) / 'enid_jump_path.tmp'
            temp_file.write_text(str(selected['path']))
            print(f"\nJumping to: {selected['path']}")
        else:
            print(f"ERROR: Invalid selection. Please choose 1-{len(projects)}.")
    except ValueError:
        print("ERROR: Invalid input. Please enter a number or 'q'.")

# ----------------------------
# CLI MAIN
# ----------------------------
def main():
    args = sys.argv[1:]

    if not args:
        print("Usage:\n  enid init\n  enid create client|project|playground <name>\n  enid archive <project_name>\n  enid <client|project|active|archive|playground> list\n  enid jump")
        return

    cmd = args[0].lower()

    # INIT
    if cmd == "init":
        init_enid()

    # JUMP
    elif cmd == "jump":
        jump_to_project()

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
