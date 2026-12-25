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
