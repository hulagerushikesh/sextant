# Study 3: does it know when the answer is not there?

*The rule, written 2026-12-23 before any run. Results go underneath; this
section will not be edited. Reading behind it:
[`january-reading.md`](january-reading.md). Cost: ₹0.*

## Why

sextant stays silent when no passage scores 0.01 or more with the reranker. The
evidence for that cut-off is 15 unanswerable questions, 13 of them declined. The
likely range from so few is 60% to 98%.

## The cases

On NFCorpus, SciFact and FiQA, with today's index and full search. Cut-offs and
formulas are set on the practice splits; the test splits are used once.

| Case | How it is made | Right behaviour |
| --- | --- | --- |
| **Answerable** | a real question whose marked document is among the 25 reranked passages | answer |
| **Near-miss** | the same library's real questions, with every document marked relevant hidden before search | stay silent |
| **Off-topic** | FiQA's questions asked of the two medical libraries, and theirs asked of FiQA | stay silent |

NFCorpus and SciFact questions are not asked of each other: both are medical, so
an answer might exist. Real questions whose document search never found are
counted separately, as neither right nor wrong.

## The signals

All come free with a search that has already run.

1. Top reranker score: today's signal, at today's cut-off and at a re-set one
2. Average of the five best reranker scores
3. Spread of the 25 reranker scores
4. Top meaning-search similarity
5. How many of the ten best keyword and ten best meaning results are shared
6. A mix: logistic regression over 1 to 5

**One cut-off for every library.** An installed tool never sees marked
questions, so a cut-off per library would be cheating. Each signal's cut-off is
the one that catches the most off-topic questions while silencing at most 5% of
answerable ones on *every* practice split.

## The rule

A new signal replaces today's only if, on the test splits:

1. it catches at least **10 points** more off-topic questions than today's
   cut-off on average, and no fewer on any library;
2. it silences at most **5%** of answerable questions on every library;
3. on the project's own two question sets it declines at least as many
   unanswerable questions as today, and wrongly silences no more;
4. fitted with one library left out, it still meets 1 and 2 on that library.

If several pass, the simplest ships. If none does, today's cut-off stays, and the
results page gets the new, larger numbers.

**Near-miss results are reported whatever they are, and decide nothing.** Hidden
documents are not the only relevant ones: people never marked everything.

## The hand check

The owner reads 100 near-miss cases the search would have answered, drawn at
random, with the top passage. For each: does it really answer the question? That
share is how far the near-miss figure can be trusted, and it is published with it.

## What we expect, so that we can be wrong

Off-topic questions are mostly caught already, so rule 1 may be out of reach.
Near-misses mostly are not: the scores say "this is about your topic", not "this
holds your answer". If so, the honest product message is that silence means
something, and an answer still has to be read.

---

## 2026-12-25: the practice questions (the test questions are still unused)

5,399 searches with today's index, kept in `sextant/eval/not-in-documents.json`.
Practice splits: NFCorpus dev, SciFact train, FiQA dev.

| Library | Answerable | Marked document not found | Near-miss | Off-topic |
| --- | --- | --- | --- | --- |
| NFCorpus | 243 | 81 | 324 | 500 |
| SciFact | 725 | 84 | 809 | 500 |
| FiQA | 372 | 128 | 500 | 1,133 |

How often each signal stays silent, at its one cut-off for all three. High is
right for off-topic, and at most 5% is allowed for answerable.

| Signal | Cut-off | Answerable (NFCorpus, SciFact, FiQA) | Off-topic | Off-topic average, against today |
| --- | --- | --- | --- | --- |
| **Today** | 0.01 | 4.1%, 1.2%, 0.5% | 98.6%, 98.4%, 83.5% | 93.5% |
| 1. Top score, re-set | 0.0229 | 4.9%, 2.2%, 0.8% | 99.4%, 98.8%, 86.7% | +1.5 points |
| 2. Average of the best five | 0.0069 | 4.9%, 1.9%, 0.5% | 99.4%, 98.8%, 86.3% | +1.3 |
| 3. Spread | 0.0048 | 4.9%, 2.1%, 0.5% | 99.4%, 98.8%, 86.5% | +1.4 |
| 4. Meaning-search similarity | 0.3455 | 4.9%, 0.1%, 0.0% | 93.0%, 88.2%, 43.2% | −18.7 |
| 5. Shared results | 0 | none | none | silences nothing |
| 6. The mix | −1.086 | 4.9%, 1.4%, 0.5% | 99.6%, 99.8%, 81.3% | +0.1 |

**Near-misses are answered almost every time.** Today's cut-off stays silent on
19.1% of them on NFCorpus, 4.5% on SciFact and 1.2% on FiQA. The best re-set
signal reaches 27.5%, 6.3% and 3.0%.

What this says so far:

- Part 1 of the rule asks for 10 points more off-topic. Today's cut-off already
  catches 93.5% here, so even a perfect signal could add only 6.5. On questions
  like these, no signal can pass. The rule stands as written, and the test
  questions still decide.
- The five-point limit is used up by one library, NFCorpus, where today's
  cut-off already silences 4.1% of answerable questions. A higher cut-off has
  almost no room.
