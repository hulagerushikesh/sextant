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

*Not run yet.*
