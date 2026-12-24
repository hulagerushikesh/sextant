# Fixing the keyword stage

*Started 2026-12-22, chosen by the owner that day. Cost: ₹0, no download:
the three public sets and their indexes were already on the laptop from
milestone 28.*

## Why this one

On the public sets sextant's keyword search is the weakest of the four
stages ([`public-sets.md`](public-sets.md)). It loses to the published
keyword search (Elasticsearch, in the BEIR paper) on all three sets, by
0.026, 0.030 and 0.020. On FiQA it does harm: meaning search alone scores
0.372, mixing the keyword results in drops that to 0.341, and the last step
only climbs back to 0.375. The results page has to say this on its first
screen.

The most likely cause is that sextant's keyword search matches whole words
only. "Filters" and "filter", "invested" and "investment" count as
different words. Elasticsearch's English setting cuts words to a common stem
first, using Porter's 1980 rules. Its scoring constant (k1) is also 1.2,
against sextant's 1.5.

## The candidates, fixed before any run

| Name | Change |
| --- | --- |
| `base` | today's keyword search, the control |
| `k12` | scoring constant k1 1.2 instead of 1.5 |
| `k09b4` | k1 0.9 and b 0.4, the values the Anserini toolkit uses for BEIR |
| `plural` | English plurals cut to the singular only |
| `porter` | every English word cut to its Porter stem |
| `porter_k12` | Porter stems and k1 1.2 |
| `porter_k09b4` | Porter stems, k1 0.9 and b 0.4 |

Stemming touches words written in plain English letters only. Marathi,
Hindi, numbers and codes such as `trk-4471` pass through unchanged. The
Porter stemmer is written into sextant, about 150 lines with no new library.
Before it is used, it must reproduce every one of the 77 worked examples in
Porter's paper.

## The rule, written before any run

**Choosing.** Every candidate is scored, keyword stage alone, on splits the
published figures do not use: NFCorpus `dev` (324 questions), SciFact
`train` (809) and FiQA `dev` (500). The candidate with the highest average
nDCG@10 over the three goes forward. If none beats `base` by at least
**0.005** on that average, the keyword stage stays as it is and this note
records the idea as rejected, with its numbers.

**Adopting.** The chosen candidate then gets **one** run on the three `test`
splits, all four stages, with the committed command. It is adopted only if
all of these hold:

1. Keyword search alone rises on at least two of the three test sets and
   falls on none by more than 0.005.
2. The full pipeline (after the reranker) falls on no set by more than
   0.005.
3. `sextant-eval --check` passes on the project's own question sets: no
   figure in any stage falls by more than its 0.02 tolerance.
4. Building the keyword index over FiQA's 85,362 passages takes no more than
   twice as long as today. That build is the wait before a new library's
   first answer.
5. The whole gate passes, including the Marathi and Hindi tests.

If any of these fails, nothing ships and the numbers are written here. The
test splits are not used to choose. If the chosen candidate fails, the
runner-up does not get a second try on them.

## Results

### Choosing (2026-12-22)

The stemmer reproduced all 77 of the paper's examples first. Keyword stage
alone, nDCG@10, on the three tuning splits:

| Candidate | NFCorpus dev | SciFact train | FiQA dev | Average | vs `base` |
| --- | --- | --- | --- | --- | --- |
| `base` | 0.2619 | 0.6483 | 0.2204 | 0.3769 | — |
| `k12` | 0.2608 | 0.6442 | 0.2257 | 0.3769 | +0.000 |
| `k09b4` | 0.2605 | 0.6478 | 0.2303 | 0.3795 | +0.003 |
| `plural` | 0.2836 | 0.6653 | 0.2292 | 0.3927 | +0.016 |
| `porter` | 0.2848 | 0.6805 | 0.2489 | 0.4047 | +0.028 |
| `porter_k12` | 0.2821 | 0.6829 | 0.2500 | 0.4050 | +0.028 |
| **`porter_k09b4`** | 0.2835 | 0.6831 | 0.2577 | **0.4081** | **+0.031** |

**`porter_k09b4` goes forward.** It clears the 0.005 bar six times over.
Stemming does almost all the work. The scoring constants alone move the
average by 0.003 at most, and only add to stemming on FiQA. Before any of
these runs, the harness reproduced the committed NFCorpus test figure for
`base` exactly (0.2993).

### Adopting (2026-12-22): adopted

One run on the test splits with the committed command, over the kept
indexes. Before is the committed run from milestone 28.

| Set | Keyword alone | Fused | Full pipeline | Published BM25 |
| --- | --- | --- | --- | --- |
| NFCorpus | 0.2993 → **0.3196** (+0.020) | 0.3377 → 0.3474 | 0.3635 → 0.3684 (+0.005) | 0.325 |
| SciFact | 0.6348 → **0.6675** (+0.033) | 0.6877 → 0.7183 | 0.7004 → 0.6990 (−0.001) | 0.665 |
| FiQA | 0.2157 → **0.2319** (+0.016) | 0.3414 → 0.3582 | 0.3752 → 0.3764 (+0.001) | 0.236 |

1. Keyword alone rose on all three. **Pass.**
2. The full pipeline's worst move is −0.0014 on SciFact, inside 0.005.
   **Pass.**
3. `sextant-eval --check`: no regressions. On the project's own
   question set, keyword search's first-result hit rate went from 0.782 to
   0.873, fused from 0.909 to 0.945. On the 38-question set over a 144-page
   PDF, nothing fell, and fused rose from 0.882 to 0.912. **Pass.**
4. Building the keyword index over FiQA's 85,362 passages took 4.8 s
   against 6.3 s before. That is three runs each, taken in turn, best of
   three. Stems leave fewer distinct words to count. **Pass.**
5. Whole gate green. **Pass.**

**What it does not fix.** The gap to the published BM25 is down from
0.020–0.030 to 0.004–0.005 on NFCorpus and FiQA, and on SciFact sextant
now wins. On FiQA, fusing still costs something: 0.358 against meaning
search's 0.373, where it cost 0.031 before.

**What it uncovered.** On SciFact the fused list is now better than the
reranked one, 0.718 against 0.699. Before the stemmer, the reranker added
0.013. The reranker reads only the top 25. On SciFact it now pulls down a
list that keyword search had made good. This is a new question, recorded
as one line in the plan's parked list. It is not fixed here.

**Records kept true.** Two older experiments were measured against the
committed run from November: the re-test of rejected ideas and the
self-test's honesty check. That run is frozen as
`sextant/eval/public-sets-2026-11.json`, and their checks read it. The
launch article's figures were updated, with a dated note saying so.

The timings on the results page come from this run. Another heavy job was
running on the laptop at the same time, so they read slow. Search quality
does not depend on timing.

*Re-checked question by question 2026-12-24 ([`error-bars.md`](error-bars.md)):* the gain
in keyword search alone is real on NFCorpus; on SciFact it just misses and on
FiQA it cannot be told from luck. On the full search the change is within 0.01
on every set: too small to matter. It stays.
