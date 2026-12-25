"""Study 2's question writer: asks once, pays once, and never past the stop."""

from __future__ import annotations

import asyncio
import json
import threading
from collections import Counter
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
from google.genai import errors, types

from sextant.eval import selftest_settings as study
from sextant.vector_db import selftest

LITE, FLASH = study.WRITERS


def _corpus(documents: int, passages: int = 2) -> dict[str, tuple[str, dict[str, Any]]]:
    return {
        f"d{d}#{p}": (f"word{d} " * 30, {"document_id": f"d{d}"})
        for d in range(documents)
        for p in range(passages)
    }


def _drawn(size: int = 3, sets: tuple[str, ...] = ("nfcorpus",)) -> dict[str, Any]:
    return {
        name: {
            "passages": [
                {"passage_id": f"{name}{i}#0", "document_id": f"{name}{i}", "text": f"text {i}"}
                for i in range(size)
            ]
        }
        for name in sets
    }


def _pair(passage_id: str, short: str = "few words") -> dict[str, str]:
    return {"passage_id": passage_id, "question": f"what is {passage_id}?", "short": short}


class _Models:
    """Answers every passage it is sent, unless `answer` says otherwise. Counts
    how many calls are open at once, and what it has truly billed."""

    def __init__(self, answer=None, tier: str | None = "flex", tokens=(1_000, 100, 100)):
        self.answer = answer or (lambda call, ids: json.dumps([_pair(i) for i in ids]))
        self.tier = tier
        self.tokens = tokens
        self.calls: list[dict[str, Any]] = []
        self.open = self.most_open = 0

    async def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        number = len(self.calls)
        self.open += 1
        self.most_open = max(self.most_open, self.open)
        await asyncio.sleep(0)
        self.open -= 1
        ids = [p["passage_id"] for p in json.loads(kwargs["contents"])]
        text = self.answer(number, ids)
        sent, answered, thinking = self.tokens
        return SimpleNamespace(
            text=text,
            model_version="answered-by-this",
            candidates=[SimpleNamespace(finish_reason=types.FinishReason.STOP)],
            sdk_http_response=SimpleNamespace(
                headers={"X-Gemini-Service-Tier": self.tier} if self.tier else {}
            ),
            usage_metadata=SimpleNamespace(
                prompt_token_count=sent,
                candidates_token_count=answered,
                thoughts_token_count=thinking,
            ),
        )


async def _no_wait(seconds: float) -> None:
    pass


def _write(models: _Models, drawn, payload=None, saves=None):
    payload = {} if payload is None else payload
    saves = [] if saves is None else saves
    asyncio.run(
        study.write(
            SimpleNamespace(models=models),
            drawn,
            payload,
            lambda: saves.append(json.dumps(payload)),
            sleep=_no_wait,
        )
    )
    return payload


class TestTheRuleItWasWrittenFor:
    def test_the_numbers_are_the_written_ones(self):
        assert (study.SIZE, study.SEED, study.SHORT_WORDS) == (200, 29, 8)
        assert set(study.SETS) == {"nfcorpus", "scifact", "fiqa", "arguana", "scidocs"}
        assert len(study.WRITERS) == 2 and set(study.WRITERS) == set(study.PRICES)
        assert study.BATCH == selftest.MAX_SIZE

    def test_the_stop_is_below_the_owners_eighty_rupees(self):
        assert study.STOP_USD * 92.91 < 80


class TestTheDraw:
    def test_every_passage_is_from_another_document(self):
        got = study.draw_passages(_corpus(30), size=20)
        assert len({p["document_id"] for p in got["passages"]}) == 20
        assert got["eligible_passages"] == 60 and got["documents"] == 30

    def test_it_is_the_products_own_draw(self):
        corpus = _corpus(30)
        product = selftest.sample(corpus, size=20, seed=29)["passages"]
        assert [p["passage_id"] for p in study.draw_passages(corpus, size=20)["passages"]] == [
            p["passage_id"] for p in product
        ]

    def test_too_few_documents_is_refused_not_filled_with_seconds(self):
        with pytest.raises(ValueError, match="20 passages from 15 documents"):
            study.draw_passages(_corpus(15), size=20)

    def test_the_users_own_test_still_stops_at_fifty(self):
        with pytest.raises(ValueError, match="between 1 and 50"):
            selftest.sample(_corpus(60), size=51)


