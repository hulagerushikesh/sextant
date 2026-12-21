"""What `pip install sextant-kb` puts on somebody else's machine.

Nothing in this repository had ever built a wheel. Every check was run
against an editable install, which resolves a directory on disk and so
cannot see the three things a wheel decides:

1. **Which packages are in it.** The hand-written `packages` list named
   four and omitted `tools.vector_db.ann`, so every wheel it would have
   produced was missing the index implementations. Item 21's shape -- a
   list mirroring the tree by hand falls behind the tree silently -- in
   the one file where falling behind ships.

2. **What top level it lands in.** Until 0.9.0 the import packages were
   `tools`, `mcp_server` and `eval`. All three are *already distributions
   on PyPI*, so a release would have dropped three squatted generic names
   into every installer's `site-packages`. A name that is fine inside a
   checkout is not fine inside everybody else's.

3. **What it drags in.** The knowledge base is the part other people want;
   the FastAPI agent server is not. If `fastapi` is a base dependency then
   mounting this in Claude Desktop installs a web framework that is never
   started.

These run offline and in a second. The wheel is also built and launched
by hand -- see `planning/PROGRESS.md` for the measurement -- but a check
that needs a two-gigabyte download is a check nobody runs.
"""

from __future__ import annotations

import ast
import pathlib
import re
import tomllib
from fnmatch import fnmatch

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "sextant"
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())

# Needs a network service or an API key, so it may not be a base dependency
# and may not be imported at module level by anything the subprocess loads.
EXTRA_ONLY = {"fastapi", "uvicorn", "google", "faiss"}


def _module_name(path: pathlib.Path) -> str:
    rel = path.relative_to(ROOT).with_suffix("")
    parts = rel.parts[:-1] if rel.name == "__init__" else rel.parts
    return ".".join(parts)


def _imports(path: pathlib.Path, *, module_level_only: bool) -> set[str]:
    """Top-level package names imported by `path`.

    `module_level_only` keeps the distinction the whole file turns on: an
    import inside a function runs when that function is called, so it is a
    dependency of a feature. An import at module level runs on `import`, so
    it is a dependency of the package.
    """
    tree = ast.parse(path.read_text())
    nodes = tree.body if module_level_only else ast.walk(tree)
    found: set[str] = set()
    for node in nodes:
        if isinstance(node, ast.Import):
            found.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            found.add(node.module.split(".")[0])
    return found


def _closure(entry: str) -> set[str]:
    """Every module in this package that importing `entry` would load."""
    seen: set[str] = set()
    stack = [entry]
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        path = ROOT / (name.replace(".", "/") + ".py")
        if not path.exists():
            path = ROOT / name.replace(".", "/") / "__init__.py"
            if not path.exists():
                continue
        seen.add(name)
        tree = ast.parse(path.read_text())
        for node in tree.body:
            if isinstance(node, ast.Import):
                stack.extend(a.name for a in node.names if a.name.startswith("sextant"))
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                if node.module.startswith("sextant"):
                    stack.append(node.module)
                    stack.extend(f"{node.module}.{a.name}" for a in node.names)
    return seen


class TestTheWheelCarriesTheWholeTree:
    def test_every_package_in_the_tree_is_found(self):
        """Found, not listed -- and the found set must be the real one."""
        on_disk = {
            _module_name(p / "__init__.py")
            for p in [PACKAGE, *PACKAGE.rglob("*")]
            if p.is_dir() and (p / "__init__.py").exists()
        }
        include = PYPROJECT["tool"]["setuptools"]["packages"]["find"]["include"]
        assert include == ["sextant*"], include
        # The directories the discarded hand-written list would have missed.
        assert "sextant.vector_db.ann" in on_disk
        assert {"sextant", "sextant.vector_db", "sextant.mcp_server", "sextant.eval"} <= on_disk

    def test_nothing_is_published_under_a_generic_top_level_name(self):
        """`tools`, `eval` and `mcp-server` are all taken on PyPI.

        The claim is about what the wheel *publishes*, not what exists:
        `tests/` is a package in this tree and must stay out of it.
        """
        include = PYPROJECT["tool"]["setuptools"]["packages"]["find"]["include"]
        tops = {
            p.name
            for p in ROOT.iterdir()
            if p.is_dir() and (p / "__init__.py").exists() and not p.name.startswith(".")
        }
        published = {t for t in tops if any(fnmatch(t, pattern) for pattern in include)}
        assert published == {"sextant"}, f"a second published top level: {published}"
        assert "tests" in tops and "tests" not in published
        assert not ({"tools", "eval", "mcp_server"} & tops), "a name PyPI already has"


