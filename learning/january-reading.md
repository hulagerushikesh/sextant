# What others found: reading for the January studies

*Read 2026-12-23, before the rules were fixed. Five of these were read through
their web versions (method, results and limits; not every appendix table). The
last one was read in part, and says so. Figures are the papers' own.*

**Has someone already answered our question?** Not in what we found. The
nearest is LARMOR, and it gave us the most useful warning.

## 1 · LARMOR (Khramtsova and others, SIGIR 2024) — [2402.04853](https://arxiv.org/abs/2402.04853)

- **Asks:** which of 47 meaning-search models suits a library nobody has
  written questions for? Tested on 13 public libraries.
- **How:** a model writes 10 questions for each of 100 documents, then also
  judges or ranks what each search brings back.
- **Finds:** the full method loses 2.08 points of nDCG@10 (on a 0–100 scale)
  against the best choice. **Its first step alone, a made-up question with
  only its own document counted as right, is almost exactly our self-test. That
  step loses 5.16 points on average, with 1,000 questions per library.** On
  ArguAna it loses 13.73 with their open model and 0 with GPT-4.
- **Leaves open:** few questions, error ranges, keyword search and rerankers.
  The authors say the method could extend to any search; they did not test it.
- **For us:** a simple self-test may well fail as a chooser. And the question
  writer matters most where people's real questions are unusual.

## 2 · Can we evaluate RAGs with synthetic data? (2025) — [2508.11758](https://arxiv.org/abs/2508.11758)

- **Asks:** do made-up questions rank systems as human ones do? Four datasets,
  about 100 questions each, two of them private company documents.
- **Finds:** fairly well for search settings (rank agreement 0.67 to 0.84 on
  most answer measures, 0.08 on one), badly for choosing the answering model.
  Every system scored higher on made-up questions than on human ones.
- **Leaves open:** only four settings, all about how many passages to fetch,
  and no significance test, "due to the limited number of models evaluated".

## 3 · Beyond benchmark scores (Kucia and Gawlik, CIKM 2026) — [2609.14579](https://arxiv.org/abs/2609.14579)

- **Asks:** do made-up questions predict what real students ask a university
  assistant? 1,851 made-up questions against 322 real ones.
- **Finds:** real questions average 6.8 words, made-up ones 15.7. The first-five
  score falls by 0.29 to 0.37 on real questions. Keyword search helped the long
  made-up questions and not the short real ones. 49% of real questions could
  not be matched to any single page.
- **Read with care:** the paper says made-up questions picked the wrong search.
  On the 165 real questions that choice rests on 0.527 against 0.545, which is
  **three questions**. It gives a range for each search's fall, and none for the
  difference between two searches.
- **For us:** test short questions as well as full ones, and put the range on
  the *choice*, not only on the score.

## 4 · Towards trustworthy reranking (2024) — [2402.12997](https://arxiv.org/abs/2402.12997)

- **Asks:** can a reranker's own scores say when to stay silent? 22 models, six
  datasets, 10 candidates per question.
- **Finds:** a small formula over all the scores, fitted on examples, beats
  using the top score alone (37.4 against 27.5 on their scale). It needs about
  38 examples on average, and loses its advantage when moved to another subject.
- **Leaves open:** it hides *hard* questions, not *unanswerable* ones: each
  dataset is cut to 10 candidates and up to five right documents, and no case
  is described where the right answer is missing. The authors name large search
  sets such as BEIR as out of reach, because unmarked documents may be relevant.
- **For us:** the same weakness applies to our near-miss cases, so a person must
  check a sample. And a formula fitted on one library may not suit another,
  which is the case that matters for a tool people install.

## 5 · Bias in synthetic test collections (Rahmani and others, CIKM 2025) — [2506.10301](https://arxiv.org/abs/2506.10301)

- **Finds:** scores run higher on made-up questions and machine judgements,
  and systems built on the same model as the question writer are favoured.
  Comparing systems suffers less than reading a score as absolute.
- **For us:** report which setting wins, never "your library scores 87%". Use
  two question writers. sextant's search uses neither writer's model.

## 6 · Error ranges under machine judges (Shao, December 2026) — [2612.07802](https://arxiv.org/abs/2612.07802) *(read in part)*

- **Finds:** with one machine judge and 10 to 25 questions, the usual 95% range
  holds the true difference only 84–89% of the time, because it ignores that
  another judge would have marked differently.
- **For us:** a range that only redraws the questions is too narrow. Ours must
  be shown separately for each writer, and the two must agree.

## Also found

[NoMIRACL](https://arxiv.org/abs/2312.11361) (search summary only, not read) has
people mark questions for which none of the fetched passages is relevant, in
many languages, and uses them to test answering models. Our near-miss cases are
the same idea made cheaply, for the search step itself.

## What changed in the plan because of this

1. **Short questions are added.** Each writer also gives the few words a person
   would type. Same number of model calls, slightly more text back.
2. **The product idea is stricter:** "switch only when the evidence is clear",
   not "take the top score".
3. **The range goes on the choice between two settings**, one per writer.
4. **Our claim is narrower.** Not "nobody has used made-up questions to choose a
   search", because LARMOR did. Ours is: with the 20 to 200 questions one person
   can get, on a whole keyword-meaning-reranker search, how often is the choice
   right, and can the tool know when it is not sure?