class TestWhatIsAccepted:
    def test_a_pair_for_a_passage_that_was_asked_about(self):
        assert study.accepted([_pair("a")], ["a"]) == [_pair("a")]

    @pytest.mark.parametrize(
        "bad",
        [
            _pair("other"),
            {"passage_id": "a", "question": "why?"},
            {"passage_id": "a", "question": " ", "short": "why"},
            _pair("a", short="one two three four five six seven eight nine"),
            "not an object",
        ],
    )
    def test_anything_else_is_left_out(self, bad):
        assert study.accepted([bad], ["a"]) == []

    def test_eight_words_are_short_enough(self):
        eight = "one two three four five six seven eight"
        assert study.accepted([_pair("a", short=eight)], ["a"])[0]["short"] == eight

    def test_the_first_of_two_answers_counts(self):
        got = study.accepted([_pair("a", "first"), _pair("a", "second")], ["a"])
        assert [q["short"] for q in got] == ["first"]

    def test_an_answer_that_is_not_a_list_is_nothing(self):
        assert study.accepted({"passage_id": "a"}, ["a"]) == []


class TestOneCall:
    def _ask(self, models: _Models, budget: study.Budget | None = None, model: str = LITE):
        async def go():
            return await study.ask(
                SimpleNamespace(models=models),
                model,
                _drawn()["nfcorpus"]["passages"],
                budget or study.Budget(),
                sleep=_no_wait,
            )

        return asyncio.run(go())

    def test_it_sends_the_tools_instructions_and_the_passages_only(self):
        models = _Models()
        self._ask(models)
        sent = models.calls[0]
        assert sent["config"].system_instruction.startswith(selftest.INSTRUCTIONS)
        assert sent["config"].service_tier is types.ServiceTier.FLEX
        assert json.loads(sent["contents"])[0] == {"passage_id": "nfcorpus0#0", "text": "text 0"}

    def test_half_price_only_when_the_service_says_flex(self):
        # 1,000 in at $0.25 and 200 out, thinking included, at $1.50, per million.
        full = (1_000 * 0.25 + 200 * 1.50) / 1_000_000
        assert self._ask(_Models())[1]["usd"] == pytest.approx(full / 2)
        assert self._ask(_Models(tier="standard"))[1]["usd"] == pytest.approx(full)
        assert self._ask(_Models(tier=None))[1]["usd"] == pytest.approx(full)

    def test_the_record_says_which_model_answered(self):
        assert self._ask(_Models())[1]["answered_by"] == "answered-by-this"

    def test_an_answer_cut_off_is_nothing_but_is_paid_for(self):
        budget = study.Budget()
        kept, record = self._ask(_Models(lambda call, ids: '[{"passage_id": "nf'), budget)
        assert kept == [] and record["usd"] > 0
        assert budget.spent == pytest.approx(record["usd"])

    def test_no_room_is_waited_out_and_costs_nothing(self):
        def busy(call, ids):
            if call < 3:
                raise errors.APIError(503, {"error": {"message": "no room"}})
            return json.dumps([_pair(i) for i in ids])

        budget = study.Budget()
        models = _Models(busy)
        kept, record = self._ask(models, budget)
        assert len(models.calls) == 3 and len(kept) == 3
        assert budget.spent == pytest.approx(record["usd"])

    def test_a_call_that_never_left_is_tried_again_for_nothing(self):
        def offline(call, ids):
            if call == 1:
                raise httpx.ConnectError("no network")
            return json.dumps([_pair(i) for i in ids])

        budget = study.Budget()
        kept, record = self._ask(_Models(offline), budget)
        assert len(kept) == 3 and budget.spent == pytest.approx(record["usd"])

    def test_an_empty_balance_is_not_retried(self):
        def empty(call, ids):
            raise errors.APIError(402, {"error": {"message": "credits are depleted"}})

        budget = study.Budget()
        models = _Models(empty)
        with pytest.raises(errors.APIError, match="depleted"):
            self._ask(models, budget)
        assert len(models.calls) == 1 and budget.spent == 0

    def test_an_answer_lost_on_the_way_back_counts_as_its_worst_cost(self):
        def lost(call, ids):
            raise httpx.ReadTimeout("no answer")

        budget = study.Budget()
        with pytest.raises(httpx.ReadTimeout):
            self._ask(_Models(lost), budget)
        assert budget.spent > study.cost(LITE, 0, study.MAX_OUTPUT_TOKENS) * 0.99


