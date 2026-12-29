"""Back up the personal Claude Code setup into this repo, and restore it on a new device.

Only the items in BACKUP_ITEMS are ever copied. Credentials, chat history,
sessions and memory live elsewhere in ~/.claude and are never touched.
"""
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
SAVED_DIR = REPO_DIR / "claude"
PLUGINS_FILE = "plugins.json"

BACKUP_ITEMS = [
    "CLAUDE.md", "settings.json", "keybindings.json",
    "skills", "agents", "commands", "workflows", "hooks", "rules", "output-styles",
]
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}
# Skills synced from the claude.ai account: they return on sign-in and may be private.
SKIP_PATHS = {"skills/synced", "skills/.trash"}
SKIP_FILES = re.compile(
    r"^(\.env.*|\.credentials.*|.*\.(pem|key|pfx|p12|pyc)|\.DS_Store|Thumbs\.db)$", re.I
)

SECRET_PATTERNS = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    # NAME_WITH_KEY/TOKEN/SECRET/PASSWORD set to a long literal value
    re.compile(
        r"(api[_-]?key|token|secret|password)[\"']?\s*[:=]\s*[\"'][^\"'\s${}<>]{12,}[\"']", re.I
    ),
]


def claude_dir() -> Path:
    custom = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(custom) if custom else Path.home() / ".claude"


def has_saved_setup() -> bool:
    return SAVED_DIR.is_dir() and any(SAVED_DIR.iterdir())


# ----------------------------
# HELPERS
# ----------------------------
def _confirm(message: str) -> bool:
    return input(message).strip().lower() == "y"


def _is_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:  # Windows junctions are not reported by is_symlink()
        return bool(os.readlink(path))
    except (OSError, ValueError):
        return False


def _read_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _to_json(data) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def _map_strings(value, fn):
    if isinstance(value, str):
        return fn(value)
    if isinstance(value, list):
        return [_map_strings(v, fn) for v in value]
    if isinstance(value, dict):
        return {k: _map_strings(v, fn) for k, v in value.items()}
    return value


def _hide_home(text: str) -> str:
    """Replace this device's home folder so the setup works under any user name."""
    home = Path.home()
    text = re.sub(re.escape(str(home)), lambda _: "{{HOME_WIN}}", text, flags=re.I)
    return re.sub(re.escape(home.as_posix()), lambda _: "{{HOME}}", text, flags=re.I)


def _fill_home(text: str) -> str:
    home = Path.home()
    return text.replace("{{HOME_WIN}}", str(home)).replace("{{HOME}}", home.as_posix())


def _collect(base: Path) -> tuple:
    """Return ({relative posix path: content}, [skipped links]) for the allowed items."""
    files, links = {}, []

    def add(path: Path):
        if SKIP_FILES.match(path.name):
            return
        if _is_link(path):
            links.append(path)
            return
        files[path.relative_to(base).as_posix()] = path.read_bytes()

    for item in BACKUP_ITEMS:
        path = base / item
        if not path.exists():
            continue
        if path.is_file():
            add(path)
            continue
        if _is_link(path):
            links.append(path)
            continue
        for dirpath, dirnames, filenames in os.walk(path):
            keep = []
            for name in dirnames:
                rel = (Path(dirpath) / name).relative_to(base).as_posix()
                if name in SKIP_DIRS or rel in SKIP_PATHS:
                    continue
                if _is_link(Path(dirpath) / name):
                    links.append(Path(dirpath) / name)
                    continue
                keep.append(name)
            dirnames[:] = keep
            for name in filenames:
                add(Path(dirpath) / name)
    return files, links


def _marketplace_address(source: dict):
    """Turn a saved marketplace source into what `claude plugin marketplace add` takes."""
    kind = source.get("source")
    address = {"github": source.get("repo"), "git": source.get("url"),
               "url": source.get("url")}.get(kind)
    if address and source.get("ref"):
        address += ("@" if kind == "github" else "#") + source["ref"]
    return address


