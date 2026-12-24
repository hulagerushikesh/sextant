# Would a broader-trained reranker fix SciFact? (2026-12-23)

*Opened 2026-12-23 by the owner ("go next"), from the row
[`reranker-blend.md`](reranker-blend.md) re-parked in `planning/PLAN.md` §6.
Cost: ₹0 (open models run on the laptop).*

## Why

Since the stemmer, the reranker lowers SciFact's test split (fused 0.718,
reranked 0.699). Letting the fused order back in fixed SciFact but cost
NFCorpus 0.006, so it was not adopted. On NFCorpus the cross-encoder is right
to overrule fusion; on SciFact it is wrong. Today's cross-encoder,
`cross-encoder/ms-marco-MiniLM-L-6-v2`, learned only from web search
questions (MS MARCO). The question here: does a reranker of about the same
size, trained on a broader mix, judge scientific claims better without losing
NFCorpus?

## Candidates (fixed before any run)

All are open, permissively licensed, and have an ONNX export, so none needs
torch in the product. Sizes are the full-precision ONNX file.

| name | model | layers × width | file | licence | role |
| --- | --- | --- | --- | --- | --- |
| base | cross-encoder/ms-marco-MiniLM-L-6-v2 | 6 × 384 | 91 MB | Apache-2.0 | today |
| jina-turbo | jinaai/jina-reranker-v1-turbo-en | 6 × 384 | 151 MB | Apache-2.0 | can ship |
| jina-tiny | jinaai/jina-reranker-v1-tiny-en | 4 × 384 | 132 MB | Apache-2.0 | can ship |
| mxbai-xsmall | mixedbread-ai/mxbai-rerank-xsmall-v1 | 12 × 384 | 284 MB | Apache-2.0 | can ship |
| bge-base | BAAI/bge-reranker-base | 12 × 768 | 1,112 MB | MIT | ceiling only |

bge-base is about twelve times today's model and would quadruple the Mac
file, so it cannot ship whatever it scores. It is there to show whether a
much larger broad model fixes SciFact at all; if even it does not, a smaller
one will not either.

Every candidate scores the same top 25 fused chunks per question, and the
list is sorted by its score alone. Base keeps today's exact ordering,
including the sub-floor rule, and the harness must reproduce the pipeline's
own reranked list question by question before any figure counts.

None of the model cards names its training data closely enough to rule out
these three public sets. Two guards cover that: the choice is made on splits
no published figure uses, and the project's own questions (rule 3 below)
must not fall.

## Choosing rule

On the non-test splits (NFCorpus dev, SciFact train, FiQA dev), the
can-ship candidate with the highest average nDCG@10, provided it beats base
by at least 0.005 on average and falls below base on no set by more than
0.005. If none does, nothing changes and this note says why.

## Adopting rule

One run on the test splits. Adopt only if all hold:

1. Reranked nDCG@10 rises on at least 2 of 3 sets and falls on none by more
   than 0.005.
2. On SciFact the reranked list is no longer below the fused one by more
   than 0.005.
3. `sextant-eval --check` passes on the project's own questions with the new
   model, and the large set does not fall.
4. Time to rerank 25 chunks at most doubles, and the Mac file grows by at
   most 200 MB.
5. The whole gate passes.

A winner's 0–1 scores sit on a different scale from today's, and the product
uses 0.01 as its "nothing here" floor. Fitting that floor for the new model
is a separate step, and shipping waits for it; this note answers only the
ranking question.

## Choosing (2026-12-23): none qualifies, nothing changes

The harness rebuilt today's fused and reranked lists exactly on the first 25
questions of every set (0 mismatches of 150). Rescoring with today's model
through the study's own scoring code gave the saved scores to the last digit
on all 324 NFCorpus questions, so the scoring code is not the difference.
nDCG@10 on the non-test splits:

| candidate | NFCorpus dev | SciFact train | FiQA dev | average | vs base |
| --- | --- | --- | --- | --- | --- |
| fused only | 0.3186 | 0.7176 | 0.3794 | 0.4719 | −0.0126 |
| **base (today)** | 0.3336 | 0.7400 | 0.3798 | **0.4845** | — |
| jina-tiny | 0.3349 | 0.7397 | 0.3655 | 0.4800 | −0.0045 |
| mxbai-xsmall | 0.3316 | 0.7256 | 0.3804 | 0.4792 | −0.0053 |
| jina-turbo | 0.3284 | 0.7381 | 0.3643 | 0.4769 | −0.0076 |

No candidate beats today's model on average, so by the rule nothing goes to
the test splits and nothing changes. All three are also slower: about the
same to three times today's time per question. (The laptop was shared with
other work during these runs, so the times are a rough guide only.)

Today's model is the best of the four on SciFact itself, the set this note
was about. On SciFact train every reranker still beats fused alone, which
agrees with the check in [`reranker-blend.md`](reranker-blend.md): the drop
below fused shows up on the 300-question test split, not on the 809 training
questions.

bge-base, the ceiling, was not run. At this machine's speed during these
runs it would have needed about six hours, well past the two hours approved,
and with every small model losing, its figure could not change what ships.

What it says: swapping in another small, broadly trained reranker does not
help here. The SciFact test-split drop is better read as a feature of that
split than as a fault to fix. The question is closed until an outside user's
documents show the reranker getting things wrong.

*Re-checked question by question 2026-12-24 ([`error-bars.md`](error-bars.md)):* jina-tiny
is level with today's on NFCorpus and SciFact, and 0.014 lower on FiQA. After
allowing for how many comparisons were made, none of the three can be told from
luck.