class TestTheConnection:
    """The real SDK against a server on this machine: nothing leaves it."""

    @pytest.fixture
    def served(self):
        seen: list[dict[str, Any]] = []

        class Handler(BaseHTTPRequestHandler):
            answer: bytes | None = None

            def log_message(self, *args):
                pass

            def do_POST(self):
                seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                if Handler.answer is None:  # hang up without a word
                    self.close_connection = True
                    return
                self.send_response(200)
                self.send_header("x-gemini-service-tier", "flex")
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(Handler.answer)))
                self.end_headers()
                self.wfile.write(Handler.answer)

        server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        yield Handler, seen, f"http://127.0.0.1:{server.server_port}"
        server.shutdown()
        server.server_close()

    def _ask(self, url: str, budget: study.Budget):
        async def go():
            client = study.connect("not-a-key", base_url=url)
            return await study.ask(
                client, LITE, _drawn()["nfcorpus"]["passages"], budget, sleep=_no_wait
            )

        return asyncio.run(go())

    def test_a_dropped_call_is_sent_once_and_counted_in_full(self, served):
        _, seen, url = served
        budget = study.Budget()
        with pytest.raises(httpx.RemoteProtocolError):
            self._ask(url, budget)
        assert len(seen) == 1
        assert budget.spent > study.cost(LITE, 0, study.MAX_OUTPUT_TOKENS) * 0.99

    def test_the_tier_and_the_price_survive_the_sdk(self, served):
        handler, seen, url = served
        text = json.dumps([_pair(f"nfcorpus{i}#0") for i in range(3)])
        content = {"role": "model", "parts": [{"text": text}]}
        handler.answer = json.dumps(
            {
                "candidates": [{"content": content, "finishReason": "STOP"}],
                "usageMetadata": {
                    "promptTokenCount": 1_000,
                    "candidatesTokenCount": 150,
                    "thoughtsTokenCount": 50,
                },
                "modelVersion": "the-one-that-answered",
            }
        ).encode()
        kept, record = self._ask(url, study.Budget())
        assert seen[0]["serviceTier"] == "flex" and len(kept) == 3
        assert record["usd"] == pytest.approx(study.cost(LITE, 1_000, 200, flex=True))
        assert (record["billed_tier"], record["ended"]) == ("flex", "STOP")
        assert record["answered_by"] == "the-one-that-answered"


class TestTheStop:
    def test_a_call_that_could_pass_it_is_not_made(self):
        models = _Models()
        payload = {"spent_usd": study.STOP_USD - 0.01}
        with pytest.raises(study.OverBudget):
            _write(models, _drawn(), payload)
        assert models.calls == [] and payload["spent_usd"] == study.STOP_USD - 0.01

    def test_a_long_run_never_spends_past_it(self):
        # Every call runs to its longest answer at full price.
        models = _Models(tier=None, tokens=(20_000, study.MAX_OUTPUT_TOKENS, 0))
        payload: dict[str, Any] = {}
        with pytest.raises(study.OverBudget):
            _write(models, _drawn(200, study.SETS), payload)
        billed = sum(
            study.cost(call["model"], 20_000, study.MAX_OUTPUT_TOKENS) for call in models.calls
        )
        assert payload["spent_usd"] == pytest.approx(billed)
        # The sent text is worth fewer tokens than this fake bills, hence the slack.
        assert 0.6 < billed < study.STOP_USD + study.AT_ONCE * study.cost(FLASH, 20_000, 0)

    def test_an_open_call_is_waited_for_before_giving_up(self):
        async def go():
            budget = study.Budget(stop=1.0)
            await budget.hold(0.6)
            waiting = asyncio.create_task(budget.hold(0.6))
            await asyncio.sleep(0)
            assert not waiting.done()
            budget.settle(0.6, 0.1)
            await waiting
            with pytest.raises(study.OverBudget):
                budget.settle(0.6, 0.5)
                await budget.hold(0.6)

        asyncio.run(go())


