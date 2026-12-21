"""Bundle check: unpack a Claude Desktop bundle the way the app does, start
the server exactly as its manifest says, and search.

    python .github/bundle_check.py <bundle.mcpb> <folder>

The bundle is unpacked into a folder whose name has a space in it, like
Claude Desktop's `Claude Extensions`, and on a Mac with every file at mode
600, as the app did in 2026-11. The command, arguments and settings come from
`manifest.json` with `${__dirname}` and `${user_config.*}` filled in. The
model cache points at an empty folder and the hub is told to stay offline, so
the check fails if the bundle needs to download a model on its first start.
It also checks the tools carry titles, the check prompt is offered, and the
icon the manifest names is a PNG inside the bundle.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

from install_check import _check
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def _fill(value: str, here: Path, user: dict[str, str]) -> str:
    value = value.replace("${__dirname}", str(here))
    for key, given in user.items():
        value = value.replace("${user_config." + key + "}", given)
    return value


def unpack(bundle: Path, into: Path) -> Path:
    here = into / "Claude Extensions" / "local.mcpb.sextant"
    with zipfile.ZipFile(bundle) as archive:
        archive.extractall(here)
    if os.name == "posix":
        for path in here.rglob("*"):
            if path.is_file():
                path.chmod(0o600)
    return here


async def _labels(command: str, args: list[str], env: dict[str, str]) -> None:
    params = StdioServerParameters(command=command, args=args, env=env)
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        untitled = [t.name for t in (await session.list_tools()).tools if not t.title]
        if untitled:
            raise SystemExit(f"tools without a title: {untitled}")
        prompts = [p.name for p in (await session.list_prompts()).prompts]
        if "check-sextant" not in prompts:
            raise SystemExit(f"the check prompt is not offered: {prompts}")
    print("titles and the check prompt are there")


def main() -> None:
    bundle, folder = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    wanted = sum(1 for p in folder.iterdir() if p.suffix in {".md", ".txt", ".pdf"})
    with tempfile.TemporaryDirectory() as tmp:
        here = unpack(bundle, Path(tmp))
        manifest = json.loads((here / "manifest.json").read_text())
        icon = here / manifest["icon"]
        if not icon.is_file() or icon.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            raise SystemExit(f"the manifest names {manifest['icon']!r}, and no PNG is there")
        print(f"icon {manifest['icon']} is there")
        user = {"folder": str(folder), "ocr_languages": "eng"}
        config = manifest["server"]["mcp_config"]
        command = _fill(config["command"], here, user)
        args = [_fill(a, here, user) for a in config.get("args", [])]
        env = {k: _fill(v, here, user) for k, v in config.get("env", {}).items()}
        empty_cache = Path(tmp) / "empty-cache"
        env |= {"HF_HOME": str(empty_cache), "HF_HUB_OFFLINE": "1"}
        print(f"starting {command} {args}")
        full_env = {**os.environ, **env}
        asyncio.run(_labels(command, args, full_env))
        asyncio.run(_check(folder, Path(tmp) / "chroma_db", wanted, command, args, env))
    print("bundle check passed")


if __name__ == "__main__":
    main()