class TestTheBaseInstallIsAKnowledgeBase:
    def test_the_web_framework_is_an_extra(self):
        base = " ".join(PYPROJECT["project"]["dependencies"])
        extras = PYPROJECT["project"]["optional-dependencies"]
        for name in ("fastapi", "uvicorn"):
            assert name not in base, f"{name} is a base dependency"
            assert name in " ".join(extras["app"]), f"{name} is in no extra"

    def test_tokenizers_stays_below_the_release_that_removed_what_search_calls(self):
        """tokenizers 1.0.0 (2026-12-15) has no `enable_truncation`; a fresh
        install with it failed at the first search."""
        (wanted,) = [d for d in PYPROJECT["project"]["dependencies"] if d.startswith("tokenizers")]
        assert "<1" in wanted.replace(" ", ""), wanted
        source = (ROOT / "sextant" / "vector_db" / "onnx_models.py").read_text()
        assert "enable_truncation" in source, "the pin's reason is gone; recheck it"

    def test_the_model_client_is_an_extra(self):
        base = " ".join(PYPROJECT["project"]["dependencies"])
        extras = PYPROJECT["project"]["optional-dependencies"]
        assert "google-genai" not in base
        assert "google-genai" in " ".join(extras["gen"])

    def test_nothing_the_subprocess_loads_needs_an_extra(self):
        """The claim behind the split, checked at the import graph.

        `summaries.py` imports `google.genai` *inside* the function that
        needs it and raises `SummariesUnavailable` naming the extra, which
        is why a base install can ingest text. Move that import to the top
        and the base install stops starting -- with no other symptom, and
        only on a machine that is not this one.
        """
        closure = _closure("sextant.vector_db.server")
        assert len(closure) >= 10, f"the scan found only {closure}"
        offenders = {}
        for name in sorted(closure):
            path = ROOT / (name.replace(".", "/") + ".py")
            if not path.exists():
                continue
            bad = _imports(path, module_level_only=True) & EXTRA_ONLY
            if bad:
                offenders[name] = sorted(bad)
        assert not offenders, f"loaded by `sextant-kb`, installed only by an extra: {offenders}"

    def test_the_lazy_import_is_still_lazy(self):
        """Anti-vacuity for the test above: the name is imported somewhere."""
        summaries = PACKAGE / "vector_db" / "summaries.py"
        assert "google" in _imports(summaries, module_level_only=False)
        assert "google" not in _imports(summaries, module_level_only=True)


class TestEveryConsoleScriptResolves:
    @pytest.mark.parametrize("script", sorted(PYPROJECT["project"]["scripts"]))
    def test_the_entry_point_names_something_that_exists(self, script):
        """A rename breaks these silently: the console script is generated at
        install time and nothing imports it, so `sextant-kb` keeps existing
        as a file on PATH and fails only when somebody runs it."""
        target = PYPROJECT["project"]["scripts"][script]
        module_name, _, attribute = target.partition(":")
        path = ROOT / (module_name.replace(".", "/") + ".py")
        assert path.exists(), f"{script} -> {module_name}, which is not a module"
        tree = ast.parse(path.read_text())
        defined = {
            n.name
            for n in tree.body
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)
        }
        assert attribute in defined, f"{script} -> {target}, which does not exist"


