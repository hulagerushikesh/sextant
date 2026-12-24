# Public test sets (milestone 28, item 1)

The committed golden set was written alongside its corpus, so it cannot say
how sextant compares with anything. These are three of the BEIR sets: fixed
documents, fixed questions, relevance judged by people who never saw this
code. Figures are nDCG@10 on the `test` split, graded, linear gain — BEIR's
own measure. Raw output: `sextant/eval/public-sets.json`.

Downloaded 2026-11-15 with the owner's yes: 23 MB from the BEIR host,
checksums equal to the ones BEIR publishes.

## Results (3 sets)

| set | questions | dense | lexical | fused | full pipeline |
| --- | --- | --- | --- | --- | --- |
| NFCorpus (3,633 docs) | 323 | 0.312 | 0.299 | 0.338 | **0.364** |
| SciFact (5,183 docs) | 300 | 0.671 | 0.635 | 0.688 | **0.700** |
| FiQA (57,638 docs) | 648 | 0.372 | 0.216 | 0.341 | **0.375** |

Published, same measure and split:

| set | BM25 (paper) | MiniLM dense (MTEB) | BM25 + MiniLM cross-encoder (paper) |
| --- | --- | --- | --- |
| NFCorpus | 0.325 | 0.316 | 0.350 |
| SciFact | 0.665 | 0.645 | 0.688 |
| FiQA | 0.236 | 0.369 | 0.347 |

## What it says

*These are the 2026-11-16 figures. Since 2026-12-22 the keyword stage stems
words, and the current figures are in [`keyword-stage.md`](keyword-stage.md)
and on the results page.*

- **The full pipeline beats the paper's BM25 + cross-encoder on all three
  sets** (+0.014, +0.012, +0.028), with a 25-candidate rerank against the
  paper's 100.
