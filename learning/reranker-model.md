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
