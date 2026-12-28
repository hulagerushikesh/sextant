# Study 1: how sure are we of our own results?

*The rule, written 2026-12-23 before any run. Results go underneath; this
section will not be edited. Reading behind it:
[`january-reading.md`](january-reading.md). Cost: ₹0.*

## Why

Every public-set decision so far compared two averages against a fixed limit,
usually 0.005. A free check on kept results (2026-12-23) put a range on one such
difference, reranked against fused search. The smallest change that comparison
could reliably see was 0.015 on NFCorpus, 0.020 on SciFact and 0.023 on FiQA. So
a limit of 0.005 may have been reading noise.

## What is re-checked

Per-question nDCG@10 is kept for both sides of each comparison, on the same
questions the decision used.

| # | Decision | Compared | Questions |
| --- | --- | --- | --- |
| 1 | Word stems adopted | keyword search, new against old | three test sets |
| 2 | Same | full search, new against old | three test sets |
| 3 | Blend (`rank_mix`) not adopted | blend against today's | three test sets |
| 4 | Jina tiny reranker not adopted | it against today's | three practice splits |
| 5 | 150-token passages rejected | full search | NFCorpus test |
| 6 | bge-small rejected | meaning search | FiQA test |

Rows 5 and 6 need indexes that Study 2 builds, so they come later. They compare
under today's code, not November's. Of the three rerankers only the closest is
re-run; the other two were further behind.

## The test

- **Range:** the 95% range of the average difference, from 10,000 redraws of the
  questions, keeping each question's two scores together.
- **Chance:** a two-sided paired sign-flip test, 10,000 draws. Across all the
  comparisons in the table the p-values get Holm's correction, because with
  this many looks one will seem real by luck.

## The words we will use

| Verdict | When |
| --- | --- |
| **Too small to matter** | the whole range lies within ±0.01 |
| **Real** | otherwise, and the corrected p-value is below 0.05 |
| **Cannot tell** | anything else |

The draft plan said "chance" for the last one. That claims too much: a test that
finds nothing has not shown there is nothing.

## What follows from a verdict

- **No past decision is reversed by this study.** The same questions cannot both
  raise a doubt and settle it. A "cannot tell" on a rejected idea earns it one
  new trial on questions not used before.
- **A shipped change found not real stays**, and the results page says so.

## The rule for new experiments, from today

This replaces the fixed 0.005 limit. The project's own gate (0.02 on its own
question sets) is unchanged.

1. **Choose** on practice splits: the average gain over the sets must have a 95%
   range wholly above zero. If several ideas compete, their p-values are
   corrected together and the winner's must still be below 0.05.
2. **Adopt** after one run on the test splits, only if no set shows a real fall,
   and on every set the range rules out a loss of 0.02 or more.

Known cost of this rule: on a set of 300 questions an idea that changes nothing
can still fail step 2, because the range is wide. That is the honest answer at
that size: not enough questions to be sure.

---

## Results, rows 1 to 4 (run 2026-12-24)

Both sides of each comparison were scored again on all 2,904 questions, on the
same kept indexes. Rows 5 and 6 wait for Study 2. Until then they are counted
in the correction as if they had shown nothing, which can only make today's
corrected p-values larger: a "real" below stays real when they arrive. That was
fixed before any full set's result was seen.

| # | Set | Change | 95% range | Verdict | Corrected p |
| --- | --- | --- | --- | --- | --- |
| 1 | NFCorpus | +0.0203 | +0.0109 to +0.0304 | real gain | 0.003 |
| 1 | SciFact | +0.0324 | +0.0101 to +0.0554 | cannot tell | 0.052 |
| 1 | FiQA | +0.0160 | +0.0005 to +0.0316 | cannot tell | 0.480 |
| 2 | NFCorpus | +0.0045 | −0.0000 to +0.0094 | too small to matter | 0.529 |
| 2 | SciFact | −0.0015 | −0.0079 to +0.0050 | too small to matter | 1.000 |
| 2 | FiQA | +0.0014 | −0.0060 to +0.0095 | too small to matter | 1.000 |
| 3 | NFCorpus | −0.0058 | −0.0154 to +0.0033 | cannot tell | 1.000 |
| 3 | SciFact | +0.0232 | +0.0042 to +0.0435 | cannot tell | 0.256 |
| 3 | FiQA | +0.0047 | −0.0053 to +0.0148 | cannot tell | 1.000 |
| 4 | NFCorpus | +0.0013 | −0.0080 to +0.0107 | cannot tell | 1.000 |
| 4 | SciFact | −0.0003 | −0.0111 to +0.0107 | cannot tell | 1.000 |
| 4 | FiQA | −0.0143 | −0.0279 to −0.0010 | cannot tell | 0.466 |

