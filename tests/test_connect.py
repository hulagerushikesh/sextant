"""`sextant-kb --install` / `--remove`: sextant added to each AI tool's own file.

Every test points `home` at a temporary directory: nothing here may touch the
real settings of the machine running the suite.
"""

from __future__ import annotations

import io
import json
import tomllib
from pathlib import Path

import pytest

from sextant.vector_db import connect, setup

COMMAND = Path("/opt/sextant/bin/sextant-kb")


def _home(tmp_path: Path, *tools: str) -> Path:
    home = tmp_path / "home"
    app = home / "Library" / "Application Support"
    made = {
        "claude-code": home / ".claude",
        "desktop": app / "Claude",
        "codex": home / ".codex",
        "vscode": app / "Code" / "User",
        "cursor": home / ".cursor",
    }
    for name in tools:
        made[name].mkdir(parents=True, exist_ok=True)
    home.mkdir(exist_ok=True)
    return home


def _tool(home: Path, name: str) -> connect.Tool:
    return next(t for t in connect.tools(home, "darwin") if t.name == name)


class TestFindingTools:
    def test_only_the_tools_on_the_computer_are_present(self, tmp_path):
        home = _home(tmp_path, "codex", "vscode")
        present = [t.name for t in connect.tools(home, "darwin") if t.present]
        assert present == ["Codex", "VS Code"]

    def test_desktop_with_the_bundle_is_skipped_not_doubled(self, tmp_path):
        home = _home(tmp_path, "desktop")
        ext = home / "Library/Application Support/Claude/Claude Extensions"
        (ext / "local.mcpb.someone.sextant").mkdir(parents=True)
        assert "mcpb" in _tool(home, "Claude Desktop").note

    def test_windows_paths_come_from_appdata(self, tmp_path, monkeypatch):
        monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
        desktop = next(t for t in connect.tools(tmp_path, "win32") if t.name == "Claude Desktop")
        assert desktop.config == tmp_path / "Roaming" / "Claude" / "claude_desktop_config.json"


class TestJsonFiles:
    def test_other_servers_are_kept_and_a_backup_made(self, tmp_path):
        home = _home(tmp_path, "cursor")
        tool = _tool(home, "Cursor")
        tool.config.write_text(json.dumps({"mcpServers": {"other": {"command": "x"}}}))
        assert connect.connect(tool, COMMAND, {"SEXTANT_FOLDER": "/notes"})
        data = json.loads(tool.config.read_text())
        assert data["mcpServers"]["other"] == {"command": "x"}
        assert data["mcpServers"]["sextant"] == {
            "type": "stdio", "command": str(COMMAND), "args": [],
            "env": {"SEXTANT_FOLDER": "/notes"},
        }
        backup = tool.config.with_name("mcp.json.before-sextant")
        assert json.loads(backup.read_text()) == {"mcpServers": {"other": {"command": "x"}}}

    def test_a_second_run_changes_nothing(self, tmp_path):
        tool = _tool(_home(tmp_path, "vscode"), "VS Code")
        assert connect.connect(tool, COMMAND, {})
        before = tool.config.read_text()
        assert not connect.connect(tool, COMMAND, {})
        assert tool.config.read_text() == before
        assert "servers" in json.loads(before)

    def test_desktop_entries_have_no_type(self, tmp_path):
        tool = _tool(_home(tmp_path, "desktop"), "Claude Desktop")
        connect.connect(tool, COMMAND, {})
        assert "type" not in json.loads(tool.config.read_text())["mcpServers"]["sextant"]

    def test_a_file_with_comments_is_left_alone(self, tmp_path):
        tool = _tool(_home(tmp_path, "vscode"), "VS Code")
        original = '// mine\n{"servers": {}}\n'
        tool.config.write_text(original)
        with pytest.raises(connect.Unreadable):
            connect.connect(tool, COMMAND, {})
        assert tool.config.read_text() == original