def _collect_plugins(base: Path) -> dict:
    known = _read_json(base / "plugins" / "known_marketplaces.json", {})
    installed = _read_json(base / "plugins" / "installed_plugins.json", {}).get("plugins", {})

    plugins = sorted(
        name for name, entries in installed.items()
        if any(entry.get("scope") == "user" for entry in entries)
    )
    marketplaces = {}
    for name in sorted({p.rpartition("@")[2] for p in plugins}):
        address = _marketplace_address(known.get(name, {}).get("source", {}))
        if address:
            marketplaces[name] = address
        else:
            print(f"WARNING: Marketplace '{name}' is not online, so its plugins can't be restored elsewhere.")
    return {"marketplaces": marketplaces, "plugins": plugins}


def _find_secrets(files: dict) -> list:
    hits = []
    for rel, content in files.items():
        for number, line in enumerate(content.decode("utf-8", "ignore").splitlines(), 1):
            if any(p.search(line) for p in SECRET_PATTERNS):
                hits.append(f"{rel}:{number}")
    return hits


# ----------------------------
# SYNC STATE (what this device last saved or restored)
# ----------------------------
def _state_file() -> Path:
    return Path.home() / ".enid" / "claude-sync.json"


def _load_state() -> dict:
    try:
        state = _read_json(_state_file(), {})
        return state if isinstance(state, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_state(**changes):
    path = _state_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_to_json({**_load_state(), **changes}))


def _read_saved() -> dict:
    return {p.relative_to(SAVED_DIR).as_posix(): p.read_bytes()
            for p in SAVED_DIR.rglob("*") if p.is_file()}


def _digest(files: dict) -> str:
    digest = hashlib.sha256()
    for rel in sorted(files):
        digest.update(f"{rel}\0{len(files[rel])}\0".encode("utf-8") + files[rel])
    return digest.hexdigest()


# ----------------------------
# BACKUP
# ----------------------------
def _snapshot(base: Path) -> tuple:
    """Return this device's setup exactly as it would be saved, plus skipped links."""
    files, links = _collect(base)
    if "settings.json" in files:
        settings = json.loads(files["settings.json"].decode("utf-8-sig"))
        files["settings.json"] = _to_json(_map_strings(settings, _hide_home))
    files[PLUGINS_FILE] = _to_json(_collect_plugins(base))
    return files, links


def _concerns(files: dict, saved: dict) -> list:
    """Reasons why saving could throw away something worth keeping."""
    concerns = []
    if saved and _load_state().get("synced") != _digest(saved):
        concerns.append("The saved setup has changes this device has not restored yet.")
    concerns += [f"Would be removed from the backup: {rel}" for rel in sorted(set(saved) - set(files))]
    old = json.loads(saved.get(PLUGINS_FILE, b"{}")).get("plugins", [])
    new = json.loads(files[PLUGINS_FILE])["plugins"]
    concerns += [f"Would be removed from the backup: plugin {p}" for p in sorted(set(old) - set(new))]
    return concerns


