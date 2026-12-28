"""The January paper's three charts, drawn from the kept scores.

    python -m sextant.eval.paper_charts --write

Each chart is a plain SVG in `docs/media/`, on its own white ground, because a
picture in a Markdown page cannot follow the reader's light or dark theme. No
figure is typed here: a test redraws all three and compares them with the files.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping, Sequence
from html import escape
from pathlib import Path

from sextant import settings
from sextant.eval import not_in_documents as absent
from sextant.eval import settings_trial as study
from sextant.eval.selftest_settings import SETS, WRITERS

NAMES = {
    "nfcorpus": "NFCorpus",
    "scifact": "SciFact",
    "fiqa": "FiQA",
    "arguana": "ArguAna",
    "scidocs": "SciDocs",
}
WORST_ALLOWED = 0.030  # the rule's limit for any one library

WIDTH = 720
LEFT, RIGHT = 64, 24
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, SOFT, GRID, AXIS, GROUND = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
BAR, GAP = 24, 2


def text(x: float, y: float, words: str, size: int = 13, ink: str = SOFT, extra: str = "") -> str:
    where = f'x="{x:.1f}" y="{y:.1f}"'
    return f'<text {where} font-size="{size}" fill="{ink}"{extra}>{escape(words)}</text>'


MIDDLE, END = ' text-anchor="middle"', ' text-anchor="end"'
# A figure on a bar's cap stays readable where a line passes behind it.
HALO = f' stroke="{GROUND}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'


def line(x1: float, y1: float, x2: float, y2: float, ink: str = GRID, extra: str = "") -> str:
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{ink}" stroke-width="1"{extra}/>'
    )


def page(height: int, title: str, subtitle: str, says: str, marks: Sequence[str]) -> str:
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
            f'width="{WIDTH}" height="{height}" role="img" aria-label="{escape(says)}" '
            'font-family="system-ui, -apple-system, \'Segoe UI\', sans-serif">',
            f'<rect width="{WIDTH}" height="{height}" rx="8" fill="{GROUND}"/>',
            text(24, 34, title, 17, INK, ' font-weight="600"'),
            text(24, 55, subtitle),
            *marks,
            "</svg>\n",
        ]
    )


def legend(y: float, entries: Sequence[tuple[str, str]]) -> list[str]:
    out, x = [], 24.0
    for colour, name in entries:
        where = f'x="{x:.1f}" y="{y - 10:.1f}"'
        out.append(f'<rect {where} width="12" height="12" rx="3" fill="{colour}"/>')
        out.append(text(x + 18, y, name))
        x += 18 + 7.2 * len(name) + 24
    return out


def column(x: float, top: float, base: float, colour: str) -> str:
    """A bar rounded at its data end and square on the baseline."""
    r = min(4.0, base - top)
    return (
        f'<path d="M{x:.1f} {base:.1f}V{top + r:.1f}q0 {-r:.1f} {r:.1f} {-r:.1f}h{BAR - 2 * r:.1f}'
        f'q{r:.1f} 0 {r:.1f} {r:.1f}V{base:.1f}Z" fill="{colour}"/>'
    )


def columns(
    groups: Mapping[str, Sequence[float]],
    colours: Sequence[str],
    top_value: float,
    ticks: Sequence[float],
    form: str,
    tick_form: str,
    limit: tuple[float, str] | None = None,
) -> list[str]:
    """Pairs of bars on one scale, the value on each cap."""
    top, base = 118.0, 330.0

    def at(value: float) -> float:
        return base - (base - top) * value / top_value

    out = []
    for tick in ticks:
        out.append(line(LEFT, at(tick), WIDTH - RIGHT, at(tick), GRID if tick else AXIS))
        out.append(text(LEFT - 8, at(tick) + 4, format(tick, tick_form), 12, SOFT, END))
    slot = (WIDTH - LEFT - RIGHT) / len(groups)
    labels = []
    for i, (name, values) in enumerate(groups.items()):
        middle = LEFT + slot * (i + 0.5)
        x = middle - (BAR * len(values) + GAP * (len(values) - 1)) / 2
        for side, (value, colour) in enumerate(zip(values, colours, strict=True)):
            out.append(column(x, at(value), base, colour))
            # Outward from the pair, so two caps of one height do not collide.
            where = x + BAR if side == 0 else x
            place = HALO + (END if side == 0 else "")
            labels.append(text(where, at(value) - 6, format(value, form), 12, INK, place))
            x += BAR + GAP
        out.append(text(middle, base + 20, name, 13, INK, MIDDLE))
    if limit:
        value, name = limit
        out.append(
            line(LEFT, at(value), WIDTH - RIGHT, at(value), SOFT).replace(
                'stroke-width="1"', 'stroke-width="1.5" stroke-dasharray="6 4"'
            )
        )
        out.append(text(LEFT + 4, at(value) - 7, name, 12, SOFT))
    return out + labels


def lost(trials: Mapping[str, study.Trial]) -> str:
    """How far the careful choice ends below the best setting, by library."""
    by_writer = [
        study.trial(trials, f"{who}/full", study.JUDGED)["careful"]["lost"] for who in WRITERS
    ]
    groups = {NAMES[name]: [one[name] for one in by_writer] for name in SETS}
    marks = legend(84, list(zip((BLUE, ORANGE), WRITERS, strict=True)))
    marks += columns(
        groups,
        (BLUE, ORANGE),
        0.15,
        (0, 0.05, 0.10, 0.15),
        ".3f",
        ".2f",
        (WORST_ALLOWED, f"most allowed: {WORST_ALLOWED:.3f}"),
    )
    says = "Search quality lost by library: " + "; ".join(
        f"{name} {a:.3f} and {b:.3f}" for name, (a, b) in groups.items()
    )
    return page(
        370,
        "What choosing with 50 made-up questions gives up",
        "Search quality (nDCG@10) lost against the best of twelve settings, by question writer",
        says,
        marks,
    )


def order(trials: Mapping[str, study.Trial]) -> str:
    """Do made-up questions rank the settings as people's do? One dot each."""
    lanes = ((WRITERS[0], BLUE), (WRITERS[1], ORANGE), ("claude", AQUA))
    left, right, top, row = 124.0, WIDTH - 40.0, 112.0, 52.0
    bottom = top + row * len(trials)

    def at(value: float) -> float:
        return left + (right - left) * (value + 1) / 2

    marks = legend(84, [(colour, "Claude" if who == "claude" else who) for who, colour in lanes])
    ring = f'fill="{GROUND}" stroke="{SOFT}" stroke-width="2.5"'
    marks.append(f'<circle cx="532" cy="80" r="5" {ring}/>')
    marks.append(text(544, 84, "hollow: short questions"))
    for tick in (-1, -0.5, 0, 0.5, 1):
        marks.append(line(at(tick), top, at(tick), bottom, AXIS if tick == 0 else GRID))
        label = f"{tick:+g}".replace("-", "−") if tick else "0"
        marks.append(text(at(tick), bottom + 18, label, 12, SOFT, MIDDLE))
    marks.append(text(at(-1), bottom + 38, "the reverse order", 12, SOFT))
    marks.append(text(at(0), bottom + 38, "no relation", 12, SOFT, MIDDLE))
    marks.append(text(at(1), bottom + 38, "the same order", 12, SOFT, END))
    told = []
    for i, (name, one) in enumerate(trials.items()):
        middle = top + row * (i + 0.5)
        if i:
            marks.append(line(24, middle - row / 2, right, middle - row / 2))
        marks.append(text(24, middle + 5, NAMES[name], 13, INK))
        for lane, (who, colour) in enumerate(lanes):
            for form in ("short", "full"):
                if f"{who}/{form}" not in one.made:
                    continue
                x, y = at(study.agreement(one, f"{who}/{form}")), middle + 14 * (lane - 1)
                marks.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="{GROUND}"/>')
                paint = f'r="5.5" fill="{colour}"'
                if form == "short":
                    paint = f'r="4.3" fill="{GROUND}" stroke="{colour}" stroke-width="2.5"'
                marks.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" {paint}/>')
        values = [study.agreement(one, who) for who in one.made]
        told.append(f"{NAMES[name]} {min(values):+.2f} to {max(values):+.2f}")
    return page(
        int(bottom + 56),
        "In two libraries, made-up questions lean the wrong way",
        "Rank agreement with people's questions over twelve settings, one dot per question group",
        "Rank agreement by library: " + "; ".join(told),
        marks,
    )


