"""
The results page, written from the measurement files rather than by hand.

`docs/RESULTS.md` is the one page a visitor reads to answer "how good is it,
how do you know, what did you reject". Every figure on it comes from a file a
measurement wrote: the two committed baselines, the golden sets, and the notes
in `learning/`. A baseline figure is formatted here; a note's figure is quoted,
and the quote has to be in the note -- so a note that is corrected, or a
baseline that is re-run, fails `--check` until the page is regenerated.

    python -m sextant.eval.results_page            # print
    python -m sextant.eval.results_page --write    # write the page and the README table
    python -m sextant.eval.results_page --check    # exit 1 if either is stale

The README carries a four-row summary between two markers. It is written by
the same command for the same reason: it is the first number a visitor sees,
and it was two baselines out of date on the day this module was written.

Every score carries its 95% range, computed here from the per-question scores
the same measurement kept (`sextant.eval.paired`). A range whose scores do not
average to the figure beside it is refused: the two came from different runs.

This is a checkout tool: the notes are not in the wheel, and it says so
instead of writing a page with half its sources missing.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from functools import cache
from pathlib import Path
from typing import Any

from sextant import settings
from sextant.eval import error_bars, not_in_documents, public_sets
from sextant.eval.harness import CORPUS_DIR, REGRESSION_TOLERANCE
from sextant.eval.paired import (
    ALPHA,
    REAL,
    UNKNOWN,
    average_range,
    compare,
    count_range,
    holm,
)
from sextant.vector_db import selftest

EVAL_DIR = Path(__file__).resolve().parent
PAGE = Path("docs") / "RESULTS.md"
README = Path("README.md")
BLOCK_START, BLOCK_END = "<!-- results:start -->", "<!-- results:end -->"
NOTES = Path("learning")

MODES = (
    ("dense", "Meaning search only"),
    ("lexical", "Keyword search only"),
    ("rrf", "Both, fused"),
    ("rerank", "Both, fused, then re-read (the shipped pipeline)"),
)
METRICS = (
    ("hit@1", "right passage first"),
    ("recall@3", "recall@3"),
    ("recall@5", "recall@5"),
    ("mrr", "MRR"),
    ("ndcg@5", "nDCG@5"),
)
# The score under which `kb_search` returns nothing; the sweep is keyed by it.
FLOOR = "0.01"
# Averages are committed to four places, so a match is within rounding.
SAME_RUN = 0.0002
TOO_CLOSE = "too close to call"


@dataclass(frozen=True)
class Rejected:
    """One idea that was measured and not shipped.

    `quotes` are copied from `note`. `render` refuses to run if any of them
    is no longer there, and a test refuses a `finding` whose figures are not
    in its quotes -- together the only thing that makes a number in this
    table more than something somebody typed.
    """

    idea: str
    finding: str
    note: str
    quotes: tuple[str, ...]
    # Quotes from the public-set re-test note, for the two ideas it re-ran.
    retest: tuple[str, ...] = ()


RETEST_NOTE = "rejected-retest.md"


REJECTED = (
    Rejected(
        "A tree of summaries (RAPTOR)",
        "The questions a tree would serve already scored 1.000 hit@5 without one.",
        "summary-chunks.md",
        ("Global hit@5 was 1.000 before", "No RAPTOR tree."),
    ),
    Rejected(
        "A newer embedding model (bge-small)",
        "Gains 0.091 first-result hit rate on one test set, loses 0.04 on the other; "
        "the rule said both. Re-tested on the public sets: meaning search gains only "
        "0.014 on FiQA against the 0.03 asked, and the full search moves by at most 0.011.",
        "embedder-swap.md",
        ("+0.091 dense hit@1", "On the handbook it loses 0.04 hit@1"),
        (
            "| FiQA | 0.3722 → 0.3865 | **+0.014** |",
            "rises by **≥ 0.03 on all three sets**",
            "the better embedder changes the answer by at most 0.011",
        ),
    ),
    Rejected(
        "Smaller passages (150 tokens instead of 200)",
        "Meaning search alone fell from 0.820 to 0.720 on the handbook set. Re-tested "
        "on the public sets: the full search fell 0.005 on NFCorpus where it had to "
        "gain 0.03.",
        "chunk-size.md",
        ("| MiniLM | 150 | 0.720 |", "| MiniLM | 200 | **0.820** |", "**200 stays.**"),
        ("The full pipeline had to gain 0.03 and lost 0.005 instead.",),
    ),
    Rejected(
        "Dropping the re-reading stage (the reranker)",
        "On the long-paper set it scores 0.000 on every off-topic question; "
        "no other stage separates them.",
        "reranker-decision.md",
        ("It puts 0.000 on every off-corpus question",),
    ),
    Rejected(
        "Letting the model imagine an answer first (HyDE)",
        "Meaning search fell from 0.873 to 0.800, and after re-reading the score "
        "was 0.909 either way.",
        "hyde.md",
        (
            "| control | dense | 0.873 |",
            "| hyde_dense | dense | 0.800 |",
            "| control | rerank | 0.909 |",
            "| hyde_dense | rerank | 0.909 |",
        ),
    ),
    Rejected(
        "Prompt caching",
        "A 28% net saving, against the 30% the rule asked for.",
        "prompt-caching.md",
        ("**28%**, against the 30% the rule",),
    ),
    Rejected(
        "A fallback below the confidence floor, as a cost saving",
        "Across all 55 answerable questions it fired once.",
        "floor-fallback-cost.md",
        ("across all 55 answerable questions the fallback fired **once**",),
    ),
    Rejected(
        "The same fallback, as a way to find missed answers",
        "The question it was built for scored 0.5 with it and 0.5 without.",
        "floor-fallback.md",
        (
            "| handbook | none | q29 1.0, q47 0.5, q48 0.5,",
            "| handbook | dense | q29 1.0, q47 0.5, q48 0.5,",
        ),
    ),
    Rejected(
        "Choosing a different index per question",
        "One index already reaches 0.996 recall in 1.48 ms at 100k passages.",
        "ivfpq-100k.md",
        ("HNSW at 100k: recall 0.996 at 1.48 ms",),
    ),
)

# Where the cost of a question was last measured across a whole test set.
COST_NOTE = "floor-fallback-cost.md"
COST_PATTERN = re.compile(
    r"Cost: \$(?P<usd>[\d.]+) ≈ ₹(?P<inr>[\d.]+) "
    r"\((?P<runs>\d+) agent runs \$(?P<agent>[\d.]+)"
)


class StaleSource(RuntimeError):
    """A source no longer says what the page would claim it says."""


def _squash(text: str) -> str:
    return " ".join(text.split())


def _root() -> Path:
    root = settings.repo_root()
    if root is None:
        raise StaleSource(
            "the results page is built in a checkout: the notes it quotes are not in the wheel"
        )
    return root


def _baseline(name: str) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads((EVAL_DIR / name).read_text())
    return loaded


def _measurement(name: str) -> dict[str, Any]:
    """A measurement file that is not a quality baseline (speed, public sets)."""
    loaded: dict[str, Any] = json.loads((EVAL_DIR / name).read_text())
    return loaded


def _split(golden: str) -> tuple[int, int]:
    """(answerable, unanswerable) questions in a golden set."""
    lines = (EVAL_DIR / golden).read_text().splitlines()
    rows = [json.loads(line) for line in lines if line.strip()]
    answerable = sum(1 for row in rows if row["answerable"])
    return answerable, len(rows) - answerable


def _pct(value: float) -> str:
    return f"{round(value * 100)}%"


@cache
def _average_range(values: tuple[float, ...]) -> tuple[float, float]:
    return average_range(values)


def _same_run(what: str, values: list[float], committed: float) -> None:
    average = sum(values) / len(values)
    if abs(average - committed) > SAME_RUN:
        raise StaleSource(
            f"{what}: the per-question scores average {average:.4f} and the committed "
            f"figure is {committed:.4f}, so the range would belong to another run"
        )


def _golden_range(baseline: dict[str, Any], mode: str, metric: str) -> tuple[float, float]:
    """The 95% range of one figure in a baseline.

    "Right passage first" is a count, so its range is exact; the others are
    averages of fractions, so theirs comes from redrawing the questions.
    """
    values = baseline["per_question"][mode][metric]
    _same_run(f"{mode} {metric}", values, baseline["modes"][mode][metric])
    if metric == "hit@1":
        return count_range(round(sum(values)), len(values))
    return _average_range(tuple(values))


def _between(bounds: tuple[float, float]) -> str:
    return f"{bounds[0]:.2f}–{bounds[1]:.2f}"


def _comparison(baseline: dict[str, Any]) -> list[str]:
    lines = [
        "| Stage | " + " | ".join(label for _, label in METRICS) + " |",
        "| --- |" + " --- |" * len(METRICS),
    ]
    for mode, label in MODES:
        row = baseline["modes"][mode]
        cells = " | ".join(
            f"{row[metric]:.3f} ({_between(_golden_range(baseline, mode, metric))})"
            for metric, _ in METRICS
        )
        lines.append(f"| {label} | {cells} |")
    return lines


def _small_set_gap(baseline: dict[str, Any]) -> str:
    """Whether the first table's headline gap is more than luck, in a sentence."""
    plain, best = (
        {str(i): v for i, v in enumerate(baseline["per_question"][mode]["hit@1"])}
        for mode in ("dense", "rerank")
    )
    questions = round(sum(best.values()) - sum(plain.values()))
    gap = f"The gap between the two is {questions} of {len(best)} questions"
    if compare(plain, best).verdict() == REAL:
        return f"{gap}, more than luck explains."
    return (
        f"{gap}, too few to rule out luck: these two small sets show when a stage "
        "breaks, and the public sets below are what tells close stages apart."
    )