class TestTheTreeShapeIsKnownInOnePlace:
    """Four modules answered "where is the root?" with their own `parents[N]`.

    Moving three packages one level down in 0.9.0 broke two of them and
    left two right, and the suite only caught it because a *different*
    copy disagreed -- `observability.py`, whose own docstring says two
    defaults for one location "is exactly the kind of drift this
    repository keeps paying for". It was one of the two that broke.
    """

    def test_only_settings_computes_the_root(self):
        offenders = []
        for path in sorted(PACKAGE.rglob("*.py")):
            if path == PACKAGE / "settings.py":
                continue
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if line.lstrip().startswith("#"):
                    continue
                if "parents[" in line or ".parent.parent" in line:
                    offenders.append(f"{path.relative_to(ROOT)}:{number}")
        assert not offenders, f"computes the tree's shape by hand: {offenders}"

    def test_an_installed_package_does_not_store_documents_in_site_packages(self, tmp_path):
        """No `pyproject.toml` beside the package means no checkout."""
        from sextant import settings

        assert settings.repo_root() == ROOT
        assert settings.default_store() == ROOT / "chroma_db"
        # The installed case, driven through the one function that decides it.
        package = tmp_path / "sextant"
        package.mkdir()
        (package / "settings.py").write_text((PACKAGE / "settings.py").read_text())
        (package / "__init__.py").write_text("")
        import subprocess
        import sys

        result = subprocess.run(
            [sys.executable, "-c", "from sextant import settings; print(settings.repo_root())"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            env={"PATH": "/usr/bin:/bin", "PYTHONPATH": str(tmp_path)},
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == "None", result.stdout


class TestTheVersionIsNotWrittenTwice:
    """`MCPServer(version=...)` was the literal `"0.4.0"`.

    The project was on 0.8.7. That string is what an MCP client shows the
    person who mounted this server, so for five releases every Claude
    Desktop listing it was wrong -- and nothing could notice, because the
    only other copy of the number lives in `pyproject.toml` and nothing
    compared them. Found by building a wheel and launching it, which is
    also the only way it could have been found.
    """

    def test_the_package_reports_the_distribution_version(self):
        import sextant

        assert sextant.__version__ == PYPROJECT["project"]["version"]

    def test_the_mcp_server_advertises_it_rather_than_a_literal(self):
        from sextant.vector_db.server import mcp

        assert getattr(mcp, "version", None) == PYPROJECT["project"]["version"]

    def test_no_version_literal_is_left_in_the_package(self):
        """A second copy is how the first one fell behind."""
        pattern = re.compile(r'version\s*=\s*["\']\d+\.\d+')
        offenders = [
            f"{path.relative_to(ROOT)}:{number}"
            for path in sorted(PACKAGE.rglob("*.py"))
            for number, line in enumerate(path.read_text().splitlines(), 1)
            if pattern.search(line)
        ]
        assert not offenders, f"a hand-written version: {offenders}"


class TestEveryModulePathOutsidePythonResolves:
    """A rename leaves these pointing nowhere and nothing notices.

    `start_all_services.sh` is the entry point the README hands a
    newcomer, and 0.9.0 moved the module it launches. The shell string
    `uvicorn sextant.mcp_server.main:app` is not Python, so no import
    error, no type error and no test failure -- the script just stops
    working, for somebody who is running it for the first time. Item 23
    established that it had never been executed; this is the half of it a
    test can hold.
    """

    @staticmethod
    def _resolves(target: str) -> bool:
        module_name, _, attribute = target.partition(":")
        path = ROOT / (module_name.replace(".", "/") + ".py")
        if not path.exists():
            return False
        tree = ast.parse(path.read_text())
        names = {
            node.name
            for node in tree.body
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
        } | {
            t.id
            for node in tree.body
            if isinstance(node, ast.Assign)
            for t in node.targets
            if isinstance(t, ast.Name)
        }
        return attribute in names

    @pytest.mark.parametrize(
        "source", ["start_all_services.sh", "Dockerfile", ".claude/launch.json"]
    )
    def test_the_launched_module_exists(self, source):
        text = (ROOT / source).read_text()
        targets = set(re.findall(r"\b(sextant[\w.]*:\w+)", text))
        assert targets, f"{source} launches no module -- has the pattern drifted?"
        broken = sorted(t for t in targets if not self._resolves(t))
        assert not broken, f"{source} launches something that does not exist: {broken}"


class TestTheImageInstallsWhatItRuns:
    """The split in `pyproject.toml` is also a claim about the container.

    0.9.0 moved `fastapi`, `uvicorn` and `google-genai` out of the base
    dependencies and into extras, which is the whole point of the base
    install being a knowledge base. The Dockerfile kept `pip install -e .`
    -- so the production image is built without the web framework whose
    server its own `CMD` launches, and the container exits at start with
    `uvicorn: not found`.

    Nothing could see it. The gate installs the `dev` extra, which pulls
    `app`, so every local run has what the image lacks; an image is only
    wrong on the machine that builds one. This holds the seam the way
    item 18 says to: in the far end's language -- what `pip install`
    was actually asked for, against what the `CMD` actually needs.
    """

    DOCKERFILE = (ROOT / "Dockerfile").read_text()

    @staticmethod
    def _requested_extras(text: str) -> set[str]:
        """The extras on the Dockerfile's editable install of this project."""
        # Instructions only. The prose above the line says `pip install -e .`
        # too, and reading the comment instead of the command is how a check
        # of a seam ends up checking the description of the seam.
        code = "\n".join(
            line for line in text.splitlines() if not line.lstrip().startswith("#")
        )
        match = re.search(
            r"""pip install[^\n]*?-e\s+(?P<q>['"]?)\.(?P<extras>\[[^\]]*\])?(?P=q)(?=\s|$)""",
            code,
        )
        assert match, "the Dockerfile no longer installs this project with `pip install -e`"
        inside = (match.group("extras") or "[]")[1:-1]
        return {part.strip() for part in inside.split(",") if part.strip()}

    @staticmethod
    def _provided(extras: set[str]) -> set[str]:
        """Distributions a `pip install .[extras]` resolves to, self-refs included."""
        optional = PYPROJECT["project"].get("optional-dependencies", {})
        names: set[str] = set()
        pending = list(PYPROJECT["project"]["dependencies"])
        seen_extras = set()
        stack = sorted(extras)
        while stack:
            extra = stack.pop()
            if extra in seen_extras:
                continue
            seen_extras.add(extra)
            pending.extend(optional.get(extra, []))
        while pending:
            requirement = pending.pop()
            # `sextant-kb[app]` inside an extra pulls that extra in turn.
            self_ref = re.fullmatch(r"sextant-kb\[([^\]]+)\]", requirement.strip())
            if self_ref:
                for extra in self_ref.group(1).split(","):
                    extra = extra.strip()
                    if extra not in seen_extras:
                        seen_extras.add(extra)
                        pending.extend(optional.get(extra, []))
                continue
            name = re.split(r"[\[<>=!;~ ]", requirement.strip(), maxsplit=1)[0]
            names.add(name.lower().replace("_", "-"))
        return names

    def _needed(self) -> dict[str, str]:
        """Top level -> distribution, for everything the image's CMD needs.

        Resolved through installed metadata rather than a hand-written
        table: a table mapping distributions to their import names is the
        same shape as the `packages` list this file exists because of.
        """
        from importlib.metadata import packages_distributions

        cmd = re.search(r'CMD\s*\[\s*"([^"]+)"', self.DOCKERFILE)
        assert cmd, "the Dockerfile has no exec-form CMD -- has it been rewritten?"
        launched = re.search(r"\b(sextant[\w.]*):\w+", self.DOCKERFILE)
        assert launched, "the Dockerfile launches no module in this package"

        tops = {cmd.group(1)}  # the console script the container runs
        for name in sorted(_closure(launched.group(1))):
            path = ROOT / (name.replace(".", "/") + ".py")
            if path.exists():
                tops |= _imports(path, module_level_only=True)

        mapping = packages_distributions()
        needed = {}
        for top in sorted(tops):
            if top.startswith("sextant"):
                continue
            for dist in mapping.get(top, []):
                needed[top] = dist.lower().replace("_", "-")
        return needed

    def test_the_cmd_can_start_in_the_image_the_dockerfile_builds(self):
        needed = self._needed()
        # Anti-vacuity: the two the 0.9.0 split moved out of the base must
        # be classified, or this test passes by finding nothing.
        assert {"fastapi", "uvicorn"} <= set(needed), (
            f"the scan did not classify the web framework: {sorted(needed)}"
        )
        provided = self._provided(self._requested_extras(self.DOCKERFILE))
        missing = {
            top: dist for top, dist in needed.items() if dist not in provided
        }
        assert not missing, (
            "the image's CMD needs distributions its `pip install` never asks for "
            f"-- the container exits at start: {missing}"
        )

    def test_the_model_client_is_installed_in_the_image(self):
        """The box answers questions; answering needs the `gen` extra.

        Separate from the test above because `summaries.py` imports it
        inside the function, so the import graph cannot see it -- it is a
        dependency of what the deployment is *for*, not of what loads.
        """
        provided = self._provided(self._requested_extras(self.DOCKERFILE))
        assert "google-genai" in provided, (
            "the deployed image could retrieve but never answer: "
            f"`pip install -e .{sorted(self._requested_extras(self.DOCKERFILE))}` "
            f"resolves to {sorted(provided)}"
        )


class TestTheEvalCommandShipsWhatItGrades:
    """A console script is installed everywhere; its inputs were not.

    `sextant-eval` is in `[project.scripts]`, so `pip install sextant-kb`
    puts it on the path -- and 0.9.0 put it there without the corpus, the
    golden set or the baseline, because data files are not packages and
    nothing declared them. In a checkout the files sit beside the module,
    which is the only place anybody had run it.
    """

    def test_every_file_the_harness_opens_is_declared_package_data(self):
        from sextant.eval import harness

        globs = PYPROJECT["tool"]["setuptools"]["package-data"]["sextant.eval"]
        declared = {path for glob in globs for path in harness.EVAL_DIR.glob(glob)}
        corpus = set(harness.CORPUS_DIR.glob("*.md"))
        # Anti-vacuity: an empty corpus would make the subset check pass.
        assert len(corpus) > 10, f"only {len(corpus)} corpus documents found"
        needed = {harness.GOLDEN_PATH, harness.BASELINE_PATH, *corpus}
        missing = sorted(str(path.relative_to(harness.EVAL_DIR)) for path in needed - declared)
        assert not missing, f"`sextant-eval` opens these and no wheel would carry them: {missing}"


class TestTheQuickstartNamesWhatThePackageInstalls:
    """The README's first screen is typed by a stranger, word for word.

    The clean-room run of 2026-11-12 followed it from an empty folder. Two of
    the ways it can go wrong are checkable here: a command the package does
    not install, and a Python floor that is not the package's -- which pip
    reports as "no matching distribution", saying nothing about Python.
    """

    README = ROOT / "README.md"

    def test_every_command_it_names_is_a_console_script(self):
        named = set(re.findall(r"~/sextant/bin/(sextant-[a-z-]+)", self.README.read_text()))
        # Anti-vacuity: a quickstart that stopped naming them would pass.
        assert {"sextant-ingest", "sextant-kb"} <= named, f"the quickstart names only {named}"
        missing = named - set(PYPROJECT["project"]["scripts"])
        assert not missing, f"the README tells a reader to run {missing}, which nothing installs"

    def test_the_python_it_asks_for_is_the_one_the_package_requires(self):
        floor, ceiling = _python_range()
        major, minor = ceiling.split(".")
        newest = f"{major}.{int(minor) - 1}"
        stated = f"Python {floor} to {newest}"
        assert stated in self.README.read_text(), f"the quickstart does not say {stated!r}"


def _python_range() -> tuple[str, str]:
    """The package's Python range as (floor, exclusive ceiling).

    The ceiling is onnxruntime's newest wheel: without it, uv on a newer
    Python (3.15 on a tester's laptop, 2026-11-19) fails to install.
    """
    spec = PYPROJECT["project"]["requires-python"]
    found = re.fullmatch(r">=(3\.\d+),<(3\.\d+)", spec)
    assert found, f"requires-python is no longer a floor and a ceiling: {spec}"
    return found.group(1), found.group(2)


class TestTheOneLineSetupsAgree:
    """Three pasted lines name one package, one command and one setting.

    They are hand-copied into three formats -- a shell line, a JSON argument,
    a JSON file -- so a change to one is a change the others miss.
    """

    README = ROOT / "README.md"

    def _section(self) -> str:
        text = self.README.read_text()
        start = text.index("## By hand, one tool at a time")
        return text[start : text.index("\n## ", start + 1)]

    def _configs(self) -> list[dict]:
        import json
        import tomllib

        section = self._section()
        vscode = re.search(r"--add-mcp '(\{.*\})'", section)
        cursor = re.search(r"```json\n(.*)\n```", section)
        codex = re.search(r"```toml\n(.*?)\n```", section, re.S)
        assert vscode and cursor and codex, "the VS Code, Cursor or Codex setup has moved"
        return [
            json.loads(vscode.group(1)),
            json.loads(cursor.group(1))["mcpServers"]["sextant"],
            tomllib.loads(codex.group(1))["mcp_servers"]["sextant"],
        ]

    def test_every_setup_runs_the_installed_command_with_the_folder_setting(self):
        from sextant import settings

        script = "sextant-kb"
        assert script in PYPROJECT["project"]["scripts"]
        for config in self._configs():
            assert config["command"] == "uvx"
            assert config["args"][-1] == script
            assert list(config["env"]) == [settings.env_name("FOLDER")]

    def test_every_setup_asks_for_the_same_release(self):
        section = self._section()
        asked = set(re.findall(r"sextant-kb>=[0-9.]+", section))
        assert len(asked) == 1, f"the setups ask for different releases: {asked}"
        (requirement,) = asked
        for config in self._configs():
            assert config["args"][2:4] == ["--from", requirement]

    def test_every_setup_keeps_uv_on_the_python_the_package_supports(self):
        """uvx picks its Python before it reads the package's range, so say it."""
        floor, ceiling = _python_range()
        wanted = f">={floor},<{ceiling}"
        for config in self._configs():
            assert config["args"][:2] == ["--python", wanted]
        shell = re.findall(r"\buvx (.{0,40})", self._section())
        assert len(shell) == 6, f"expected six shell uvx calls, found {shell}"
        for call in shell:
            assert call.startswith(f"--python '{wanted}' --from"), call

    def test_each_shell_line_gets_ready_before_it_registers(self):
        """A first download inside a client's start-up timeout reads as broken.

        `--setup` installs the package and downloads the models in the
        terminal; `--version` (before 0.13) installed only the package.
        """
        lines = [
            line
            for line in self._section().splitlines()
            if line.startswith("uvx ") and " && " in line
        ]
        assert len(lines) == 3, f"expected the Claude Code, Codex and VS Code lines, found {lines}"
        for line in lines:
            assert line.split(" && ")[0].endswith("sextant-kb --setup")

    def test_setup_exists_in_the_release_the_lines_ask_for(self):
        """An older release given `--setup` would start the server and hang."""
        (requirement,) = set(re.findall(r"sextant-kb>=([0-9.]+)", self._section()))
        floor = tuple(int(n) for n in requirement.split("."))
        assert floor >= (0, 13, 0), f"--setup arrived in 0.13.0; the lines ask for {requirement}"
        version = tuple(int(n) for n in PYPROJECT["project"]["version"].split("."))
        assert version >= floor

    def test_version_prints_and_does_not_serve(self, monkeypatch, capsys):
        from sextant.vector_db import server

        def serve(**_: object) -> None:
            raise AssertionError("--version started the server")

        monkeypatch.setattr(server.mcp, "run", serve)
        monkeypatch.setattr("sys.argv", ["sextant-kb", "--version"])
        server.main()
        assert capsys.readouterr().out == f"sextant-kb {PYPROJECT['project']['version']}\n"


class TestTheReadmeIsTrueInsideTheRelease:
    """The README is the package's page on the index, frozen at upload.

    0.9.1's README said "this tree is 0.9.1, not yet published" -- true in
    the checkout the day before, and now on the page of the published 0.9.1,
    where a release cannot be edited. A sentence about whether *this*
    version is out is false in one of the two places it is read, whichever
    way round it is written.
    """

    README = ROOT / "README.md"
    PHRASES = ("not yet published", "unpublished", "this tree is")

    def test_it_does_not_say_whether_its_own_version_is_published(self):
        text = self.README.read_text()
        # Anti-vacuity: the status row this guards must still be there.
        assert "published as `sextant-kb`" in text, "the README's package row has moved"
        said = [phrase for phrase in self.PHRASES if phrase in text]
        assert not said, f"the README states its own release status: {said}"


class TestEveryRelativeDocLinkResolves:
    """The other half of a rename nothing executes.

    0.9.0 moved `eval/` to `sextant/eval/`, which broke thirteen relative
    links across the documentation: `README.md` pointed at a directory
    that no longer existed, and every `../learning/...` link inside
    `sextant/eval/README.md` resolved one level too shallow once the file
    sat a level deeper. A markdown link is not Python either -- nothing
    imports it, nothing type-checks it, and the only reader who finds out
    is the one who clicked it.
    """

    SKIP = {".venv", "node_modules", ".git", "build", "dist", "__pycache__"}

    @staticmethod
    def _docs() -> list[pathlib.Path]:
        return sorted(
            p
            for p in ROOT.rglob("*.md")
            if not set(p.relative_to(ROOT).parts) & TestEveryRelativeDocLinkResolves.SKIP
        )

    def test_no_markdown_link_points_at_a_path_that_is_not_there(self):
        docs = self._docs()
        assert len(docs) > 30, f"the scan found only {len(docs)} documents"
        broken = []
        checked = 0
        for doc in docs:
            for match in re.finditer(r"\]\(([^)\s]+)\)", doc.read_text()):
                target = match.group(1).split("#")[0].strip()
                if not target or target.startswith(("http", "mailto", "#")):
                    continue
                checked += 1
                if not (doc.parent / target).exists():
                    broken.append(f"{doc.relative_to(ROOT)} -> {target}")
        # Anti-vacuity: a regex that stops matching would pass silently.
        assert checked > 100, f"only {checked} relative links found -- has the pattern drifted?"
        assert not broken, f"links to files that do not exist: {broken}"


class TestTheReadmeWorksOnThePackagePage:
    """On the index page a relative link has no repository to resolve against.

    Checked on the 0.9.1 page (2026-11-13): the screenshot and all 13 links
    were dead there while every one worked on GitHub. So the README links
    absolutely, and each absolute link into this repository must still name
    a path that exists, which the relative-link test can no longer see.
    """

    README = ROOT / "README.md"
    REPO = "https://github.com/hulagerushikesh/sextant/"
    RAW = "https://raw.githubusercontent.com/hulagerushikesh/sextant/main/"
    LINK = re.compile(r"\]\(([^)\s]+)\)")

    def _targets(self) -> list[str]:
        return [m.group(1) for m in self.LINK.finditer(self.README.read_text())]

    def test_no_link_or_image_is_relative(self):
        relative = [t for t in self._targets() if not t.startswith(("http", "mailto:", "#"))]
        assert not relative, f"dead on the package page: {relative}"

    def test_every_link_into_the_repository_names_a_path_that_exists(self):
        checked, broken = 0, []
        for target in self._targets():
            url = target.split("#")[0]
            if url.startswith(self.RAW):
                path, want_dir = url[len(self.RAW) :], False
            elif url.startswith(self.REPO + "blob/main/"):
                path, want_dir = url[len(self.REPO + "blob/main/") :], False
            elif url.startswith(self.REPO + "tree/main/"):
                path, want_dir = url[len(self.REPO + "tree/main/") :], True
            else:
                continue
            checked += 1
            where = ROOT / path
            if not (where.is_dir() if want_dir else where.is_file()):
                broken.append(target)
        assert checked >= 10, f"only {checked} repository links found -- has the pattern drifted?"
        assert not broken, f"links to paths that do not exist: {broken}"

    def test_the_screenshot_is_served_raw(self):
        images = re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", self.README.read_text())
        assert images and all(i.startswith(self.RAW) for i in images), images


class TestTheRegistryEntryAgrees:
    """`server.json` is what the official MCP registry lists.

    The registry proves the package is ours by finding `mcp-name: <name>` in
    the README on the index, so the name, the version and the package must
    agree with the files that produce that page, or the listing is refused
    after the release it describes can no longer change.
    """

    ENTRY = ROOT / "server.json"

    @pytest.fixture
    def entry(self) -> dict:
        import json

        return json.loads(self.ENTRY.read_text())

    def test_the_readme_carries_the_name_on_its_own_line(self, entry):
        marker = f"<!-- mcp-name: {entry['name']} -->"
        lines = (ROOT / "README.md").read_text().splitlines()
        assert marker in lines, f"the README must hold the line {marker!r}"

    def test_the_name_is_under_the_owners_github_namespace(self, entry):
        owner = PYPROJECT["project"]["urls"]["Homepage"].rstrip("/").split("/")[-2]
        assert entry["name"].startswith(f"io.github.{owner}/")
        assert entry["repository"]["url"] == PYPROJECT["project"]["urls"]["Homepage"]

    def test_it_lists_this_release_of_this_package(self, entry):
        version = PYPROJECT["project"]["version"]
        (package,) = entry["packages"]
        assert entry["version"] == package["version"] == version
        assert package["registryType"] == "pypi"
        assert package["identifier"] == PYPROJECT["project"]["name"]

    def test_uvx_finds_a_command_named_after_the_package(self, entry):
        """`uvx <identifier>` runs the console script of the same name."""
        (package,) = entry["packages"]
        assert package["runtimeHint"] == "uvx"
        assert package["identifier"] in PYPROJECT["project"]["scripts"]

    def test_the_description_fits_the_registry(self, entry):
        assert 0 < len(entry["description"]) <= 100

    def test_every_setting_it_offers_is_one_the_server_reads(self, entry):
        from sextant import settings

        (package,) = entry["packages"]
        names = [v["name"] for v in package.get("environmentVariables", [])]
        assert names == [settings.env_name("FOLDER")]
