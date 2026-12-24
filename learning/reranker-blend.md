# Should the reranker listen to fusion? (2026-12-22)

*Opened 2026-12-22 by the owner, from the parked row the keyword-stage
work left in `planning/PLAN.md` §6. Cost: ₹0 (local models only).*

## Why

Since the keyword stage stems words ([`keyword-stage.md`](keyword-stage.md)),
the reranker lowers SciFact's test split: fused 0.718, reranked 0.699. Before
the stemmer it raised it, 0.688 → 0.700.

The reranked figure barely moved (0.700 → 0.699) while fusion climbed. That
fits how the stage works: the cross-encoder re-sorts the top 25 fused chunks
from scratch, so a better fused *order* buys it nothing. Only which chunks
reach the 25 matters. Once fusion is good, a cross-encoder trained on web
search questions (MS MARCO) can only overrule it, and on scientific claims it
overrules it wrongly more often than not.

One check before writing this down, on 200 SciFact *train* questions (not a
split any published figure uses): there the reranker still helps, fused
0.739 → reranked 0.756. So the test-split drop may be partly that split.
The rule below allows "change nothing" as an outcome.

## Candidates (fixed before any run)

Every candidate reranks the same fused list; only the ordering key changes.
`ce` is the cross-encoder's 0–1 score; `fus` is the chunk's fusion score
divided by the best fusion score in its list (so the top fused chunk is 1).

| name | depth | ordering key |
| --- | --- | --- |
| base | 25 | `ce`, as today |
| depth40 | 40 | `ce`, with 15 more fused chunks scored |
| rank_mix | 25 | `1/(60 + ce rank) + 1/(60 + fused rank)` |
| blend25 | 25 | `0.25·ce + 0.75·fus` |
| blend50 | 25 | `0.5·ce + 0.5·fus` |
| blend75 | 25 | `0.75·ce + 0.25·fus` |

What a hit reports, and what the product's 0.01 floor tests, stays the
cross-encoder's score in every candidate: the floor is the "nothing here"
signal and is not part of this question.

## Choosing rule

On the non-test splits (NFCorpus dev, SciFact train, FiQA dev), the
candidate with the highest average nDCG@10, provided it beats base by at
least 0.005 on average and falls below base on no set by more than 0.005.
If none does, nothing changes and this note says why.

The harness first has to reproduce today's reranked list exactly (base
against the pipeline's own search, question by question) before any
candidate's figure counts.

## Adopting rule

One run on the test splits. Adopt only if all hold:

1. Reranked nDCG@10 rises on at least 2 of 3 sets and falls on none by more
   than 0.005.
2. On SciFact the reranked list is no longer below the fused one by more
   than 0.005 — the question this note exists to answer.
3. `sextant-eval --check` passes on the project's own questions, and the
   large set does not fall.
4. depth40 only: time per question rises by no more than half.
5. The whole gate passes.

## Choosing (2026-12-22): rank_mix

The harness reproduced the pipeline's own reranked and fused lists exactly on
the first 25 questions of every set (0 mismatches of 150). nDCG@10 on the
non-test splits:

| candidate | NFCorpus dev | SciFact train | FiQA dev | average | vs base |
| --- | --- | --- | --- | --- | --- |
| fused only | 0.3184 | 0.7176 | 0.3794 | 0.4718 | −0.0127 |
| base | 0.3336 | 0.7400 | 0.3798 | 0.4845 | — |
| depth40 | 0.3360 | 0.7364 | 0.3720 | 0.4815 | −0.0030 |
| **rank_mix** | 0.3314 | 0.7446 | 0.3933 | **0.4898** | **+0.0053** |
| blend25 | 0.3282 | 0.7384 | 0.3791 | 0.4819 | −0.0026 |
| blend50 | 0.3347 | 0.7396 | 0.3819 | 0.4854 | +0.0009 |
| blend75 | 0.3371 | 0.7430 | 0.3826 | 0.4876 | +0.0031 |

rank_mix clears the bar by 0.0003, and its largest fall is NFCorpus, −0.0022.
A pass that narrow is a pass, not a finding; the test run decides. Two things
the table already says: on these splits the reranker earns its place on every
set (fused only is lowest everywhere), and scoring more chunks (depth40) does
not help.

## Adopting (2026-12-22): not adopted

One run on the test splits, same harness (0 mismatches against the pipeline
on the first 25 questions of each set). nDCG@10:

| candidate | NFCorpus | SciFact | FiQA |
| --- | --- | --- | --- |
| fused only | 0.3474 | 0.7183 | 0.3582 |
| base (today) | 0.3684 | 0.6990 | 0.3764 |
| **rank_mix** | 0.3626 | 0.7222 | 0.3811 |
| depth40 | 0.3674 | 0.6959 | 0.3758 |
| blend25 | 0.3582 | 0.7289 | 0.3706 |
| blend50 | 0.3598 | 0.7217 | 0.3768 |
| blend75 | 0.3628 | 0.7182 | 0.3760 |

rank_mix rises on SciFact (+0.023) and FiQA (+0.005) and closes the SciFact
gap (0.722 against fused 0.718), but falls on NFCorpus by 0.0058, past the
0.005 limit. Rule 1 fails, so nothing ships; the other rows are shown, not
chosen.

What it says: every way of letting fusion speak trades NFCorpus for SciFact.
On NFCorpus the cross-encoder is right to overrule fusion; on SciFact it is
wrong. One fixed mix cannot serve both, and the published reranked figures
stay as they are. A reranker trained on more than web search questions is the
next thing worth trying.

*Re-checked question by question 2026-12-24 ([`error-bars.md`](error-bars.md)):* none
of rank_mix's three changes can be told from luck, including the fall on NFCorpus
that turned it down. It stays out, and has earned one trial on questions not
used before.