OLD_CODEX = """model = "gpt-5"

[mcp_servers.sextant]
command = "/old/uvx"
args = ["--from", "sextant-kb>=0.11.1", "sextant-kb"]

[mcp_servers.sextant.env]
SEXTANT_FOLDER = "~/old"

[mcp_servers.other]
command = "other"
"""


class TestCodexToml:
    def test_an_old_entry_is_replaced_and_the_rest_kept(self, tmp_path):
        tool = _tool(_home(tmp_path, "codex"), "Codex")
        tool.config.write_text(OLD_CODEX)
        assert connect.connect(tool, COMMAND, {"SEXTANT_FOLDER": "/notes"})
        data = tomllib.loads(tool.config.read_text())
        assert data["model"] == "gpt-5"
        assert data["mcp_servers"]["other"] == {"command": "other"}
        assert data["mcp_servers"]["sextant"] == {
            "command": str(COMMAND), "args": [], "startup_timeout_sec": 120,
            "env": {"SEXTANT_FOLDER": "/notes"},
        }
        assert tool.config.read_text().count("[mcp_servers.sextant") == 1

    def test_windows_paths_survive_toml(self, tmp_path):
        tool = _tool(_home(tmp_path, "codex"), "Codex")
        win = Path(r"C:\Users\a b\.local\bin\sextant-kb.exe")
        connect.connect(tool, win, {"SEXTANT_FOLDER": r"C:\Notes"})
        data = tomllib.loads(tool.config.read_text())["mcp_servers"]["sextant"]
        assert data["command"] == str(win)
        assert data["env"]["SEXTANT_FOLDER"] == r"C:\Notes"

    def test_remove_takes_only_sextant_out(self, tmp_path):
        tool = _tool(_home(tmp_path, "codex"), "Codex")
        tool.config.write_text(OLD_CODEX)
        assert connect.disconnect(tool)
        data = tomllib.loads(tool.config.read_text())
        assert "sextant" not in data["mcp_servers"]
        assert data["mcp_servers"]["other"] == {"command": "other"}

    def test_a_broken_file_is_left_alone(self, tmp_path):
        tool = _tool(_home(tmp_path, "codex"), "Codex")
        tool.config.write_text("this is = = not toml")
        with pytest.raises(connect.Unreadable):
            connect.connect(tool, COMMAND, {})
        assert tool.config.read_text() == "this is = = not toml"


class TestTheFolder:
    def test_a_large_folder_is_warned_about(self, tmp_path, monkeypatch):
        monkeypatch.setattr(connect, "LARGE_FOLDER", 3)
        for i in range(5):
            (tmp_path / f"n{i}.md").write_text("x")
        out = io.StringIO()
        assert connect.choose_folder(str(tmp_path), False, lambda: "", out) == tmp_path.resolve()
        assert "more than 3 documents" in out.getvalue()

    def test_hidden_folders_are_not_counted(self, tmp_path):
        (tmp_path / ".git").mkdir()
        (tmp_path / ".git" / "a.md").write_text("x")
        (tmp_path / "b.pdf").write_text("x")
        assert connect.count_documents(tmp_path) == 1

    def test_a_missing_folder_stops_the_install(self, tmp_path):
        with pytest.raises(SystemExit):
            connect.choose_folder(str(tmp_path / "nope"), False, lambda: "", io.StringIO())

    def test_asked_folder_is_used(self, tmp_path):
        answers = iter([str(tmp_path)])
        got = connect.choose_folder(None, True, lambda: next(answers), io.StringIO())
        assert got == tmp_path.resolve()


