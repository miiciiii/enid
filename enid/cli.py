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

ENV_VARS_DIR = ROOT / "Environment Variables"
SKIP_DIRS = {"node_modules", ".git", ".next", "dist", "build", "__pycache__"}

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
    create_folder(PLAYGROUND_DIR / "Legacy")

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

def legacy_project():
    """Move all files from Src folder to Legacy folder within the current project."""
    print_banner()
    cwd = Path.cwd()

    # Check if we're inside a project directory
    src_folder = cwd / "Src"
    legacy_folder = cwd / "Legacy"

    if not src_folder.exists():
        print("ERROR: Src folder not found in current directory.")
        print("You must be inside a project directory (where Src, Documentation, and Legacy exist).")
        return

    if not legacy_folder.exists():
        print("WARNING: Legacy folder not found. Creating it now...")
        legacy_folder.mkdir(parents=True, exist_ok=True)

    # Check if Src folder has any contents
    src_contents = list(src_folder.iterdir())
    if not src_contents:
        print("ERROR: Src folder is empty. Nothing to move to Legacy.")
        return

    # Show what will be moved
    print(f"The following items will be moved from Src to Legacy:\n")
    for item in src_contents:
        print(f"  - {item.name}")

    print(f"\nTotal items: {len(src_contents)}")

    if not confirm_prompt("\nDo you want to move these files to Legacy? (Y/N): "):
        print("ERROR: Command cancelled.")
        return

    # Move each item from Src to Legacy
    moved_count = 0
    for item in src_contents:
        dest_path = legacy_folder / item.name

        # Handle existing files/folders in Legacy
        if dest_path.exists():
            print(f"\nWARNING: {item.name} already exists in Legacy.")
            if confirm_prompt(f"Overwrite {item.name}? (Y/N): "):
                if dest_path.is_dir():
                    shutil.rmtree(dest_path)
                else:
                    dest_path.unlink()
            else:
                print(f"Skipped: {item.name}")
                continue

        # Move the item
        shutil.move(str(item), str(legacy_folder))
        moved_count += 1
        print(f"Moved: {item.name}")

    print(f"\nSUCCESS: Moved {moved_count} items from Src to Legacy")
    print(f"Project: {cwd.name}")

def list_legacy_projects(client_name=None):
    """List legacy projects for clients."""
    print_banner()
    if client_name:
        path = PROJECTS_DIR / client_name / "Legacy"
        print(f"Legacy Projects for {client_name}:")
        list_subfolders(path)
    else:
        print("Legacy Projects for all clients:")
        for client in PROJECTS_DIR.iterdir():
            if client.is_dir():
                print(f"\n{client.name}:")
                list_subfolders(client / "Legacy")
    print("\nPlayground Legacy:")
    legacy_path = PLAYGROUND_DIR / "Legacy"
    if legacy_path.exists():
        list_subfolders(legacy_path)
    else:
        print("(Playground Legacy folder does not exist)")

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

def jump_to_client():
    """Interactive client selector that jumps to the selected client's Active folder."""
    print_banner()

    # Collect all clients
    clients = []
    for client in PROJECTS_DIR.iterdir():
        if client.is_dir():
            clients.append({
                'name': client.name,
                'path': client / "Active"
            })

    if not clients:
        print("ERROR: No clients found.")
        return

    # Display clients
    print("Select a client to jump to:\n")
    for i, client in enumerate(clients, 1):
        print(f"{i}. {client['name']}")

    # Get user selection
    print()
    try:
        choice = input("Enter client number (or 'q' to quit): ").strip().lower()
        if choice == 'q':
            print("Cancelled.")
            return

        choice_num = int(choice)
        if 1 <= choice_num <= len(clients):
            selected = clients[choice_num - 1]
            # Write path to temp file for batch script to read
            temp_file = Path(os.environ.get('TEMP', '.')) / 'enid_jump_path.tmp'
            temp_file.write_text(str(selected['path']))
            print(f"\nJumping to: {selected['path']}")
        else:
            print(f"ERROR: Invalid selection. Please choose 1-{len(clients)}.")
    except ValueError:
        print("ERROR: Invalid input. Please enter a number or 'q'.")

def jump_to_playground():
    """Jump directly to Playground/Active directory."""
    print_banner()
    playground_path = PLAYGROUND_DIR / "Active"

    if not playground_path.exists():
        print(f"ERROR: Playground path does not exist: {playground_path}")
        return

    # Write path to temp file for batch script to read
    temp_file = Path(os.environ.get('TEMP', '.')) / 'enid_jump_path.tmp'
    temp_file.write_text(str(playground_path))
    print(f"Jumping to: {playground_path}")

# ----------------------------
# ENV FUNCTIONS
# ----------------------------
def _versioned_dest(dest: Path) -> Path:
    """Return a versioned path (e.g. .env.v2) if dest already exists."""
    if not dest.exists():
        return dest
    v = 2
    while True:
        versioned = dest.parent / f"{dest.name}.v{v}"
        if not versioned.exists():
            return versioned
        v += 1