def _abstention(baseline: dict[str, Any], golden: str) -> str:
    answerable, unanswerable = _split(golden)
    sweep = baseline["threshold_sweep"][FLOOR]
    blocked, lost = sweep["unanswerable_blocked"], sweep["answerable_lost"]
    return (
        f"declines **{blocked} of {unanswerable}** questions the documents cannot answer "
        f"(95% range {_pct_range(blocked, unanswerable)}), and wrongly declines {lost} of "
        f"{answerable} that they can ({_pct_range(lost, answerable)})"
    )


def _not_in_documents() -> list[str]:
    """Study 3 on its test questions: the shipped cut-off, and why it stays."""
    study = not_in_documents
    kept = study.load(study.KEPT)
    practice, test = study.runs_of(kept, "practice"), study.runs_of(kept, "test")
    if any(all(parts.values()) for parts in study.judge(practice, test).values()):
        raise StaleSource("a signal passes Study 3's rule, and the page says none does")
    shares = study.table(test, kept["tuned"])
    average = {
        rule: sum(found[study.OFF_TOPIC] for found in by.values()) / len(by)
        for rule, by in shares.items()
    }
    gain = 100 * (max(average.values()) - average["today"])
    read = json.loads((EVAL_DIR / "near-miss-marks.json").read_text())
    marks = [case[-1] for case in read["cases"]]
    names = {"nfcorpus": "NFCorpus", "scifact": "SciFact", "fiqa": "FiQA"}
    rows = []
    for name, cases in test.items():
        cells = []
        for kind in (study.OFF_TOPIC, study.NEAR_MISS, study.ANSWERABLE):
            total = sum(row[0] == kind for row in cases)
            hits = round(shares["today"][name][kind] * total)
            cells.append(f"{hits / total:.1%} of {total} ({_pct_range(hits, total)})")
        rows.append(f"| {names[name]} | " + " | ".join(cells) + " |")
    return [
        "Those sets hold few unanswerable questions, so it was measured again on three "
        "public libraries, with a rule written first "
        "([the note](../learning/not-in-your-documents.md)). How often the search stays "
        "silent, with the 95% range:",
        "",
        "| Library | Off-topic questions (should be silent) | Near-misses (should be silent) "
        "| Answerable questions (should answer) |",
        "| --- | --- | --- | --- |",
        *rows,
        "",
        "Off-topic questions belong to another subject. A near-miss is a real question "
        "with every document marked as its answer hidden: **the search nearly always "
        "answers those**, so a result means \"this is about your topic\", not \"this holds "
        f"your answer\". Claude read {len(marks)} of those answers: the top passage did "
        f"answer the question in {marks.count('yes')}, partly in {marks.count('part')}, "
        f"and not in {marks.count('no')}.",
        "",
        f"Six other signals were tried. The best caught {gain:.1f} points more off-topic "
        f"questions on average, against the {100 * study.LEAST_GAIN:.0f} the rule asks "
        "for, so the cut-off is unchanged.",
    ]


