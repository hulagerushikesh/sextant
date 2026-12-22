"""BM25, fusion and the reranker, in isolation."""

from __future__ import annotations

import pytest

from sextant.vector_db.retrieval import (
    BM25Index,
    mostly_latin,
    reciprocal_rank_fusion,
    tokenize,
)

DOCS = {
    "c1": "A Kalman filter estimates hidden state from noisy measurements.",
    "c2": "The Hungarian algorithm solves the assignment problem in cubic time.",
    "c3": "Error code TRK-4471 is raised when the cost matrix contains a NaN entry.",
    "c4": "Recursive Bayesian estimation underlies most online tracking filters.",
}


@pytest.fixture
def index() -> BM25Index:
    return BM25Index(list(DOCS), list(DOCS.values()))


class TestTokenize:
    def test_lowercases_and_drops_function_words(self):
        assert tokenize("What is THE Kalman filter?") == ["kalman", "filter"]

    def test_drops_single_characters(self):
        assert tokenize("a b filter") == ["filter"]

    def test_splits_on_punctuation_keeping_alphanumerics(self):
        assert "4471" in tokenize("Error code TRK-4471")

    def test_empty(self):
        assert tokenize("") == []


class TestOtherScripts:
    """Marathi marksheets read by OCR hold the words people search for; the
    old ASCII-only tokenizer dropped every one of them."""

    def test_a_marathi_word_keeps_its_vowel_signs(self):
        assert tokenize("एकूण गुण") == ["एकूण", "गुण"]

    def test_devanagari_digits_match_ascii_ones(self):
        assert tokenize("सन २००८") == ["सन", "2008"]

    def test_the_danda_is_a_full_stop_not_a_letter(self):
        assert tokenize("उत्तीर्ण। प्रथम") == ["उत्तीर्ण", "प्रथम"]

    def test_marathi_question_words_are_dropped(self):
        assert tokenize("परीक्षेच्या किती गुण") == ["परीक्षेच्या", "गुण"]

    def test_underscores_still_split_terms(self):
        assert tokenize("error_code") == ["error", "code"]

    def test_accented_latin_stays_whole(self):
        assert tokenize("café") == ["café"]

    def test_english_words_meet_at_their_stem(self):
        assert tokenize("filters") == tokenize("filter") == tokenize("filtering")

    def test_codes_and_mixed_terms_are_not_stemmed(self):
        assert tokenize("covid19 v2ing") == ["covid19", "v2ing"]

    def test_a_query_finds_another_form_of_its_word(self):
        index = BM25Index(["a", "b"], ["Investing in index funds", "Weather in Pune"])
        assert index.search("invested", 2)[0][0] == "a"

    def test_a_marathi_question_finds_the_marksheet_by_its_words(self):
        index = BM25Index(
            ["sheet", "notice"],
            ["एकूण गुण FIVE HUNDRED AND SEVENTEEN मार्च २००९", "प्रवेश अर्ज भरताना पालकांनी"],
        )
        assert index.search("पल्लवीला एकूण गुण किती", 5)[0][0] == "sheet"


class TestMostlyLatin:
    def test_english_is_latin(self):
        assert mostly_latin("how many marks did the student score in 2008")

    def test_marathi_is_not(self):
        assert not mostly_latin("पल्लवीला २००८ च्या परीक्षेत किती गुण मिळाले")

    def test_a_marathi_question_naming_an_english_exam_is_still_marathi(self):
        assert not mostly_latin("SSC परीक्षेत किती गुण मिळाले")

    def test_accents_are_latin(self):
        assert mostly_latin("résumé of the café")

    def test_no_letters_counts_as_readable(self):
        assert mostly_latin("2008 / 600")


class TestBM25:
    def test_finds_an_exact_term_dense_search_would_blur(self, index):
        assert index.search("TRK-4471", 3)[0][0] == "c3"

    def test_ranks_the_matching_document_first(self, index):
        assert index.search("assignment problem", 3)[0][0] == "c2"

    def test_returns_nothing_when_no_term_matches(self, index):
        assert index.search("zzzz", 3) == []

    def test_respects_the_limit(self, index):
        assert len(index.search("filter estimation state", 2)) <= 2

    def test_scores_descend(self, index):
        scores = [score for _, score in index.search("filter tracking estimation", 4)]
        assert scores == sorted(scores, reverse=True)

    def test_empty_index_is_not_an_error(self):
        assert BM25Index([], []).search("anything", 5) == []

    def test_length_normalisation_favours_the_shorter_document(self):
        short = "kalman filter"
        padded = "kalman filter " + " ".join(f"term{i}" for i in range(200))
        results = dict(BM25Index(["short", "long"], [short, padded]).search("kalman filter", 2))
        assert results["short"] > results["long"]


class TestFusion:
    def test_a_document_both_retrievers_found_wins(self):
        fused = reciprocal_rank_fusion(dense=["c4", "c1", "c2"], lexical=["c1", "c3"])
        assert fused[0].id == "c1"
        assert fused[0].matched == ["dense", "lexical"]

    def test_ranks_are_recorded_for_the_trace(self):
        fused = {f.id: f for f in reciprocal_rank_fusion(["c4", "c1"], ["c1", "c3"])}
        assert fused["c1"].dense_rank == 2
        assert fused["c1"].lexical_rank == 1
        assert fused["c3"].dense_rank is None

    def test_scores_descend(self):
        fused = reciprocal_rank_fusion(["a", "b", "c"], ["c", "d"])
        assert [f.rrf_score for f in fused] == sorted(
            (f.rrf_score for f in fused), reverse=True
        )

    def test_one_empty_ranking_passes_the_other_through(self):
        assert [f.id for f in reciprocal_rank_fusion([], ["a", "b"])] == ["a", "b"]

    def test_both_empty(self):
        assert reciprocal_rank_fusion([], []) == []

    def test_fusion_can_beat_either_input_ordering(self):
        # The point of RRF: something ranked second by both beats something
        # ranked first by only one.
        fused = reciprocal_rank_fusion(dense=["x", "shared"], lexical=["y", "shared"])
        assert fused[0].id == "shared"


@pytest.fixture(scope="module")
def reranker():
    from sextant.vector_db.retrieval import CrossEncoderReranker

    return CrossEncoderReranker()


class TestReranker:
    def test_scores_are_bounded(self, reranker):
        scores = reranker.score("what is a Kalman filter", list(DOCS.values()))
        assert all(0.0 <= score <= 1.0 for score in scores)

    def test_the_relevant_passage_scores_highest(self, reranker):
        scores = reranker.score("how do you estimate hidden state", list(DOCS.values()))
        assert scores.index(max(scores)) == 0

    def test_no_passages(self, reranker):
        assert reranker.score("anything", []) == []