- The weak spot in off-topic is medical questions asked of the finance forum:
  40% of NFCorpus's (129 of 324) get an answer there, against 7% of SciFact's
  (58 of 809). Nobody has read them. Some may have a fair answer in the forum.

Limits: hiding a document takes it out of both searches, but the word counts
behind keyword search still include it, which moves those scores very slightly.
The cut-offs were measured on the same questions that set them, so expect the
test figures to be a little worse.

## 2026-12-28: the test questions, used once: today's cut-off stays

4,461 searches in 61 minutes, ₹0. The cut-offs are the ones set on 25 December.
**No signal passes the rule**, so nothing ships in place of today's cut-off.

| Library | Answerable | Marked document not found | Near-miss | Off-topic |
| --- | --- | --- | --- | --- |
| NFCorpus | 250 | 73 | 323 | 648 |
| SciFact | 270 | 30 | 300 | 648 |
| FiQA | 476 | 172 | 648 | 623 |

How often each stays silent (NFCorpus, SciFact, FiQA):

| Signal | Answerable (at most 5%) | Off-topic | Off-topic average, against today | Near-miss |
| --- | --- | --- | --- | --- |
| **Today** | 5.2%, 2.2%, 0.0% | 99.4%, 98.9%, 74.2% | 90.8% | 21.1%, 4.3%, 2.3% |
| 1. Top score, re-set | 7.6%, 3.0%, 0.6% | 100%, 99.2%, 78.3% | +1.7 points | 27.9%, 6.0%, 4.0% |
| 2. Average of the best five | 6.0%, 2.6%, 0.2% | 100%, 99.2%, 78.8% | +1.9 | 24.8%, 5.3%, 3.5% |
| 3. Spread | 7.2%, 2.6%, 0.4% | 100%, 99.2%, 78.3% | +1.7 | 26.6%, 5.7%, 3.5% |
| 4. Meaning-search similarity | 7.2%, 0.0%, 0.0% | 94.3%, 88.6%, 36.0% | -17.9 | 18.3%, 0.7%, 0.0% |
| 5. Shared results | none | none | silences nothing | none |
| 6. The mix | 10.0%, 2.6%, 0.0% | 100%, 98.9%, 75.6% | +0.7 | 30.3%, 6.0%, 0.8% |

- **Part 1 fails for all six:** the best gain is 1.9 points and the rule asks for 10.
  There were 9.2 to be had, so no signal could have passed. The practice questions had
  already shown this. **Part 2 fails too** for every signal that gains anything: each
  silences more than 5% of answerable questions on NFCorpus. Part 4 fails with each
  library left out. Part 3 was not run, because it could no longer change the outcome.
- **Today's own cut-off is a hair over that limit** on NFCorpus: 13 of 250, 5.2%
  (95% range 3% to 9%). It is kept because nothing beat it, not because it passed.
- **Near-misses are nearly always answered:** 79% on NFCorpus, 96% on SciFact, 98% on
  FiQA. We expected this. A result means "this is about your topic", not "this holds
  your answer".
- **The weak spot is the same as in practice:** NFCorpus's medical questions asked of the
  finance forum. 140 of 323 get an answer, against 21 of 300 of SciFact's. Nobody has
  read them, and some may have a fair answer there.

`judge` first refused to run: the guard that protects the cut-offs once test cases exist
also caught `judge` with its default split. It was run with the test split named, which
changes nothing it computes, and the guard is fixed.

The hand check of 100 near-misses follows. It decides nothing, and says how far the
near-miss figures can be trusted.

## 2026-12-28: the hand check: 14 of 100 were answered after all

**Read by Claude, not by a person.** The rule gives this to the owner, who asked Claude
to do it because the subjects are medicine, science and finance. It was one reading by a
language model, so it is weaker than the check planned.

The 100 were drawn at random (seed 29) from the 1,175 near-misses that search answered.
For each, the top passage was read against the question. The marks were defined before
reading, with one line added after three cases, because many NFCorpus "questions" are only
a topic such as "taro". They are kept in
[`near-miss-marks.json`](../sextant/eval/near-miss-marks.json).

| Library | Read | Answers it | Answers part of it | Does not |
| --- | --- | --- | --- | --- |
| NFCorpus | 23 | 3 | 14 | 6 |
| SciFact | 26 | 2 | 7 | 17 |
| FiQA | 51 | 9 | 15 | 27 |
| **All** | **100** | **14** (95% range 8 to 22) | **36** | **50** |

- **The near-miss figures mostly stand.** In half the cases the top passage does not
  answer, and search returned it anyway. In 14 it was right to.
- **Another 36 are arguable.** Counting them as answered makes it 50 (40 to 60). So the
  near-miss figures overstate the failure, by somewhere between a seventh and a half.
- Only the top passage was read. A lower one may have answered, so 14 is a low count.
- Typical of the 50: asked about artificial colours, it returned artificial sweeteners;
  asked for a structured collar in finance, it returned white-collar crime.

This decides nothing, as the rule says. Study 3 is complete.