def _pct_range(hits: int, total: int) -> str:
    low, high = count_range(hits, total)
    return f"{_pct(low)} to {_pct(high)}"


def _rejected(root: Path) -> list[str]:
    lines = ["| Idea | What the measurement said | Note |", "| --- | --- | --- |"]
    for row in REJECTED:
        sources = [(row.note, row.quotes)] + ([(RETEST_NOTE, row.retest)] if row.retest else [])
        for name, quotes in sources:
            note = _squash((root / NOTES / name).read_text())
            for quote in quotes:
                if _squash(quote) not in note:
                    raise StaleSource(
                        f"learning/{name} no longer says {quote!r} -- "
                        f"the row for {row.idea!r} is unsupported"
                    )
        link = ", ".join(f"[`{name}`](../learning/{name})" for name, _ in sources)
        lines.append(f"| {row.idea} | {row.finding} | {link} |")
    return lines


def _cost(root: Path) -> list[str]:
    match = COST_PATTERN.search(_squash((root / NOTES / COST_NOTE).read_text()))
    if match is None:
        raise StaleSource(
            f"learning/{COST_NOTE} no longer states its run cost in the form this page reads"
        )
    runs, agent = int(match["runs"]), float(match["agent"])
    rupees_per_dollar = float(match["inr"]) / float(match["usd"])
    per_question = agent / runs
    link = f"[`{COST_NOTE}`](../learning/{COST_NOTE})"
    return [
        f"**About ₹{per_question * rupees_per_dollar:.2f} a question** "
        f"(${per_question:.4f}): {runs} complete answers cost ${agent:.3f} in the "
        f"whole-set run that note records, converted at the note's own rate of "
        f"₹{rupees_per_dollar:.0f} to the dollar ({link}). Searching alone costs "
        "nothing: the search models run on your machine, and only writing the "
        "answer calls a paid model.",
    ]


SET_NAMES = {
    "nfcorpus": "NFCorpus",
    "scifact": "SciFact",
    "fiqa": "FiQA",
    "arguana": "ArguAna",
    "scidocs": "SciDocs",
}
PUBLIC_SETS = tuple(SET_NAMES)  # in the order they were first scored
HOW_MANY = "five"
# The set a stranger is told to reproduce: the smallest download.
REPRODUCE_SET = "nfcorpus"
BASELINES = {
    "bm25": "plain BM25 (the BEIR paper's)",
    "minilm_dense": "the published score of the same meaning model",
    "bm25_ce": "the paper's BM25 + re-reading baseline",
}
# Each stage against the published baselines it could be replaced by.
COMPARED = (
    ("dense", "Its meaning search", ("minilm_dense",)),
    ("lexical", "Its keyword search", ("bm25",)),
    ("rerank", "The full search", ("bm25", "minilm_dense", "bm25_ce")),
)
# Each stage against the one before it in the product, which it must improve.
STEPS = (
    ("rrf", "dense", "Fusing keyword with meaning search", "meaning search alone"),
    ("rerank", "rrf", "Re-reading the fused results", "the fused search"),
)


