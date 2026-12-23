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
