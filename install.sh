#!/bin/sh
# sextant installer for macOS and Linux.
#
#   curl -LsSf https://github.com/hulagerushikesh/sextant/releases/latest/download/install.sh | sh
#
# 1. Installs uv (astral.sh), which brings its own Python, if it is missing.
# 2. Installs sextant as a command of its own, with Python 3.12.
# 3. Runs `sextant-kb --install`: asks which folder to search, downloads the
#    search models, and adds sextant to every AI tool it finds (Claude Code,
#    Claude Desktop, Codex, VS Code, Cursor).
#
# Options go after `sh -s --`, for example:
#   curl -LsSf .../install.sh | sh -s -- --folder ~/Notes --yes
set -eu

package="${SEXTANT_PACKAGE:-sextant-kb>=0.14.0}"

say() { printf '%s\n' "$*"; }

if ! command -v uv >/dev/null 2>&1; then
    if [ -x "$HOME/.local/bin/uv" ]; then
        PATH="$HOME/.local/bin:$PATH"
    else
        say "Installing uv, which installs sextant and the Python it needs..."
        if command -v curl >/dev/null 2>&1; then
            curl -LsSf https://astral.sh/uv/install.sh | sh
        else
            wget -qO- https://astral.sh/uv/install.sh | sh
        fi
        PATH="$HOME/.local/bin:$PATH"
    fi
    export PATH
fi

say "Installing sextant..."
# tokenizers 1.0 (2026-12-15) removed calls that search makes; 0.14.0 on PyPI
# does not cap it, and a fresh install of it fails at the first search.
uv tool install --upgrade --python 3.12 --with "tokenizers<1" "$package"

sextant="$(uv tool dir --bin)/sextant-kb"
if [ ! -x "$sextant" ]; then
    say "sextant was installed but $sextant is missing. Please report this:"
    say "https://github.com/hulagerushikesh/sextant/issues"
    exit 1
fi

# Piped from curl, this script's input is the script itself: questions are
# read from the terminal instead, when there is one. Tried in a subshell:
# with no terminal (a CI job), a failed redirection on `:` ends dash itself.
if (exec </dev/tty) 2>/dev/null; then
    exec "$sextant" --install "$@" </dev/tty
fi
exec "$sextant" --install "$@"