class TestTheWholeRun:
    def test_every_passage_gets_a_pair_from_both_writers_in_order(self):
        models = _Models()
        payload = _write(models, _drawn(120, ("nfcorpus", "fiqa")))
        for name in ("nfcorpus", "fiqa"):
            for model in study.WRITERS:
                pairs = payload["sets"][name]["writers"][model]
                assert [q["passage_id"] for q in pairs] == [f"{name}{i}#0" for i in range(120)]
        assert models.most_open <= study.AT_ONCE
        assert payload["spent_usd"] == pytest.approx(sum(c["usd"] for c in payload["calls"]))

    def test_what_is_missing_is_asked_again_and_nothing_else(self):
        def forgetful(call, ids):
            return json.dumps([_pair(i) for i in (ids if len(ids) == 1 else ids[1:])])

        models = _Models(forgetful)
        payload = _write(models, _drawn(3))
        assert [len(json.loads(c["contents"])) for c in models.calls] == [3, 3, 1, 1]
        assert all(len(w) == 3 for w in payload["sets"]["nfcorpus"]["writers"].values())

    def test_a_finished_run_makes_no_call(self):
        payload = _write(_Models(), _drawn())
        again = _Models()
        _write(again, _drawn(), payload)
        assert again.calls == []

    def test_a_failure_keeps_what_was_paid_for_and_the_next_run_goes_on(self):
        def fails_later(call, ids):
            if call > 3:
                raise errors.APIError(402, {"error": {"message": "depleted"}})
            return json.dumps([_pair(i) for i in ids])

        drawn = _drawn(150)
        saves: list[str] = []
        with pytest.raises(errors.APIError):
            _write(_Models(fails_later), drawn, saves=saves)
        saved = json.loads(saves[-1])
        kept = sum(len(w) for w in saved["sets"]["nfcorpus"]["writers"].values())
        assert kept == 150 and saved["spent_usd"] > 0

        rest = _Models()
        _write(rest, drawn, saved)
        assert len(rest.calls) == 3
        assert all(len(w) == 150 for w in saved["sets"]["nfcorpus"]["writers"].values())

    def test_an_answer_with_nothing_usable_stops_the_run(self):
        models = _Models(lambda call, ids: "[]")
        with pytest.raises(study.NothingUsable):
            _write(models, _drawn(200, study.SETS))
        assert len(models.calls) == len(study.WRITERS), "one call each, not forty"

    def test_an_answer_lost_on_the_way_is_asked_for_again(self):
        def drops_the_fourth(call, ids):
            if call == 4:
                raise httpx.RemoteProtocolError("hung up")
            return json.dumps([_pair(i) for i in ids])

        payload = _write(_Models(drops_the_fourth), _drawn(100))
        assert all(len(w) == 100 for w in payload["sets"]["nfcorpus"]["writers"].values())
        told = sum(c["usd"] for c in payload["calls"])
        assert payload["lost_answers"] == 1 and payload["spent_usd"] > told + 0.03

    def test_answers_lost_again_and_again_stop_the_run(self):
        def drops(call, ids):
            raise httpx.RemoteProtocolError("hung up")

        models = _Models(drops)
        with pytest.raises(httpx.RemoteProtocolError):
            _write(models, _drawn(200, study.SETS))
        assert len(models.calls) <= study.LOST + study.AT_ONCE

    def test_no_network_stops_the_run_and_costs_nothing(self):
        def offline(call, ids):
            raise httpx.ConnectError("no network")

        models = _Models(offline)
        payload: dict[str, Any] = {}
        with pytest.raises(httpx.ConnectError):
            _write(models, _drawn(200, study.SETS), payload)
        tries = len(study.WAITS) + 1
        assert len(models.calls) == len(study.WRITERS) * tries
        assert payload["spent_usd"] == 0 and "lost_answers" not in payload

    def test_a_leftover_that_fails_once_does_not(self):
        def fails_once(call, ids):
            if len(ids) == 1 and call <= 6:
                return "[]"
            return json.dumps([_pair(i) for i in ids])

        payload = _write(_Models(fails_once), _drawn(51))
        assert all(len(w) == 51 for w in payload["sets"]["nfcorpus"]["writers"].values())
        assert any(c["kept"] == 0 for c in payload["calls"])

    def test_questions_never_meet_other_passages(self):
        payload = _write(_Models(), _drawn())
        other = _drawn()
        other["nfcorpus"]["passages"][0]["text"] = "changed"
        with pytest.raises(ValueError, match="other passages"):
            _write(_Models(), other, payload)


class TestTheReport:
    def test_it_counts_what_is_missing_and_what_is_copied(self):
        drawn = _drawn(2, study.SETS)
        text = "a passage of ten words that a lazy writer copies"
        drawn["fiqa"]["passages"][0]["text"] = text
        payload = _write(_Models(), drawn)
        pairs = payload["sets"]["fiqa"]["writers"][LITE]
        pairs[0]["question"] = text + "?"
        pairs.pop()
        got = study.report(payload, drawn)
        assert got["missing"] == 1
        row = next(r for r in got["rows"] if (r["set"], r["writer"]) == ("fiqa", LITE))
        assert (row["pairs"], row["copied"], row["longest_short"]) == (1, 1, 2)
        assert sum(r["copied"] for r in got["rows"]) == 1

    def test_nothing_written_yet_is_all_missing(self):
        assert study.report({"sets": {}}, _drawn(2, study.SETS))["missing"] == 2 * 2 * 5


