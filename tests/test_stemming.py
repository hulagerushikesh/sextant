"""The Porter stemmer against the worked examples in Porter's 1980 paper."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from sextant.vector_db import stemming

# Each step's examples, in the paper's order: word, then what the step makes of it.
EXAMPLES: dict[Callable[[str], str], str] = {
    stemming.step1a: "caresses caress ponies poni ties ti caress caress cats cat",
    stemming.step1b: (
        "feed feed agreed agree plastered plaster bled bled motoring motor sing sing "
        "conflated conflate troubled trouble sized size hopping hop tanned tan "
        "falling fall hissing hiss fizzed fizz failing fail filing file"
    ),
    stemming.step1c: "happy happi sky sky",
    stemming.step2: (
        "relational relate conditional condition rational rational valenci valence "
        "hesitanci hesitance digitizer digitize conformabli conformable radicalli radical "
        "differentli different vileli vile analogousli analogous vietnamization vietnamize "
        "predication predicate operator operate feudalism feudal decisiveness decisive "
        "hopefulness hopeful callousness callous formaliti formal sensitiviti sensitive "
        "sensibiliti sensible"
    ),
    stemming.step3: (
        "triplicate triplic formative form formalize formal electriciti electric "
        "electrical electric hopeful hope goodness good"
    ),
    stemming.step4: (
        "revival reviv allowance allow inference infer airliner airlin gyroscopic gyroscop "
        "adjustable adjust defensible defens irritant irrit replacement replac "
        "adjustment adjust dependent depend adoption adopt homologou homolog "
        "communism commun activate activ angulariti angular homologous homolog "
        "effective effect bowdlerize bowdler"
    ),
    stemming.step5a: "probate probat rate rate cease ceas",
    stemming.step5b: "controll control roll roll",
    stemming.stem: "generalizations gener oscillators oscil",
}

CASES = [
    pytest.param(step, word, want, id=f"{step.__name__}-{word}")
    for step, text in EXAMPLES.items()
    for word, want in zip(text.split()[::2], text.split()[1::2], strict=True)
]


def test_every_example_in_the_paper_is_here():
    assert len(CASES) == 77


@pytest.mark.parametrize(("step", "word", "want"), CASES)
def test_the_paper_s_example(step, word, want):
    assert step(word) == want


def test_short_words_are_kept_whole():
    assert stemming.stem("is") == "is"
    assert stemming.stem("as") == "as"


def test_forms_of_one_word_meet():
    assert len({stemming.stem(w) for w in ("filter", "filters", "filtered", "filtering")}) == 1
    assert stemming.stem("invested") == stemming.stem("investing") == stemming.stem("invest")
