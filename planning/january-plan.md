# Two weeks to the January posts: 24 December 2026 to 7 January 2027

**Status: APPROVED by the owner 2026-12-23, with the spend, downloads and laptop load in section 7.**
Fourteen working days at 5 hours, 1 January off, 8–10 January spare, posts on 11–15 January.
**Done: days 1 to 12 of 14** (23 to 28 December). On day 4 Claude read the 100 questions at
the owner's request (4 bad, limit 10). Checkpoint 1 passed. Day 5 also turned off a
library's usage reports, which was not planned. **Day 6 is done** (26 and
27 December): today's index is searched and the second meaning model's is built. **Day 7 is done** (27 December):
the smaller passages are searched. **Day 8 is done** (28 December): Study 2 came out
"not safe", so D3 ships only a warning and a steadier score. **Day 9 is done**
(28 December): in Study 3 no signal passed, so today's cut-off stays and D4 is dropped.
Claude read the 100 near-misses at the owner's request. **Day 10 is done** (28 December):
Studies 2 and 3 hold with every library left out and on new draws, and one line of Study 1 is
fragile. The owner's 30 questions are still to come. **Day 11 is done** (28 December): the
paper's method and results are drafted ([`january-paper.md`](../learning/january-paper.md)), and
the full test run passed. **Day 12 is done** (28 December): the paper has its three charts and its
limits section, and 0.15.0 is built and checked, not released. **Day 13 is
part done** (29 December): ArguAna rebuilt from its original files gives the same verdict. It
still needs the owner's rewrite. 0.15.0 is released on GitHub (29 December); PyPI and the
registry are the owner's commands. The rules in the study notes
([1](../learning/error-bars.md), [2](../learning/selftest-settings.md),
[3](../learning/not-in-your-documents.md)) win over the summaries below.

## 1 · The one question

> **Can a search tool honestly tell you how good it is on your own documents,
> and admit when the answer is not in them?**

Many tools search your files. In the ones we looked at (PLAN section 3), none
publishes its quality or tells you how it does on *your* files. sextant tries,
but its evidence is thin. The three checks below cost ₹0 and used results
already on the laptop.

| What we say today | What the check found (2026-12-23) |
| --- | --- |
| The self-test is a "rough guide": correlation 0.58 and 0.65 against a pass line of 0.6 | With 12 points, the likely ranges are **−0.02 to 0.88** and **0.08 to 0.90**. The test was too small to pass or fail anything |
| An idea is rejected if any set falls by more than 0.005 | Comparing reranked with fused search, the smallest change we could reliably see is **0.015 to 0.023**. Some rejections may have been chance |
| It declines 13 of 15 questions the documents cannot answer | Fifteen questions only support "somewhere between **60% and 98%**". On NFCorpus it also stays silent on **3.7%** of questions whose right document it had already found |

One encouraging sign: inside each library, the self-test picked the best
search mode, or one within 0.002 of it, in all 6 cases. **But "always use the
full search" would have done as well**, so this proves nothing until we test
libraries and settings where the best choice differs.

## 2 · What others have done, and the gap