def _scan_env_files(src_path: Path) -> list:
    """Walk src_path and return all .env* files, pruning SKIP_DIRS before descending."""
    env_files = []
    for dirpath, dirnames, filenames in os.walk(src_path):
        # Prune skip dirs in-place so os.walk never descends into them
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            if fname.startswith(".env"):
                env_files.append(Path(dirpath) / fname)
    return env_files

def _collect_from_src(src_path: Path, dest_base: Path, collected: list, versioned: list, label: str):
    """Shared logic: scan src_path and copy .env files to dest_base."""
    print(f"  [{label}] Scanning Src/...")
    env_files = _scan_env_files(src_path)

    if not env_files:
        print(f"  [{label}] No .env files found.")
        return

    print(f"  [{label}] Found {len(env_files)} .env file(s).")
    for env_file in env_files:
        rel = env_file.relative_to(src_path)
        base_dest = dest_base / rel
        base_dest.parent.mkdir(parents=True, exist_ok=True)

        dest = _versioned_dest(base_dest)
        shutil.copy2(str(env_file), str(dest))

        if dest == base_dest:
            print(f"    + {rel}")
            collected.append(dest)
        else:
            print(f"    + {rel} -> saved as {dest.name} (already exists)")
            versioned.append(dest)

def env_collect():
    """Collect all .env* files from all active projects and playground, copy to D:/Environment Variables/."""
    print_banner()
    print("Collecting .env files from all active projects and playground...")
    print(f"Output: {ENV_VARS_DIR}\n")

    collected = []
    versioned = []

    # --- Projects ---
    print(f"Scanning Projects: {PROJECTS_DIR}")
    clients = [c for c in PROJECTS_DIR.iterdir() if c.is_dir()]
    print(f"Found {len(clients)} client(s): {', '.join(c.name for c in clients)}\n")

    for client in clients:
        active_path = client / "Active"
        if not active_path.exists():
            print(f"[{client.name}] No Active folder, skipping.")
            continue

        projects = [p for p in active_path.iterdir() if p.is_dir()]
        print(f"[{client.name}] Scanning {len(projects)} project(s)...")

        for project in projects:
            src_path = project / "Src"
            if not src_path.exists():
                print(f"  [{project.name}] No Src folder, skipping.")
                continue
            dest_base = ENV_VARS_DIR / "Projects" / client.name / project.name
            _collect_from_src(src_path, dest_base, collected, versioned, project.name)

        print()

    # --- Playground ---
    playground_active = PLAYGROUND_DIR / "Active"
    print(f"Scanning Playground: {playground_active}")
    if playground_active.exists():
        pg_projects = [p for p in playground_active.iterdir() if p.is_dir()]
        print(f"Found {len(pg_projects)} playground project(s).\n")

        for project in pg_projects:
            src_path = project / "Src"
            if not src_path.exists():
                print(f"  [{project.name}] No Src folder, skipping.")
                continue
            dest_base = ENV_VARS_DIR / "Playground" / project.name
            _collect_from_src(src_path, dest_base, collected, versioned, project.name)
    else:
        print("Playground/Active not found, skipping.")

    print(f"\nDone. Collected: {len(collected)} | Versioned copies: {len(versioned)}")
    print(f"Output: {ENV_VARS_DIR}")

# ----------------------------
# CLI MAIN
# ----------------------------
def main():
    args = sys.argv[1:]

    if not args:
        print("Usage:\n  enid init\n  enid create client|project|playground <name>\n  enid archive <project_name>\n  enid legacy (move Src to Legacy)\n  enid <client|project|active|archive|legacy|playground> list\n  enid jump [clients|playground]\n  enid env collect")
        return

    cmd = args[0].lower()

    # INIT
    if cmd == "init":
        init_enid()

    # JUMP
    elif cmd == "jump":
        if len(args) > 1:
            jump_type = args[1].lower()
            if jump_type == "clients":
                jump_to_client()
            elif jump_type == "playground":
                jump_to_playground()
            else:
                print("Usage: enid jump [clients|playground]")
        else:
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

    # LEGACY
    elif cmd == "legacy":
        if len(args) == 1:
            legacy_project()
        elif len(args) > 1 and args[1].lower() == "list":
            client_name = args[2] if len(args) > 2 else None
            list_legacy_projects(client_name)
        else:
            print("Usage:\n  enid legacy (moves Src to Legacy)\n  enid legacy list [client_name]")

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
        elif list_type == "legacy":
            list_legacy_projects()
        elif list_type == "playground":
            list_playground()
        else:
            print("Unknown list command:", list_type)

    # ENV
    elif cmd == "env":
        if len(args) > 1 and args[1].lower() == "collect":
            env_collect()
        else:
            print("Usage: enid env collect")

    else:
        print("Unknown command:", " ".join(args))