def backup(force: bool = False, auto: bool = False) -> bool:
    """Copy the Claude setup on this device into the repo's claude/ folder.

    With auto=True nobody is there to answer, so anything doubtful stops the backup.
    """
    base = claude_dir()
    if not (REPO_DIR / ".git").exists():
        print("ERROR: Backup needs ENID installed from its git folder (pip install -e .).")
        return False
    if not base.is_dir():
        print(f"ERROR: No Claude setup found at {base}")
        return False

    files, links = _snapshot(base)
    saved = _read_saved()
    if not auto:
        for link in links:
            print(f"WARNING: Skipped link (copy the real folder in to include it): {link}")
    if files == saved:
        _save_state(synced=_digest(saved))
        if not auto:
            print("The backup is already up to date.")
        return True

    # Files already in the backup were accepted before; only check what is new or changed.
    hits = _find_secrets({rel: c for rel, c in files.items() if saved.get(rel) != c})
    if hits and not force:
        print("ERROR: Nothing was saved. These lines look like passwords or keys:")
        for hit in hits:
            print(f"  - {hit}")
        print("Remove them, or add --force to the command if they are not real secrets.")
        return False

    concerns = _concerns(files, saved)
    if concerns:
        for concern in concerns:
            print(f"  - {concern}")
        print("To use the saved setup on this device instead, run: enid claude restore")
        if auto:
            print("Nothing was saved. To save this device's setup anyway, run: enid claude sync")
            return False
        if not _confirm("Replace the backup with this device's setup? (Y/N): "):
            print("Cancelled. Nothing was saved.")
            return False

    for rel in set(saved) - set(files):
        (SAVED_DIR / rel).unlink()
    for rel, content in files.items():
        dest = SAVED_DIR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
    for folder in sorted((p for p in SAVED_DIR.rglob("*") if p.is_dir()), reverse=True):
        if not any(folder.iterdir()):
            folder.rmdir()

    _save_state(synced=_digest(files))
    if not auto:
        print(f"SUCCESS: Saved {len(files)} file(s) to {SAVED_DIR}")
    return True


# ----------------------------
# SYNC (backup + commit + push)
# ----------------------------
class SyncError(Exception):
    pass


def _git(*args) -> str:
    # Never open a login window or wait for typing: this also runs in the background.
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}
    result = subprocess.run(
        ["git", "-C", str(REPO_DIR), *args], capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=env, stdin=subprocess.DEVNULL, timeout=60,
    )
    if result.returncode:
        raise SyncError(f"git {args[0]} failed: {(result.stderr or result.stdout).strip()}")
    return result.stdout.strip()


def _identity() -> list:
    """Use the last commit's author when git has no name or email set on this device."""
    options = []
    for key, field in (("user.name", "%an"), ("user.email", "%ae")):
        try:
            _git("config", key)
        except SyncError:
            options += ["-c", f"{key}={_git('log', '-1', f'--format={field}')}"]
    return options


def _sync(force: bool, auto: bool) -> bool:
    base = claude_dir()
    if (REPO_DIR / ".git").exists() and base.is_dir():
        unchanged = _snapshot(base)[0] == _read_saved()
        pending = (_git("status", "--porcelain", "--", "claude")
                   or _git("log", "--format=%h", "@{u}..HEAD", "--", "claude"))
        if unchanged and not pending:  # the usual case: done, without using the network
            _save_state(synced=_digest(_read_saved()))
            if not auto:
                print("Already backed up and on GitHub.")
            return True

        branch = _git("branch", "--show-current")
        if branch != "main":
            raise SyncError(f"{REPO_DIR} is on branch '{branch}'. Switch to main to back up.")
        _git("fetch", "--quiet")
        if _git("log", "--format=%h", "HEAD..@{u}"):
            raise SyncError(f"GitHub has newer changes. Run: git -C {REPO_DIR} pull")
        others = [f for f in _git("log", "--format=", "--name-only", "@{u}..HEAD").splitlines()
                  if f and not f.startswith("claude/")]
        if others:
            raise SyncError(f"{REPO_DIR} has other commits that are not pushed yet. Push them first.")

    if not backup(force, auto):
        return False
    if _git("status", "--porcelain", "--", "claude"):
        _git("add", "-A", "--", "claude")
        _git(*_identity(), "commit", "--quiet", "-m", "UPDATE: claude setup backup", "--", "claude")
    _git("push", "--quiet")
    print("Claude setup backed up and pushed to GitHub.")
    return True


