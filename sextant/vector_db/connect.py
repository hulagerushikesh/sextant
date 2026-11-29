"""`sextant-kb --install`: get ready, then connect sextant to every AI tool here.

Until 0.14 a person had to know which file each tool reads its servers from,
what shape that file wants, and that an app started from the Dock cannot find
`uvx` by name. The owner, setting up Codex by hand, called it "a very hard
way to install". This does it for them:

1. asks which folder to search (warning when it is very large),
2. runs `--setup`, so the models are on the computer before any tool starts,
3. finds the AI tools installed here -- Claude Code, Claude Desktop, Codex,
   VS Code, Cursor -- and adds sextant to each one's own settings file, with
   the full path to this `sextant-kb`, so a tool started from the Dock or
   Start menu finds it.

Every file is backed up once (`<name>.before-sextant`) before its first
change, an existing sextant entry is replaced rather than duplicated, and a
file that cannot be read safely (a JSON file with comments, a TOML file that
does not parse) is left alone with the lines to add printed instead.
`--remove` takes sextant back out of every file it can find it in.

Paths take `home` and `system` as arguments so the tests can point them at a
temporary directory; nothing here reads the real home except through them.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TextIO

NAME = "sextant"
BACKUP_SUFFIX = ".before-sextant"
# More than this many documents is a long first index and a large library.
LARGE_FOLDER = 2000


@dataclass(frozen=True)
class Tool:
    name: str
    config: Path
    shape: str  # "json:<key>" or "toml"
    present: bool
    note: str = ""  # a reason this tool is skipped even though present


def _app_data(home: Path, system: str) -> Path:
    if system == "darwin":
        return home / "Library" / "Application Support"
    if system == "win32":
        return Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming")
    return Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")


def _desktop_has_bundle(claude_dir: Path) -> bool:
    """A `.mcpb` sextant is already installed in Claude Desktop."""
    extensions = claude_dir / "Claude Extensions"
    return extensions.is_dir() and any(NAME in p.name for p in extensions.iterdir())


def tools(home: Path | None = None, system: str | None = None) -> list[Tool]:
    """Every tool this knows how to connect, and whether it is on this computer."""
    home = home or Path.home()
    system = system or sys.platform
    app = _app_data(home, system)
    claude_dir = app / "Claude"
    code_user = app / "Code" / "User"
    bundled = _desktop_has_bundle(claude_dir)
    return [
        Tool(
            "Claude Code",
            home / ".claude.json",
            "json:mcpServers",
            (home / ".claude.json").exists() or (home / ".claude").is_dir(),
        ),
        Tool(
            "Claude Desktop",
            claude_dir / "claude_desktop_config.json",
            "json:mcpServers",
            claude_dir.is_dir(),
            "it already has sextant from the .mcpb file" if bundled else "",
        ),
        Tool("Codex", home / ".codex" / "config.toml", "toml", (home / ".codex").is_dir()),
        Tool("VS Code", code_user / "mcp.json", "json:servers", code_user.is_dir()),
        Tool("Cursor", home / ".cursor" / "mcp.json", "json:mcpServers",
             (home / ".cursor").is_dir()),
    ]


def server_command() -> Path:
    """The `sextant-kb` beside the Python running this, as a full path."""
    scripts = Path(sys.executable).parent
    name = "sextant-kb.exe" if sys.platform == "win32" else "sextant-kb"
    return scripts / name


def is_temporary(command: Path) -> bool:
    """`uvx` runs from a cache uv may clear; a tool pointed there breaks later."""
    text = str(command).replace("\\", "/")
    return "/uv/archive-" in text or "/.cache/uv/" in text or "/Caches/uv/" in text


# --- writing one file ---------------------------------------------------------


def _backup(path: Path) -> None:
    backup = path.with_name(path.name + BACKUP_SUFFIX)
    if path.exists() and not backup.exists():
        shutil.copy2(path, backup)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".sextant-tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def _json_entry(tool: Tool, command: Path, env: dict[str, str]) -> dict[str, Any]:
    entry: dict[str, Any] = {"command": str(command), "args": []}
    if tool.name != "Claude Desktop":  # the others read the transport from "type"
        entry = {"type": "stdio", **entry}
    if env:
        entry["env"] = env
    return entry


class Unreadable(Exception):
    """The file exists but is not something this can change safely."""


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise Unreadable(f"{path} is not plain JSON ({e.msg})") from e
    if not isinstance(data, dict):
        raise Unreadable(f"{path} does not hold a JSON object")
    return data


def _set_json(path: Path, key: str, entry: dict[str, Any] | None) -> bool:
    """Put `entry` under data[key][NAME], or remove it when None. True if changed."""
    data = _load_json(path)
    servers = data.get(key)
    if servers is None:
        servers = {}
    if not isinstance(servers, dict):
        raise Unreadable(f"{path}: '{key}' is not a JSON object")
    if entry is None:
        if NAME not in servers:
            return False
        del servers[NAME]
    else:
        if servers.get(NAME) == entry:
            return False
        servers[NAME] = entry
    data[key] = servers
    _backup(path)
    _write(path, json.dumps(data, indent=2) + "\n")
    return True


_TABLE = re.compile(r"^\s*\[\[?\s*([^\]]+?)\s*\]\]?\s*(#.*)?$")


def _is_ours(header: str) -> bool:
    parts = [p.strip().strip('"').strip("'") for p in header.split(".")]
    return len(parts) >= 2 and parts[0] == "mcp_servers" and parts[1] == NAME


def _without_ours(text: str) -> str:
    kept: list[str] = []
    skipping = False
    for line in text.splitlines():
        table = _TABLE.match(line)
        if table:
            skipping = _is_ours(table.group(1))
        if not skipping:
            kept.append(line)
    while kept and not kept[-1].strip():
        kept.pop()
    return "\n".join(kept)


def _toml_block(command: Path, env: dict[str, str]) -> str:
    lines = [
        f"[mcp_servers.{NAME}]",
        f"command = {json.dumps(str(command))}",
        "args = []",
        "startup_timeout_sec = 120",
    ]
    if env:
        pairs = ", ".join(f"{k} = {json.dumps(v)}" for k, v in env.items())
        lines.append(f"env = {{ {pairs} }}")
    return "\n".join(lines)


def _set_toml(path: Path, command: Path | None, env: dict[str, str]) -> bool:
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    try:
        tomllib.loads(old)
    except tomllib.TOMLDecodeError as e:
        raise Unreadable(f"{path} does not parse as TOML ({e})") from e
    base = _without_ours(old)
    if command is None:
        new = base + "\n" if base else ""
    else:
        new = (base + "\n\n" if base else "") + _toml_block(command, env) + "\n"
    if new == old:
        return False
    tomllib.loads(new)  # never write a file the tool could not read
    _backup(path)
    _write(path, new)
    return True


def connect(tool: Tool, command: Path, env: dict[str, str]) -> bool:
    if tool.shape == "toml":
        return _set_toml(tool.config, command, env)
    key = tool.shape.split(":", 1)[1]
    return _set_json(tool.config, key, _json_entry(tool, command, env))


def disconnect(tool: Tool) -> bool:
    if not tool.config.exists():
        return False
    if tool.shape == "toml":
        return _set_toml(tool.config, None, {})
    return _set_json(tool.config, tool.shape.split(":", 1)[1], None)


def manual_lines(tool: Tool, command: Path, env: dict[str, str]) -> str:
    """What to paste by hand when the file cannot be changed safely."""
    if tool.shape == "toml":
        return _toml_block(command, env)
    key = tool.shape.split(":", 1)[1]
    return json.dumps({key: {NAME: _json_entry(tool, command, env)}}, indent=2)


# --- the folder ---------------------------------------------------------------


def count_documents(folder: Path, stop_at: int = LARGE_FOLDER + 1) -> int:
    """Documents sextant would index under `folder`, counting up to `stop_at`."""
    from sextant.vector_db.folder import SUPPORTED

    found = 0
    stack = [folder]
    while stack:
        here = stack.pop()
        try:
            entries = list(os.scandir(here))
        except OSError:
            continue
        for entry in entries:
            if entry.name.startswith("."):
                continue
            if entry.is_dir(follow_symlinks=False):
                stack.append(Path(entry.path))
            elif Path(entry.name).suffix.lower() in SUPPORTED:
                found += 1
                if found >= stop_at:
                    return found
    return found


def _ask(prompt: str, read: Callable[[], str], out: TextIO) -> str:
    out.write(prompt)
    out.flush()
    try:
        return read().strip()
    except EOFError:
        return ""


def choose_folder(
    given: str | None, interactive: bool, read: Callable[[], str], out: TextIO
) -> Path | None:
    """The folder to search, from `--folder` or a question; None means none."""
    while True:
        raw = given
        if raw is None:
            if not interactive:
                return None
            out.write(
                "\nWhich folder should sextant search? Type or drag a folder here "
                "(PDF, text or Markdown files).\n"
            )
            raw = _ask("Folder (Enter to skip for now): ", read, out)
            if not raw:
                return None
        folder = Path(raw.strip().strip("'\"")).expanduser()
        if not folder.is_dir():
            out.write(f"  {folder} is not a folder.\n")
            if given is not None or not interactive:
                raise SystemExit(2)
            continue
        count = count_documents(folder)
        if count > LARGE_FOLDER:
            out.write(
                f"  {folder} holds more than {LARGE_FOLDER} documents. The first "
                "index will take a long time and every AI tool here shares the "
                "library. A smaller folder is usually better.\n"
            )
            if interactive and given is None:
                if _ask("  Use it anyway? [y/N] ", read, out).lower() not in ("y", "yes"):
                    continue
        else:
            out.write(f"  {count} document{'s' if count != 1 else ''} found in {folder}.\n")
        return folder.resolve()


# --- the commands ---------------------------------------------------------------


def _parse(args: list[str]) -> tuple[str | None, bool]:
    folder: str | None = None
    yes = False
    it = iter(args)
    for arg in it:
        if arg in ("--yes", "-y"):
            yes = True
        elif arg == "--folder":
            folder = next(it, None)
            if folder is None:
                raise SystemExit("--folder needs a path")
        elif arg.startswith("--folder="):
            folder = arg.split("=", 1)[1]
        else:
            raise SystemExit(f"unknown option {arg!r}; use --folder PATH and --yes")
    return folder, yes


def install(
    args: list[str],
    out: TextIO | None = None,
    read: Callable[[], str] = input,
    home: Path | None = None,
    system: str | None = None,
    command: Path | None = None,
) -> int:
    from sextant import __version__
    from sextant.vector_db import setup

    out = out or sys.stdout
    given, yes = _parse(args)
    interactive = not yes and sys.stdin is not None and sys.stdin.isatty()
    command = command or server_command()

    out.write(f"sextant {__version__}: install\n")
    folder = choose_folder(given, interactive, read, out)
    env = {"SEXTANT_FOLDER": str(folder)} if folder else {}
    if folder:
        os.environ["SEXTANT_FOLDER"] = str(folder)
    out.write("\n")
    if setup.setup(out) != 0:
        out.write("\nNot connected to any tool yet: fix the line above, then run this again.\n")
        return 1

    if is_temporary(command):
        out.write(
            f"\n{setup.NOTE}This sextant runs from a temporary cache ({command}). "
            "Install it to keep with the one-line installer in the README, then run "
            "this again.\n"
        )
        return 1

    found = [t for t in tools(home, system) if t.present]
    out.write("\n")
    if not found:
        out.write(
            "No AI tool found on this computer (looked for Claude Code, Claude "
            "Desktop, Codex, VS Code and Cursor). Install one, then run this again:\n"
            f"  {command} --install\n"
        )
        return 0
    out.write("AI tools found: " + ", ".join(t.name for t in found) + "\n")
    if interactive and _ask("Connect sextant to them? [Y/n] ", read, out).lower() in ("n", "no"):
        out.write("Nothing changed.\n")
        return 0

    connected: list[str] = []
    for tool in found:
        if tool.note:
            out.write(f"{setup.NOTE}{tool.name}: skipped, {tool.note}.\n")
            continue
        try:
            changed = connect(tool, command, env)
        except (Unreadable, OSError) as e:
            out.write(
                f"{setup.FIX}{tool.name}: {e}. Add this to {tool.config} yourself:\n"
                + manual_lines(tool, command, env)
                + "\n"
            )
            continue
        state = "connected" if changed else "already connected"
        out.write(f"{setup.OK}{tool.name}: {state} ({tool.config})\n")
        connected.append(tool.name)

    if connected:
        out.write(
            "\nDone. Quit and reopen " + ", ".join(connected) + ", then ask: "
            "\"search my documents for ...\".\n"
        )
        if "Codex" in connected:
            out.write("In the ChatGPT app, sextant works inside Codex tasks, not plain chat.\n")
    if shutil.which(command.name) is None:
        out.write(f"To run sextant yourself (--doctor, --remove), use: {command}\n")
    return 0


def remove(home: Path | None = None, system: str | None = None,
           out: TextIO | None = None) -> int:
    from sextant.vector_db import setup

    out = out or sys.stdout
    any_removed = False
    for tool in tools(home, system):
        try:
            if disconnect(tool):
                out.write(f"{setup.OK}{tool.name}: sextant removed ({tool.config})\n")
                any_removed = True
        except (Unreadable, OSError) as e:
            out.write(f"{setup.FIX}{tool.name}: {e}; remove the '{NAME}' entry yourself.\n")
    if not any_removed:
        out.write("sextant was not connected to any tool here.\n")
    out.write(
        "Your library and the downloaded models are kept. To remove sextant itself: "
        "uv tool uninstall sextant-kb\n"
    )
    return 0