class TestTheReadingSheet:
    def _chosen(self, payload=None):
        drawn = _drawn(12, study.SETS)
        return study.reading(payload or _write(_Models(), drawn), drawn)

    def test_ten_per_writer_per_set_and_the_same_ones_every_time(self):
        drawn = _drawn(12, study.SETS)
        payload = _write(_Models(), drawn)
        chosen = study.reading(payload, drawn)
        counts = Counter((c["set"], c["writer"]) for c in chosen)
        assert counts == {(s, w): 10 for s in study.SETS for w in study.WRITERS}
        assert len({(c["writer"], c["passage_id"]) for c in chosen}) == 100
        for one in payload["sets"].values():  # the order they were saved in is luck
            for pairs in one["writers"].values():
                pairs.reverse()
        assert study.reading(payload, drawn) == chosen

    def test_each_question_sits_beside_its_own_passage(self):
        for one in self._chosen():
            assert one["text"] == f"text {one['passage_id'].split('#')[0][len(one['set']) :]}"

    def test_the_page_hides_the_writer_and_treats_passages_as_text(self):
        chosen = self._chosen()
        chosen[0]["text"] = "<script>bad()</script> @TOTAL@"
        page = study.sheet(chosen)
        assert not any(w in page for w in study.WRITERS)
        assert "<script>bad" not in page and "&lt;script&gt;bad()&lt;/script&gt; @TOTAL@" in page
        assert page.count("<article>") == 100 and page.count('type="radio"') == 300


class TestClaudesOwnSet:
    def _written(self, drawn, folder, change=lambda name, questions: questions):
        study.hand_out(drawn, folder)
        for name in study.SETS:
            shown = json.loads((folder / name / "sample.json").read_text())["passages"]
            questions = [{"passage_id": p["passage_id"], "question": "what?"} for p in shown]
            (folder / name / "questions.json").write_text(json.dumps(change(name, questions)))

    def test_only_the_tools_words_and_the_first_fifty_go_out(self, tmp_path):
        drawn = _drawn(60, study.SETS)
        study.hand_out(drawn, tmp_path)
        shown = json.loads((tmp_path / "fiqa" / "sample.json").read_text())
        assert shown["instructions"] == selftest.INSTRUCTIONS
        assert set(shown) == {"instructions", "passages"}
        assert [p["passage_id"] for p in shown["passages"]] == [f"fiqa{i}#0" for i in range(50)]

    def test_they_come_back_in_the_order_drawn(self, tmp_path):
        drawn = _drawn(60, study.SETS)
        self._written(drawn, tmp_path, lambda name, questions: questions[::-1])
        taken = study.take_in(drawn, tmp_path, "someone")
        assert taken["writer"] == "someone"
        ids = [q["passage_id"] for q in taken["sets"]["scidocs"]["questions"]]
        assert ids == [f"scidocs{i}#0" for i in range(50)]

    @pytest.mark.parametrize(
        "change",
        [
            lambda name, q: q[1:],
            lambda name, q: [*q[1:], q[1]],
            lambda name, q: [*q, q[0]],
            lambda name, q: [{**q[0], "question": " "}, *q[1:]],
        ],
    )
    def test_a_missing_doubled_or_empty_one_is_refused(self, tmp_path, change):
        drawn = _drawn(60, study.SETS)
        self._written(drawn, tmp_path, change)
        with pytest.raises(ValueError):
            study.take_in(drawn, tmp_path, "someone")


class TestTheOtherIndexes:
    @pytest.mark.parametrize("left", ["nfcorpus", "nfcorpus.part"])
    def test_one_already_there_or_cut_short_is_not_touched(self, tmp_path, left):
        there = tmp_path / "beir-index-chunk_150" / left
        there.mkdir(parents=True)
        with pytest.raises(SystemExit):
            study.index("nfcorpus", "chunk_150", tmp_path / "beir-index")
        assert there.is_dir() and not list(there.iterdir())


def test_a_save_cut_short_keeps_the_last_one(tmp_path, monkeypatch):
    out = tmp_path / "out.json"
    study._save(out, {"a": 1})
    monkeypatch.setattr(study.json, "dumps", lambda *a, **k: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        study._save(out, {"a": 2})
    assert out.read_text() == '{\n "a": 1\n}\n'