def sync(force: bool = False, auto: bool = False) -> bool:
    """Back up, commit and push the claude/ folder, and nothing else.

    auto=True is for the Claude Code hook: silent unless something happened, and the
    same problem is reported once instead of after every reply.
    """
    if not auto:
        try:
            return _sync(force, auto)
        except (SyncError, OSError, ValueError, subprocess.TimeoutExpired) as error:
            print(f"ERROR: {error}")
            return False

    lock = _state_file().with_name("claude-sync.lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        if time.time() - lock.stat().st_mtime > 600:  # left behind by a crash
            lock.unlink()
    except OSError:
        pass
    try:
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        return True  # another Claude session is syncing right now

    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            try:
                ok = _sync(force, auto)
            except Exception as error:  # report it: nobody sees a background crash
                print(f"ERROR: {error}")
                ok = False
        message = output.getvalue().strip()
        if message and (ok or message != _load_state().get("message")):
            print(json.dumps({"systemMessage": f"ENID backup: {message}"}))
        if _load_state().get("message", "") != ("" if ok else message):
            _save_state(message="" if ok else message)
    finally:
        lock.unlink(missing_ok=True)
    return ok


# ----------------------------
# RESTORE
# ----------------------------
def _run_claude(exe: str, *args) -> bool:
    result = subprocess.run([exe, "plugin", *args], stdin=subprocess.DEVNULL)
    return result.returncode == 0


def _restore_plugins(saved: dict) -> bool:
    plugins = saved.get("plugins", [])
    if not plugins:
        return True
    exe = shutil.which("claude")
    if not exe:
        print("WARNING: Claude Code is not installed, so plugins were not installed.")
        print("Install Claude Code, then run: enid claude restore")
        return False

    installed = _read_json(claude_dir() / "plugins" / "installed_plugins.json", {}).get("plugins", {})
    known = _read_json(claude_dir() / "plugins" / "known_marketplaces.json", {})
    failed = []
    for name, address in saved.get("marketplaces", {}).items():
        if name not in known:
            print(f"Adding marketplace: {name}")
            if not _run_claude(exe, "marketplace", "add", address):
                failed.append(f"marketplace {name}")
    for plugin in plugins:
        if plugin not in installed:
            print(f"Installing plugin: {plugin}")
            if not _run_claude(exe, "install", plugin):
                failed.append(f"plugin {plugin}")
    for item in failed:
        print(f"WARNING: Could not install {item}")
    return not failed


def restore(assume_yes: bool = False) -> bool:
    """Put the saved Claude setup on this device, keeping a copy of replaced files."""
    if not has_saved_setup():
        print("No saved Claude setup in this repo. Run 'enid claude backup' on your main device.")
        return False

    base = claude_dir()
    plugins = _read_json(SAVED_DIR / PLUGINS_FILE, {})
    files, _ = _collect(SAVED_DIR)
    if "settings.json" in files:
        settings = json.loads(files["settings.json"].decode("utf-8-sig"))
        files["settings.json"] = _to_json(_map_strings(settings, _fill_home))

    print(f"\nClaude setup: {len(files)} file(s) -> {base}")
    for plugin in plugins.get("plugins", []):
        print(f"  plugin: {plugin}")
    if not assume_yes and not _confirm("Set up Claude on this device? (Y/N): "):
        print("Skipped the Claude setup.")
        return False

    keep_dir = base / "backups" / f"enid-{datetime.now():%Y%m%d-%H%M%S-%f}"
    replaced = 0
    for rel, content in files.items():
        dest = base / rel
        if dest.exists():
            if dest.read_bytes() == content:
                continue
            kept = keep_dir / rel
            kept.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, kept)
            replaced += 1
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)

    ok = _restore_plugins(plugins)
    # Installing a plugin edits settings.json (it re-enables disabled ones), so write it last.
    if "settings.json" in files:
        (base / "settings.json").write_bytes(files["settings.json"])

    _save_state(synced=_digest(_read_saved()))
    if replaced:
        print(f"Kept {replaced} replaced file(s) in {keep_dir}")
    if ok:
        print("SUCCESS: Claude setup restored. Restart Claude Code to use it.")
    else:
        print("WARNING: Files were restored, but some plugins were not installed.")
    return ok
