"""Print the command the one-line installer wrote into Codex's settings.

Cursor's settings must name the same one. Whatever this prints is what an AI
tool would start, so it is what `install_check.py` starts.
"""

from __future__ import annotations

import json
import tomllib
from pathlib import Path


def main() -> None:
    home = Path.home()
    codex = tomllib.loads((home / ".codex" / "config.toml").read_text())["mcp_servers"]["sextant"]
    cursor = json.loads((home / ".cursor" / "mcp.json").read_text())["mcpServers"]["sextant"]
    if cursor["command"] != codex["command"]:
        raise SystemExit(f"two tools were given different commands: {cursor} and {codex}")
    print(codex["command"])


if __name__ == "__main__":
    main()