def silence() -> str:
    """How often search says nothing, when saying nothing is right."""
    payload = absent.load(absent.KEPT)
    today = absent.table(absent.runs_of(payload, "test"), payload["tuned"])["today"]
    groups = {
        NAMES[name]: [shares[absent.OFF_TOPIC], shares[absent.NEAR_MISS]]
        for name, shares in today.items()
    }
    kinds = ("another subject", "right subject, marked answers hidden")
    marks = legend(84, list(zip((BLUE, ORANGE), kinds, strict=True)))
    marks += columns(groups, (BLUE, ORANGE), 1.0, (0, 0.25, 0.5, 0.75, 1), ".0%", ".0%")
    says = "Share of questions met with silence: " + "; ".join(
        f"{name} {off:.0%} off-topic, {near:.0%} near-miss" for name, (off, near) in groups.items()
    )
    return page(
        370,
        "It notices the wrong subject, not the missing answer",
        "Share of questions where search returned nothing",
        says,
        marks,
    )


def media() -> Path:
    root = settings.repo_root()
    if root is None:
        raise SystemExit("run this from a checkout: the charts are not part of the package")
    return root / "docs" / "media"


def draw() -> dict[str, str]:
    runs = json.loads(study.KEPT.read_text())["runs"]
    trials = {name: study.Trial(runs, name) for name in SETS}
    return {
        "january-lost.svg": lost(trials),
        "january-order.svg": order(trials),
        "january-silence.svg": silence(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--write", action="store_true", help="write the files in docs/media")
    write = parser.parse_args().write
    for name, svg in draw().items():
        kept = media() / name
        if write:
            kept.write_text(svg, encoding="utf-8")
        same = kept.exists() and kept.read_text(encoding="utf-8") == svg
        print(f"{name}: {'up to date' if same else 'differs from the kept scores'}")


if __name__ == "__main__":
    main()