- **sextant's own BM25 loses to the published BM25 on all three** (−0.026,
  −0.030, −0.020). It is the weakest stage. The paper's BM25 is Elasticsearch
  with its own analyser and stemming; sextant's is hand-written. The page
  must say so on its first screen (the milestone's rule).
- **On FiQA, fusion makes things worse:** dense alone scores 0.372, dense
  fused with the weak keyword stage 0.341, and the reranker only climbs back
  to 0.375 — barely above dense alone. On the two smaller sets fusion helped.
  Where the keyword stage is this weak, it drags the pipeline down; fixing it
  first is what the plan's fallback row says to do.
- Dense matches its published figure on all three (−0.004, +0.026, +0.003;
  sextant indexes chunks, MTEB whole documents truncated at 256 tokens).

## Not like-for-like

- Recall is reported at 10, not BEIR's customary 100: each stage proposes at
  most 30 chunks, so recall@100 cannot be measured on this pipeline as built.
- Documents are chunked (≈2.5 chunks per SciFact abstract), and chunks
  collapse to their document for grading, first seen first.
- Product defaults throughout: 2 chunks per document, rerank depth 25.

## Cost of a run on this Mac (M2, 8 GB)

| set | chunks | indexing | whole run | peak memory | full-pipeline search |
| --- | --- | --- | --- | --- | --- |
| SciFact | 12,988 | 507 s | 812 s | 0.7 GB | 941 ms |
| NFCorpus | 9,578 | 239 s | 452 s | 0.9 GB | 636 ms |
| FiQA | 85,362 | 2,143 s | 2,748 s | 1.1 GB | 743 ms |

Embedding is the whole of indexing (cProfile: 41 of 47 s). Batching texts
shortest first now cuts it by about a quarter (16.1 s against 21.9 s for 800
FiQA documents); the vectors are unchanged and a test holds the order.
SciFact ran before that change, NFCorpus and FiQA after. FiQA ran under a
watchdog (memory, swap, battery, time); none of its limits was reached.

## The large set broke the product first (2026-11-16)

FiQA indexed cleanly (85,000 chunks, 33 minutes, 0.8 GB peak) and then failed
on the stats call: `too many SQL variables`. Chroma reads a whole collection
by binding every id into one SQLite statement, and SQLite allows 32,766. The
keyword index is built the same way on the first search, so **any library
past about 32,000 chunks could not be searched at all**. Nothing this size had
been tried before. Whole-library reads are now paged (`read_all`), with a
40,000-row test. The second run (2026-11-16) scored it; `--store` kept the
index so a later failure does not cost the indexing again.

## Speed and memory at this size (item 2, 2026-11-16)

Measured by `sextant.eval.scale` on the kept FiQA index (85,362 chunks), in a
fresh process, over the first 200 test questions; the rule for "slow" was
written into the script before it ran. Typical / slowest 1 in 20: full search
582 / 650 ms, dense 15 / 25 ms, keyword 67 / 100 ms. First answer from a cold
open 8.7 s with the models cached; peak memory 1.0 GB; index 521 MB on disk.
**Not slow**, so faster index types stay parked. The reranker is most of a
search and costs the same at 9,600 chunks as at 85,000 (636, 941, 743 ms per
question across the three sets — it tracks passage length, not library size);
the keyword stage is the part that grows (4 ms → 67 ms). The figures are on
the results page, generated from `sextant/eval/scale.json`.

## Reproduced with one command (milestone 28, item 4)

`python -m sextant.eval.public_sets --set nfcorpus --check` fetches the
archive, refuses it unless its MD5 is BEIR's, scores all four stages and
fails if any is more than 0.005 from the committed run. Run 2026-11-16 from a
fresh cache (the archive copied in, so nothing was downloaded): 401 s, 0.6 GB
peak, passed. Keyword search came out identical (0.2993); the others moved:
meaning 0.3116 → 0.3155, fused 0.3377 → 0.3389, full 0.3635 → 0.3632. So a
rerun is not bit-for-bit, and NFCorpus meaning search's 0.004 shortfall
against the published MiniLM figure is the size of that run-to-run drift.

## Two more libraries: ArguAna and SciDocs (2026-12-24)

Added for the January study, which needs libraries where the best setting
differs. Same pipeline and measure; 500 of each set's questions, drawn with a
fixed seed (`DRAWN`, `DRAW_SEED`) to keep a run inside an hour. nDCG@10:

| set | documents | meaning | keyword | fused | full search |
| --- | --- | --- | --- | --- | --- |
| ArguAna | 8,674 | 0.501 | 0.525 | **0.565** | 0.488 |
| SciDocs | 25,657 | **0.200** | 0.140 | 0.190 | 0.171 |

- **The full search is not the best setting on either.** Re-reading lowers the
  fused score by 0.077 on ArguAna (95% range 0.047 to 0.107) and by 0.020 on
  SciDocs (0.011 to 0.029); question by question, neither is luck. On SciDocs
  plain meaning search is best, ahead of the full search by 0.029 (0.017 to
  0.042). Why was not tested. ArguAna's questions are whole arguments looking
  for a counter-argument, and SciDocs' are paper titles looking for related
  papers; the re-reader was trained on web questions looking for answers.
- **The defaults stay.** These two sets were not chosen to judge the defaults,
  and people's questions to a document library look more like the first three
  sets. Whether a library's owner can find out which case theirs is, is what
  the January study asks.
- Meaning search is where its published figure says it should be on ArguAna
  (0.501 against 0.502). On SciDocs it is 0.016 lower, inside the range.
- **ArguAna's comparison with the paper is weak evidence.** Most of its
  questions are documents in the library, and ours drops a question's own
  document before grading, as BEIR's scorer does today. With it kept, keyword
  search scores 0.382 instead of 0.525 on the same 500 questions, because that
  document comes first for 92% of them. The paper's 0.315 may have been scored
  that way; it does not settle which.

Runs: ArguAna 306 s to index and about 18 minutes to score (its questions are
long, 1.8 s each when re-read); SciDocs 1,214 s to index and about 10 minutes
to score. Cost ₹0.