class TestInstall:
    @pytest.fixture(autouse=True)
    def _ready(self, monkeypatch):
        monkeypatch.setattr(setup, "setup", lambda out=None: 0)
        monkeypatch.delenv("SEXTANT_FOLDER", raising=False)

    def test_every_tool_found_is_connected(self, tmp_path, monkeypatch):
        home = _home(tmp_path, "codex", "vscode", "claude-code")
        notes = tmp_path / "notes"
        notes.mkdir()
        out = io.StringIO()
        code = connect.install(["--folder", str(notes), "--yes"], out=out, home=home,
                               system="darwin", command=COMMAND)
        assert code == 0, out.getvalue()
        codex = tomllib.loads((home / ".codex/config.toml").read_text())
        assert codex["mcp_servers"]["sextant"]["env"] == {"SEXTANT_FOLDER": str(notes.resolve())}
        vscode = json.loads((home / "Library/Application Support/Code/User/mcp.json").read_text())
        assert vscode["servers"]["sextant"]["command"] == str(COMMAND)
        claude = json.loads((home / ".claude.json").read_text())
        assert claude["mcpServers"]["sextant"]["command"] == str(COMMAND)
        assert "Quit and reopen Claude Code, Codex, VS Code" in out.getvalue()

    def test_nothing_is_connected_when_setup_fails(self, tmp_path, monkeypatch):
        monkeypatch.setattr(setup, "setup", lambda out=None: 1)
        home = _home(tmp_path, "codex")
        code = connect.install(["--yes"], out=io.StringIO(), home=home, system="darwin",
                               command=COMMAND)
        assert code == 1
        assert not (home / ".codex/config.toml").exists()

    def test_a_temporary_uvx_copy_is_not_written_anywhere(self, tmp_path):
        home = _home(tmp_path, "codex")
        temp = Path("/Users/a/.cache/uv/archive-v0/abc/bin/sextant-kb")
        assert connect.install(["--yes"], out=io.StringIO(), home=home, system="darwin",
                               command=temp) == 1
        assert not (home / ".codex/config.toml").exists()

    def test_no_tools_says_what_to_do(self, tmp_path):
        out = io.StringIO()
        assert connect.install(["--yes"], out=out, home=_home(tmp_path), system="darwin",
                               command=COMMAND) == 0
        assert "No AI tool found" in out.getvalue()

    def test_remove_undoes_install(self, tmp_path):
        home = _home(tmp_path, "codex", "cursor")
        connect.install(["--yes"], out=io.StringIO(), home=home, system="darwin",
                        command=COMMAND)
        out = io.StringIO()
        connect.remove(home, "darwin", out)
        assert "sextant" not in tomllib.loads((home / ".codex/config.toml").read_text()).get(
            "mcp_servers", {})
        assert json.loads((home / ".cursor/mcp.json").read_text())["mcpServers"] == {}

    def test_the_server_command_runs_it(self, monkeypatch):
        from sextant.vector_db import server

        seen: list[list[str]] = []

        def install(args: list[str]) -> int:
            seen.append(args)
            return 0

        monkeypatch.setattr(connect, "install", install)
        monkeypatch.setattr("sys.argv", ["sextant-kb", "--install", "--yes"])
        with pytest.raises(SystemExit):
            server.main()
        assert seen == [["--yes"]]


class TestTheInstallScripts:
    """The README's two lines run these; they must ask for a release that has --install."""

    ROOT = Path(__file__).resolve().parents[1]

    def test_both_scripts_ask_for_a_release_with_install(self):
        import re

        version = tomllib.loads((self.ROOT / "pyproject.toml").read_text())["project"]["version"]
        current = tuple(int(n) for n in version.split("."))
        for name in ("install.sh", "install.ps1"):
            text = (self.ROOT / name).read_text()
            (floor,) = set(re.findall(r"sextant-kb>=([0-9.]+)", text))
            wanted = tuple(int(n) for n in floor.split("."))
            assert (0, 14, 0) <= wanted <= current, f"{name} asks for {floor}"
            assert "--install" in text and "uv tool install" in text

    def test_both_scripts_keep_tokenizers_below_the_release_that_broke_search(self):
        for name in ("install.sh", "install.ps1"):
            text = (self.ROOT / name).read_text()
            assert '--with "tokenizers<1"' in text, f"{name} would install tokenizers 1.0"

    def test_the_readme_lines_fetch_the_scripts_from_the_latest_release(self):
        readme = (self.ROOT / "README.md").read_text()
        base = "https://github.com/hulagerushikesh/sextant/releases/latest/download/"
        assert f"curl -LsSf {base}install.sh | sh" in readme
        assert f"irm {base}install.ps1 | iex" in readme