def _where(names: list[str]) -> str:
    if len(names) == len(PUBLIC_SETS):
        return f"all {HOW_MANY} sets"
    return _listed(names)


def _listed(names: Sequence[str]) -> str:
    *first, last = [SET_NAMES[name] for name in names]
    return f"{', '.join(first)} and {last}" if first else last


def _public() -> tuple[dict[str, Any], dict[str, Any]]:
    loaded = _measurement("public-sets.json")
    return loaded["sets"], loaded["published"]


def _score(run: dict[str, Any], mode: str) -> float:
    return float(run["modes"][mode]["ndcg@10"])


def _three(value: float) -> str:
    """Three places, halves rounded up as the notes round them (0.3635 -> 0.364)."""
    return str(Decimal(str(value)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def _public_scores(name: str, mode: str) -> dict[str, float]:
    """One stage's score on every test question of a public set."""
    scores = error_bars.column(_measurement("error-bars.json"), name, "test", mode)
    _same_run(f"{name} {mode}", list(scores.values()), _score(_public()[0][name], mode))
    return scores


def _public_range(name: str, mode: str) -> tuple[float, float]:
    return _average_range(tuple(_public_scores(name, mode).values()))


def _unsure_steps() -> set[tuple[str, str]]:
    """(stage, set) wherever a stage and the one before it are too close to call.

    Paired, since both answered the same questions, and corrected across every
    pair, since the page reports whichever of them turn out to be losses.
    """
    pairs = [(mode, before, name) for mode, before, *_ in STEPS for name in PUBLIC_SETS]
    found = [compare(_public_scores(n, b), _public_scores(n, m)) for m, b, n in pairs]
    corrected = holm([f.p for f in found])
    return {
        (mode, name)
        for (mode, _, name), f, p in zip(pairs, found, corrected, strict=True)
        if f.verdict(p) != REAL
    }


def _loss(subject: str, against: str, lost: list[tuple[str, float, float, bool]]) -> str:
    figures = "; ".join(
        f"{SET_NAMES[name]} {_three(ours)} against {_three(theirs)}"
        + ("" if sure else f" ({TOO_CLOSE})")
        for name, ours, theirs, sure in lost
    )
    everywhere = f" on all {HOW_MANY} sets" if len(lost) == len(PUBLIC_SETS) else ""
    return f"- **{subject} {against}**{everywhere}: {figures}."


def public_losses() -> list[str]:
    """Every place a stage scores below a plain baseline, one line per pairing.

    Computed, so a re-run that changes who wins changes the page's first
    screen with it -- the milestone's rule is that a loss is said there. A
    loss the questions are too few to be sure of is still said, and marked.
    """
    runs, published = _public()
    lines = []
    for mode, subject, baselines in COMPARED:
        for baseline in baselines:
            lost = [
                (name, ours, theirs, _public_range(name, mode)[1] < theirs)
                for name in PUBLIC_SETS
                if (ours := _score(runs[name], mode)) < (theirs := published[name][baseline])
            ]
            if lost:
                lines.append(_loss(subject, f"loses to {BASELINES[baseline]}", lost))
    unsure = _unsure_steps()
    for mode, before, subject, name_of_before in STEPS:
        lost = [
            (name, ours, theirs, (mode, name) not in unsure)
            for name in PUBLIC_SETS
            if (ours := _score(runs[name], mode)) < (theirs := _score(runs[name], before))
        ]
        if lost:
            lines.append(_loss(subject, f"lowers the score below {name_of_before}", lost))
    return lines


def _ahead_of_bm25_ce() -> tuple[list[str], list[str]]:
    """Sets where the full search scores above the strongest published
    baseline, and those of them where the baseline is outside its range."""
    runs, published = _public()
    ahead = [n for n in PUBLIC_SETS if _score(runs[n], "rerank") > published[n]["bm25_ce"]]
    clear = [n for n in ahead if _public_range(n, "rerank")[0] > published[n]["bm25_ce"]]
    return ahead, clear


def _lead() -> str:
    """"on all of them, clearly on FiQA only", for the page and the README."""
    ahead, clear = _ahead_of_bm25_ce()
    if not ahead:
        return "on none of them"
    if len(clear) == len(ahead):
        return f"on {_where(ahead)}, by more than the error range"
    if not clear:
        return f"on {_where(ahead)}, though never by more than the error range"
    return f"on {_where(ahead)}, but by more than the error range only on {_where(clear)}"


def _last_step_costs() -> str:
    """The README's half of the bad news: where the shipped pipeline is surely
    worse than the same pipeline without its last step."""
    runs, _ = _public()
    unsure = _unsure_steps()
    mode, before, *_ = STEPS[-1]
    worse = [
        name
        for name in PUBLIC_SETS
        if (mode, name) not in unsure and _score(runs[name], mode) < _score(runs[name], before)
    ]
    if not worse:
        return ""
    return f" On {_listed(worse)} its last step, the re-reading, clearly makes the results worse."


def _public_wins() -> str:
    return (
        "The full search, as shipped, scores above the paper's BM25 + re-reading "
        f"baseline {_lead()}."
    )


def _first_screen() -> list[str]:
    losses = public_losses()
    return [
        "## Where it loses to a plain baseline",
        "",
        f"On {HOW_MANY} public test sets ({_listed(PUBLIC_SETS)} from BEIR,",
        "scored with the field's standard measure, nDCG@10, beside published figures):",
        "",
        *(losses or ["- Nowhere: every stage beats the plain baseline it is compared with."]),
        "",
        *(
            [
                f"“{TOO_CLOSE.capitalize()}” means the difference is inside the error "
                "range: other questions of the same kind could reverse it.",
                "",
            ]
            if any(TOO_CLOSE in line for line in losses)
            else []
        ),
        _public_wins() + " The tables are [below](#on-public-test-sets).",
    ]


def _reproduce_minutes(run: dict[str, Any]) -> int:
    searching = sum(m["ms_per_question"] for m in run["modes"].values()) * run["questions"]
    return max(1, round((run["ingest_seconds"] + searching / 1000) / 60))


def _asked(run: dict[str, Any]) -> str:
    """"500 of 1,406" where only a fixed draw of the set's questions was asked."""
    everyone = run.get("drawn_from")
    return f"{run['questions']} of {everyone:,}" if everyone else str(run["questions"])


def _public_tables() -> list[str]:
    runs, published = _public()
    lines = [
        "| Set | documents | questions | meaning | keyword | fused | full search |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name in PUBLIC_SETS:
        run = runs[name]
        cells = " | ".join(
            f"{_three(_score(run, mode))} ({_between(_public_range(name, mode))})"
            for mode, _ in MODES
        )
        lines.append(
            f"| {SET_NAMES[name]} | {run['stored']['documents']:,} | {_asked(run)} | {cells} |"
        )
    lines += [
        "",
        "Published, same measure and split:",
        "",
        "| Set | plain BM25 | same meaning model | BM25 + re-reading |",
        "| --- | --- | --- | --- |",
    ]
    for name in PUBLIC_SETS:
        row = published[name]
        lines.append(
            f"| {SET_NAMES[name]} | {_three(row['bm25'])} | {_three(row['minilm_dense'])} "
            f"| {_three(row['bm25_ce'])} |"
        )
    return lines


def _public_section() -> list[str]:
    runs, _ = _public()
    run = runs[REPRODUCE_SET]
    _, size = public_sets.ARCHIVES[REPRODUCE_SET]
    return [
        "Fixed documents and questions, judged by people who never saw this code. "
        "Scores are nDCG@10 on each set's test questions, graded, as the BEIR paper "
        "reports them, with the 95% range in brackets:",
        "",
        *_public_tables(),
        "",
        "The published runs give averages only, so they carry no range here, and a stage "
        "is compared with them through its own range. Our stages are compared with each "
        "other question by question, which can settle a difference smaller than these "
        "brackets.",
        "",
        "Three things differ from the published runs: sextant's keyword search is its own "
        "index, not the paper's Elasticsearch; each stage hands on at most "
        f"{run['candidates_per_stage']} passages; and on "
        f"{_listed([name for name in PUBLIC_SETS if 'drawn_from' in runs[name]])} a fixed "
        "random draw of the questions is asked, where the published figures use them all. "
        "Plain BM25 and BM25 + re-reading are "
        "from the BEIR paper (Table 2); the meaning model's figure is from the MTEB "
        "results. Method and sources: "
        "[`public-sets.md`](../learning/public-sets.md).",
        "",
        f"On {_listed([name for name in PUBLIC_SETS if name in public_sets.OWN_DOCUMENT])} "
        "most questions are themselves documents in the library. A question's own document "
        "is dropped before grading, as BEIR's scorer does today; the paper's figures may "
        "have been scored with it kept, so a lead over them there says less.",
        "",
        "Reproduce one set:",
        "",
        "```bash",
        f"python -m sextant.eval.public_sets --set {REPRODUCE_SET} --check",
        "```",
        "",
        f"That downloads {SET_NAMES[REPRODUCE_SET]} ({size / 1e6:.1f} MB) from the BEIR "
        "host, refuses it unless its checksum is the one BEIR publishes, scores all four "
        "stages and fails if any lands more than "
        f"{public_sets.REPRODUCE_TOLERANCE} from the table above. About "
        f"{_reproduce_minutes(run)} minutes on a MacBook Air; no key, nothing spent.",
    ]


def _signed(change: float) -> str:
    """-0.0015 -> "−0.002", and a change that rounds to nothing carries no sign."""
    size = _three(abs(round(change, 4)))
    if float(size) == 0:
        return size
    return ("+" if change > 0 else "−") + size


def _side(payload: dict[str, Any], row: error_bars.Checked, stage: str) -> str:
    """One side's average: the committed one, where the tables above print it."""
    if row.split == "test" and stage in dict(MODES):
        return _three(_score(_public()[0][row.set], stage))
    return _three(round(error_bars.average(payload, row.set, row.split, stage), 4))


def _steps_said() -> str:
    """Which stages are shown, question by question, to improve on the last."""
    runs, _ = _public()
    unsure = _unsure_steps()
    said = []
    for mode, before, subject, name_of_before in STEPS:
        sure = [
            name
            for name in PUBLIC_SETS
            if (mode, name) not in unsure and _score(runs[name], mode) > _score(runs[name], before)
        ]
        where = f"on {_where(sure)}" if sure else f"on none of the {HOW_MANY} sets"
        said.append(f"{subject.lower()} is a real gain over {name_of_before} {where}")
    return "The stages themselves, tested the same way: " + "; ".join(said) + "."


def _choices() -> list[str]:
    """Study 1: past choices re-checked question by question (`error_bars.py`)."""
    payload = _measurement("error-bars.json")
    rows = error_bars.check(payload)
    lines = [
        "Every choice about the search used to be settled by comparing two averages. "
        "These were re-checked question by question, with a rule written before the run "
        "([the note](../learning/error-bars.md)). “Real” means luck is an unlikely "
        "explanation, after allowing for how many comparisons were made; “cannot tell” "
        "means the questions are too few to say; “too small to matter” means the change "
        "is within 0.01 either way.",
        "",
        "| Choice | Measured on | Set | Before | After | Change (95% range) | Verdict |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        d, f = row.decision, row.difference
        before, after = (_side(payload, row, stage) for stage in (d.old, d.new))
        lines.append(
            f"| {d.name} ({'shipped' if d.adopted else 'not shipped'}) | {d.compared} "
            f"| {SET_NAMES[row.set]} | {before} | {after} "
            f"| {_signed(f.mean)} ({_signed(f.low)} to {_signed(f.high)}) "
            f"| {error_bars.meaning(row)} |"
        )
    shipped = [r for r in rows if r.decision.adopted]
    unproven = [r for r in shipped if error_bars.meaning(r) != "real gain"]
    if unproven:
        lines += ["", "**Shipped, and not shown to be a gain:**", ""]
        for compared in dict.fromkeys(r.decision.compared for r in unproven):
            here = [r for r in unproven if r.decision.compared == compared]
            lines.append(
                f"- {here[0].decision.name}, measured on {compared}: "
                f"{_where([r.set for r in here])}."
            )
    # Not "real", but near enough to the line that another draw may say it is.
    on_the_line = [r for r in rows if r.verdict == UNKNOWN and r.corrected < 2 * ALPHA]
    if on_the_line:
        said = "; ".join(
            f"{r.decision.name}, measured on {r.decision.compared}, {SET_NAMES[r.set]} "
            f"(corrected chance {_three(r.corrected)}, the line is {ALPHA})"
            for r in on_the_line
        )
        lines += ["", f"**Too near the line to lean on either way:** {said}."]
    return [
        *lines,
        "",
        "Every verdict was tried again with new random draws and with each library left "
        "out ([what held and what did not](../learning/breaking-our-results.md)).",
        "",
        "Nothing is withdrawn or brought back because of this table: the questions "
        "that raise a doubt cannot also settle it. An idea that was not shipped and "
        "reads “cannot tell” may be tried once more, on questions not used before.",
        "",
        _steps_said(),
    ]


def _speed() -> list[str]:
    """Search time and memory on the largest library measured (milestone 28, item 2)."""
    m = _measurement("scale.json")
    stages, rule = m["stages"], m["rule"]
    slow = m["verdict"]["slow"]
    name = SET_NAMES.get(m["set"], m["set"])
    return [
        f"Measured on a library of {m['chunks']:,} passages (the public {name} set) "
        f"on a {m['machine']}, over {m['questions']} of its questions:",
        "",
        "| | typical | slowest 1 in 20 |",
        "| --- | --- | --- |",
        f"| Full search, as shipped | {stages['rerank']['p50_ms']:.0f} ms "
        f"| {stages['rerank']['p95_ms']:.0f} ms |",
        f"| Meaning search alone | {stages['dense']['p50_ms']:.0f} ms "
        f"| {stages['dense']['p95_ms']:.0f} ms |",
        f"| Keyword search alone | {stages['lexical']['p50_ms']:.0f} ms "
        f"| {stages['lexical']['p95_ms']:.0f} ms |",
        "",
        f"The first answer after opening the library takes **{m['first_answer_s']:.1f} s** "
        "with the search models already downloaded (they load, and the keyword index is "
        "built). The process peaks at "
        f"**{m['peak_memory_mb'] / 1024:.1f} GB** of memory, and the index takes "
        f"{m['index_on_disk_mb']} MB of disk. Most of a search is the final reranking "
        "step, whose cost does not grow with the library.",
        "",
        (
            "**This counts as slow** by the rule set before measuring: "
            + "; ".join(m["verdict"]["reasons"])
            + "."
            if slow
            else "This is **not slow** by the rule set before measuring (slow would be "
            f"the slowest 1 in 20 full searches over {rule['full_p95_ms_max'] / 1000:.0f} s "
            f"or meaning searches over {rule['dense_p95_ms_max']:.0f} ms, or a first "
            f"answer over {rule['first_answer_s_max']:.0f} s), so faster index types "
            "stay parked."
        ),
    ]


def _selftest() -> list[str]:
    """How far the library self-test can be trusted (milestone 29, item 2)."""
    from sextant.eval import selftest_honesty as honesty

    m = _measurement("selftest-honesty.json")
    sets, verdict = m["sets"], m["verdict"]
    writers = verdict["writers"]
    yes = {True: "yes", False: "**no**"}
    rows = [
        f"| {w} | {v['spearman']:.2f} | {yes[v['rule_2_good_set_scores_highest']]} "
        f"| {yes[v['rule_3_keyword_lowest_on_fiqa']]} | {yes[v['passes']]} |"
        for w, v in writers.items()
    ]
    full = honesty.FULL_MODE
    fiqa = {w: sets["fiqa"]["writers"][w]["modes"][full]["found_in_top_5"] for w in writers}
    widths = [
        r["modes"][full]["spread_at_20"]["high"] - r["modes"][full]["spread_at_20"]["low"]
        for v in sets.values()
        for r in v["writers"].values()
    ]
    failed = [
        f"{w}'s rank correlation is {v['spearman']:.2f}, under the {honesty.RULE_CORRELATION}"
        for w, v in writers.items()
        if not v["rule_1_tracks_true_score"]
    ] + [
        f"{w} {what}"
        for w, v in writers.items()
        for key, what in (
            ("rule_2_good_set_scores_highest", "did not score SciFact highest"),
            ("rule_3_keyword_lowest_on_fiqa", "did not score keyword search lowest on FiQA"),
        )
        if not v[key]
    ]
    label = {
        "checked": "**It passed: the score follows the true score on three public sets.**",
        "rough guide": "**It is a rough guide**, and says so: " + "; ".join(failed) + ".",
        "no guide": "**It is no guide**: the headline score is not shown.",
    }[verdict["outcome"]]
    a, b = list(fiqa)
    return [
        "Your assistant can test the search on your own library: it writes a question "
        "for each of a sample of passages, and sextant counts how often search brings "
        "back the passage each question came from. Whether that count means anything "
        "was checked on three of the public sets, with a rule written before the run "
        "([the note](../learning/selftest-honesty.md)): across the 12 setups (four "
        "search modes on three sets), the self-test must rank them as the true score "
        f"does (rank correlation at least {honesty.RULE_CORRELATION}), score SciFact "
        "highest, and score keyword search lowest on FiQA, where it really is worst. "
        f"Two models wrote {m['size']} questions per set:",
        "",
        "| Question writer | Rank correlation | SciFact highest | Keyword lowest on FiQA "
        "| Passes |",
        "| --- | --- | --- | --- | --- |",
        *rows,
        "",
        label + " Each correlation rests on 12 setups and carries no error range: the run "
        "kept each setup's score, not each question's.",
        "",
        "The level depends on who wrote the questions: on FiQA under the full search, "
        f"{a}'s questions found their passage in the first five {_pct(fiqa[a])} of the "
        f"time, {b}'s {_pct(fiqa[b])}. Compare a library's score with itself, written by "
        "the same assistant, not with another library's. From 20 questions "
        f"a score also moves by chance, across a range {min(widths):.2f} to "
        f"{max(widths):.2f} wide (5th to 95th percentile). The tool now suggests "
        f"{selftest.DEFAULT_SIZE}.",
        "",
        "**It must not be used to choose search settings.** That was tried on five public "
        "libraries and twelve settings, with a rule written first, and came out \"not "
        "safe\": it missed settings that were much better, and more questions did not help "
        "([the note](../learning/selftest-settings.md)).",
    ]


def render() -> str:
    """The page, or `StaleSource` if a source stopped supporting it."""
    root = _root()
    small, large = _baseline("baseline.json"), _baseline("baseline-large.json")
    small_answerable, _ = _split("golden.jsonl")
    large_answerable, _ = _split("golden-large.jsonl")
    best, plain = small["modes"]["rerank"]["hit@1"], small["modes"]["dense"]["hit@1"]
    best_range, plain_range = (
        _pct_range(round(sum(scores)), len(scores))
        for scores in (small["per_question"][mode]["hit@1"] for mode in ("rerank", "dense"))
    )
    documents = len(list(CORPUS_DIR.glob("*.md")))
    lines = [
        "# Results",
        "",
        "How good the search is, how that is known, and what was tried and rejected.",
        "",
        "> Generated by `python -m sextant.eval.results_page --write` from the committed",
        "> measurement files. Do not edit it by hand: a test fails when this page and",
        "> the files disagree.",
        "",
        *_first_screen(),
        "",
        "## How good is it",
        "",
        f"On {small['questions']} test questions over {documents} documents, the shipped "
        f"pipeline puts the right passage first **{_pct(best)}** of the time (95% range "
        f"{best_range}). Plain meaning search manages {_pct(plain)} ({plain_range}). "
        + _small_set_gap(small),
        "",
        "In every table the brackets hold the 95% range: how far the score would move "
        "with another draw of as many questions like these.",
        "",
        *_comparison(small),
        "",
        f"Scored on the {small_answerable} questions that have an answer. The same four "
        f"stages on a harder set — {large['questions']} questions over one long research "
        f"paper, {large_answerable} with an answer, graded by page:",
        "",
        *_comparison(large),
        "",
        "## On public test sets",
        "",
        *_public_section(),
        "",
        "## How sure are we of our own choices",
        "",
        *_choices(),
        "",
        "## Knowing when not to answer",
        "",
        "A search that always returns something will happily answer a question the",
        "documents cannot. The last stage's score is what lets the system decline.",
        "",
        f"- Small set: it {_abstention(small, 'golden.jsonl')}.",
        f"- Large set: it {_abstention(large, 'golden-large.jsonl')}.",
        "",
        *_not_in_documents(),
        "",
        f"## What was tried and rejected ({len(REJECTED)} ideas)",
        "",
        "Each had a pass rule written before it ran. None is argued again without a",
        "new fact; the linked note has the method and the full tables.",
        "",
        *_rejected(root),
        "",
        "## What a question costs",
        "",
        *_cost(root),
        "",
        "## How fast it is on a big library",
        "",
        *_speed(),
        "",
        "## How far your own library's self-test can be trusted",
        "",
        *_selftest(),
        "",
        "## Check it yourself",
        "",
        "```bash",
        "sextant-eval",
        "```",
        "",
        f"That rebuilds the index from the {documents} committed documents and prints the "
        "first table above. It needs no key and spends nothing. `sextant-eval --check` "
        "compares the run against the committed figures and fails on any drop over "
        f"{REGRESSION_TOLERANCE}; that check runs on every change to the project.",
        "",
        "What these numbers do **not** show: the first two tables' questions and",
        f"documents were written together, and the public sets are {HOW_MANY} particular",
        "collections, so neither says how the search will do on someone else's library.",
        "",
    ]
    return "\n".join(lines)


def render_summary() -> str:
    """The README's table: one figure per stage, and the abstention line."""
    small = _baseline("baseline.json")
    _, unanswerable = _split("golden.jsonl")
    documents = len(list(CORPUS_DIR.glob("*.md")))
    blocked = small["threshold_sweep"][FLOOR]["unanswerable_blocked"]
    best, hits = small["modes"]["rerank"]["hit@1"], small["per_question"]["rerank"]["hit@1"]
    lines = ["| Search stage | Right passage first |", "| --- | --- |"]
    for mode, label in MODES:
        figure = _pct(small["modes"][mode]["hit@1"])
        lines.append(f"| {label} | {f'**{figure}**' if mode == MODES[-1][0] else figure} |")
    lines += [
        "",
        f"{small['questions']} test questions over {documents} documents, few enough that "
        f"the {_pct(best)} could be {_pct_range(round(sum(hits)), len(hits))}. Asked "
        f"{unanswerable} questions those documents cannot answer, it declines {blocked}.",
        "",
        f"On {HOW_MANY} public test sets (BEIR) the full search scores above the published "
        f"BM25 + re-reading baseline {_lead()}"
        + (
            "; where a stage loses to a plain baseline is the first thing on the results page."
            if public_losses()
            else ", and no stage loses to a plain baseline."
        )
        + _last_step_costs(),
    ]
    return "\n".join(lines)


def with_summary(readme: str) -> str:
    """`readme` with the text between the markers replaced by the summary."""
    if readme.count(BLOCK_START) != 1 or readme.count(BLOCK_END) != 1:
        raise StaleSource(f"{README} must contain {BLOCK_START} and {BLOCK_END} exactly once")
    head, rest = readme.split(BLOCK_START)
    _, tail = rest.split(BLOCK_END)
    return f"{head}{BLOCK_START}\n{render_summary()}\n{BLOCK_END}{tail}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write docs/RESULTS.md from measurements.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true", help="write the page")
    group.add_argument("--check", action="store_true", help="exit 1 if the page is stale")
    args = parser.parse_args(argv)
    try:
        page = render()
        target, readme = _root() / PAGE, _root() / README
        front = with_summary(readme.read_text())
    except StaleSource as problem:
        print(f"FAILED: {problem}", file=sys.stderr)
        return 1
    if args.write:
        target.parent.mkdir(exist_ok=True)
        target.write_text(page)
        readme.write_text(front)
        print(f"wrote {PAGE} and the table in {README}")
        return 0
    if args.check:
        stale = [
            str(name)
            for name, path, wanted in ((PAGE, target, page), (README, readme, front))
            if not path.is_file() or path.read_text() != wanted
        ]
        if stale:
            print(f"FAILED: stale, run with --write: {', '.join(stale)}", file=sys.stderr)
            return 1
        print(f"{PAGE} and {README} match the measurement files")
        return 0
    print(page, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