| Paper | What it shows | What it leaves open |
| --- | --- | --- |
| [LARMOR](https://arxiv.org/abs/2402.04853) (SIGIR 2024) | Made-up questions can choose among 47 meaning-search models, losing 2 points of 100 with a heavy method and **5 with one close to our self-test** | About 1,000 questions per library and an 11B model; no keyword search or reranker; no error ranges |
| [Can we evaluate RAGs with synthetic data?](https://arxiv.org/abs/2508.11758) | Works for tuning search settings, not for choosing the answering model | Four settings, 100 questions; no error ranges |
| [Beyond benchmark scores](https://arxiv.org/abs/2609.14579) (CIKM 2026) | **The warning for us:** made-up questions average 15.7 words, real ones 6.8, and scores fall by 0.29–0.37 on real ones | One chatbot, three set-ups |
| [Towards trustworthy reranking](https://arxiv.org/abs/2402.12997) | A reranker's scores can tell it when to stay silent | Hides hard questions; describes no case where the right answer is missing |

**The gap we can fill:** 20 to 200 questions, a complete search (keyword,
meaning, reranker), an ordinary laptop, and an error range on every number.
Read on day 1: none of them has answered our question. What they say, and the
four changes they caused, is in [`january-reading.md`](../learning/january-reading.md).

## 3 · Researcher track: three studies

Each study's final rule is pushed **before** its run, as always.

**Study 1 · How sure are we of our own results?**
Keep the score of every single question, then re-check the public-set
decisions (stemming, blending, rerankers, passage size, bge-small) with a
paired test.
*Output:* each decision marked "real", "too small to matter" or "cannot tell",
and a better rule to replace the fixed 0.005. *Guard:* a decision marked "cannot
tell" is not reversed on the same questions; it needs new ones.

**Study 2 · Does the self-test pick the right settings? (the main study)**
Five libraries: today's three plus ArguAna (8,674 documents) and SciDocs
(25,657). Twelve settings on each: search modes, two passage sizes, two meaning
models, two reranker depths, one blend. That is 60 points instead of 12, with
200 made-up questions per library from each of two Gemini writers, each in a full
and a short form, and 50 from Claude, which is what users actually have.
*Measure:* the quality lost by following the self-test instead of the true
best, and how that shrinks at 10, 20, 50, 100 and 200 questions.
*Rule:* leave the default only when the evidence is clear; at 50 questions that
must lose no more than 0.01 on average **and** beat "always use the default".
*Expected weak spot:* ArguAna, whose real questions are whole arguments.

**Study 3 · Does it know when the answer is not there?**
Take questions people really asked and hide every document marked as an
answer: about 1,270 "near-miss" cases instead of 15. Add questions from one
library asked of another as "off-topic" cases. Compare today's cut-off with
four other signals and a simple mix.
*Rule:* a new signal ships only if it catches at least 10 points more
off-topic questions and silences no more than 5% of answerable ones on every
library. *My guess:* off-topic works, near-miss mostly fails. That is worth
publishing too, because users should know it.

## 4 · Developer track: what ships from it

| # | Build | Depends on |
| --- | --- | --- |
| D1 | Every results table shows its error range; the keep-or-reject check uses a paired test | Study 1 |
| D2 | The one-command public test covers the two new libraries | — |
| D3 | **Self-test 2:** says how many questions are enough, gives an honest range, and compares two settings on your library | Study 2; if it fails its rule, only the warning and the range ship |
| D4 | **"Probably not in your documents":** a clear signal to the assistant instead of a silent empty result | Study 3; if it fails, today's cut-off stays |
| D5 | A weekly fresh install test that runs by itself. Nothing is scheduled today, and the 15 December breakage went unseen for six days | — |
| D6 | Release 0.15.0, checked on Mac and Windows | D1–D5 |
| D7 | A research page on the website: the question, three charts, the limits, one command to repeat it | All |

## 5 · Day by day

About 3 hours research and 2 hours building each day. Heavy laptop runs are
capped at about 2 hours a day, one at a time, never overnight.

| Day | Researcher | Developer |
| --- | --- | --- |
| 1 · Thu 24 Dec | Read the papers in full; fix the question; push the three rules | Keep per-question scores; paired test with its own tests (D1) |
| 2 · Fri 25 | **Study 1** run and verdicts | Error ranges on the results page (D1) |
| 3 · Sat 26 | Gemini writes the questions, before its price rises on 1 January | Add and index ArguAna and SciDocs (D2) |
| 4 · Sun 27 | Read 100 of the questions by hand; Claude writes its set | Index the smaller passage size |
| 5 · Mon 28 | Build Study 3's cases; tune on the practice questions | Weekly install test (D5). **Checkpoint 1** |
| 6 · Tue 29 | **Study 2**, today's index | Index the second meaning model, part 1 |
| 7 · Wed 30 | **Study 2**, passage sizes | Index the second meaning model, part 2 |
| 8 · Thu 31 | **Study 2**, second model; how many questions are enough | Design self-test 2 from the result (D3) |
| — · Fri 1 Jan | Off | Off |
| 9 · Sat 2 | **Study 3**, one run on the test questions; owner labels 100 near-misses | Build self-test 2 (D3). **Checkpoint 2** |
| 10 · Sun 3 | Try to break our own result: leave each library out, new random draw, the owner's 30 questions | Build the "not in your documents" signal (D4) |
| 11 · Mon 4 | Draft the paper: method and results | Finish D3 and D4; full test run |
| 12 · Tue 5 | Charts and the limits section | Build 0.15.0; fresh Mac and Windows checks (D6) |
| 13 · Wed 6 | Owner rewrites in their own words; repeat one result from an empty folder | Release 0.15.0 with the owner's yes (D6) |
| 14 · Thu 7 | Final check of every number against its file | Research page live (D7); then **no more changes** |

**Checkpoint 1 (28 Dec).** If the made-up questions are poor (over 10 of the
100 read by hand are unanswerable or copied), fix the writing step before
Study 2. **Checkpoint 2 (2 Jan).** Build only what passed its rule.

**If we fall behind, cut in this order:** the blend and reranker-depth
settings, then the second meaning model, then D4. Never cut Study 1, the
hand checks or the limits section.

**If we are ahead, add in this order:** (1) put each document's name and heading
in front of its passages (a [2026 draft](https://arxiv.org/abs/2610.10170)
found about +0.01); (2) make the reranker faster, since it is most of a
search's 0.58 s; (3) measure Marathi and Hindi search, which has no
public-set figure at all.

## 6 · Who does what

The assistant's coding and writing are quick, so they do not set the pace. The
days are sized by laptop runs, and by what only the owner can do:

- Read four papers with the assistant's one-page notes (days 1–2).
- Read 100 made-up questions (day 4) and label 100 near-misses (day 9).
- Write 30 questions about the demo documents the way they would really type them, without looking inside the files (by day 9).
- Try the install on a real Windows computer, and record the 90-second video (any day).
- Rewrite the paper and posts in their own words, and press publish.

## 7 · Cost, downloads and laptop load

| Item | Estimate |
| --- | --- |
| Gemini writing 2,000 questions, each also in a short form | **About ₹45 to ₹60** (300 cost ₹6.5 in November; the short forms add a little), hard stop ₹80 |
| Downloads | **146 MB** (ArguAna 3.8 MB, SciDocs 142.5 MB). TREC-COVID and CQADupStack are left out: too big for this laptop |
| Laptop | **About 9 hours of heavy load in total**, from the speeds measured in November |

The same laptop and the same January week are also in use by the Finertia
paper and SceneLog. This plan assumes the 5 hours are sextant's alone. If they
are shared, keep Studies 1 and 2, D1, D3 and D5, and move the rest to later in
January.

## 8 · What we can say on 11 January

| If | The honest headline |
| --- | --- |
| Study 2 passes | "50 questions written by your own assistant are enough to tune search on your files, and here is the error range" |
| Study 2 fails | "Letting AI test your search can mislead you. We measured when" |
| Study 1 finds chance results | "I re-checked my own rejected ideas. Some verdicts were luck" |

All three are publishable, so the posts do not depend on winning.

**What this will not prove:** five public libraries are not everyone's files,
and no outside user is in these studies. A conference paper would come after
the posts. SIGIR 2027's resource track may close in mid-February; that date
comes from a third-party list and needs checking on the official site.