1 is word stems on keyword search alone, 2 the same on the full search, 3 the
blend, 4 the Jina tiny reranker. Of 12 comparisons, **1 is real, 3 are too small
to matter and 8 cannot be told**.

**Word stems did what they were built to do, and the user barely sees it.**
Keyword search alone rose on all three sets, surely on NFCorpus. SciFact is the
near miss: its own p-value is 0.004, and allowing for 14 comparisons puts it at
0.052, just past the line. On the full search, which is what people use, the
change is within 0.01 either way on every set. That is a firm answer, not a
missing one. The change stays, by the rule; it also made the keyword index
quicker to build.

**The two rejections were not shown to be right or wrong.** The blend was turned
down for falling 0.0058 on NFCorpus against a limit of 0.005. That fall could be
chance, and so could its rise on SciFact once all the looks are counted. On these
three sets the new rule's second step would raise no objection to it: no set
shows a real fall, and a loss of 0.02 is ruled out on each. **That does not
reverse the decision.** These questions raised the doubt, so they cannot settle
it, and the new rule's first step has not been run for it. The blend has earned
one trial on questions not used before.

The Jina tiny reranker is level on two sets. On FiQA it is 0.014 lower, and there
a loss of 0.02 is not ruled out. It is the weaker case for a second trial.

**The old limit of 0.005 was finer than these questions can read.** Half the width of these ranges on
the full search is about 0.005 to 0.008 when one stage changes a little, and
0.009 to 0.020 when the final order changes.

## The same check on the stages (not in the rule)

These were not decisions in the table, so read them as description. Corrected
across the six:

- Fusing keyword with meaning search is a real gain over meaning search alone on
  NFCorpus (+0.034) and SciFact (+0.044). On FiQA it is 0.015 lower, too close
  to call.
- Reranking is a real gain over the fused list on NFCorpus only (+0.021). FiQA's
  +0.018 just misses, and SciFact's −0.019 is too close to call.

Against published figures only our own side has a range, because the published
runs give averages. The full search is above the paper's BM25 + cross-encoder on
all three sets, and by more than its range **only on FiQA**. The article and the
README said "beats on all three sets"; both now say this instead.

## Checks on the run

- Today's side averages to the committed figures within 0.0002 on all twelve
  stage-and-set pairs. The blend and the Jina reranker average to the figures in
  their own notes, to four places.
- The old keyword search gives 0.6350 on SciFact where November's run gave
  0.6348. The cause is known: since 19 November words are letters of any script,
  not only a to z. With that undone as well, all three sets give November's
  figures exactly. The comparison uses the search as it was the day before stems.
- The old fused and full figures are within 0.003 of November's. The indexes
  were rebuilt since, which moves meaning search a little.
- Scores for every question are in `sextant/eval/error-bars.json`;
  `python -m sextant.eval.error_bars` prints the verdicts from it in a few
  seconds.

**What this does not show.** Every question here comes from three public
collections. A range says how far a score would move with other questions of the
same kind; it says nothing about other kinds of documents.

## Results, rows 5 and 6 (2026-12-28)

Read from Study 2's kept scores, question by question. Nothing was searched again.

| # | Set | Change | 95% range | Verdict | Corrected p |
| --- | --- | --- | --- | --- | --- |
| 5 | NFCorpus | −0.0023 | −0.0111 to +0.0057 | cannot tell | 1.000 |
| 6 | FiQA | +0.0129 | −0.0051 to +0.0310 | cannot tell | 1.000 |

5 is 150-token passages on the full search, 6 is bge-small on meaning search. Both were
turned down, and neither rejection is shown to be right or wrong. All 14 comparisons
are now in: **1 is real, 3 are too small to matter and 10 cannot be told.** No earlier
verdict changed.

The same day every verdict was tried again with new draws and with each library left out
([`breaking-our-results.md`](breaking-our-results.md)). 13 of 14 hold. The other is word
stems on SciFact's keyword search, which sits on the line between "real gain" and
"cannot tell".
