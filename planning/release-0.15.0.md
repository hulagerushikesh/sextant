Search your own documents from Claude Code, Claude Desktop, Codex, VS Code or Cursor, with the file and page of every passage. Searching runs on your computer.

**The easy way:** open the install page, https://hulagerushikesh.github.io/sextant/ — it picks the right file for your computer and shows a short video of the four steps.

## Install

**Claude desktop app, no terminal:** download one file below and double-click it.

- **Mac with Apple silicon (M1 or later): `sextant-0.15.0-macos-arm64.mcpb`** (337 MB). Carries its own Python, libraries and search models; downloads nothing.
- **Windows (64-bit): `sextant-0.15.0-windows-x64.mcpb`** (327 MB). Carries its own Python, libraries and search models; downloads nothing.
- **Any other computer: `sextant-0.15.0.mcpb`** (842 KB). Needs Python 3.11 to 3.14, and downloads the search models (about 180 MB) on its first start.

**Every AI tool, one line:**

Mac or Linux: open Terminal, paste this line and press Enter.

```bash
curl -LsSf https://github.com/hulagerushikesh/sextant/releases/latest/download/install.sh | sh
```

Windows: open PowerShell, paste this line and press Enter.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://github.com/hulagerushikesh/sextant/releases/latest/download/install.ps1 | iex"
```

It asks which folder to search, installs sextant with the Python it needs, downloads the search models once, and adds sextant to every AI tool it finds. `install.sh` and `install.ps1` below are the two installers those lines fetch. You do not need the "Source code" files.

## What is new since 0.14.3

- **The self-test now says what it is not for.** It asks made-up questions about your own documents and reports how often search finds the right passage. We tested whether such questions can also choose search settings, on five public libraries. They could not, so the report now says not to use it for that.
- **The self-test suggests 50 questions instead of 20,** so its score moves less from one run to the next.
- **Scanned pages:** if the server that holds the text-recognition models is busy, sextant now asks again instead of giving up.
- Search is unchanged, and there is nothing to index again.
- **To update:** paste the one line above again, or download the new file for the Claude desktop app and double-click it.

**Tested so far:** the wheel was installed in a fresh environment and searched over MCP; the Mac file was unpacked the way Claude Desktop does and searched offline on a Mac; both one-file installs were built and searched offline on GitHub's Windows and Mac machines. Please [open an issue](https://github.com/hulagerushikesh/sextant/issues) if something does not work for you.


