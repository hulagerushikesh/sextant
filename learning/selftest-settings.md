# Study 2: does the self-test pick the right settings?

*The rule, written 2026-12-23 before any question was generated. Results go
underneath; this section will not be edited. Reading behind it:
[`january-reading.md`](january-reading.md). Approved cost: about ₹45, hard stop
₹80; 146 MB of downloads.*

## The question

A person has a library and no marked questions. Their assistant writes 50. Can
sextant use those to choose its own search settings for that library, and does
it know when 50 are not enough?

## Design

**Libraries (5).** NFCorpus, SciFact, FiQA, ArguAna, SciDocs. True quality is
nDCG@10 on people's own questions and judgements: every test question for the
first three, 500 drawn with seed 29 for the last two.

**Settings (12).**

| Index | Settings |
| --- | --- |
| today's (200-token passages, MiniLM) | keyword · meaning · fused · **full (the default)** · full with 10 reranked · `rank_mix` |
| 150-token passages | meaning · fused · full |
| bge-small meaning model | meaning · fused · full |

**Made-up questions.** 200 passages per library, one per document, drawn with
seed 29 by the product's own sampler from today's index. Writers:
`gemini-3.1-flash-lite` and `gemini-3.7-flash`, each given the tool's own
instructions. For each passage a writer returns two things:

- a **full** question, as the tool asks for today (the main test);
- a **short** one: the few words, eight at most, a person would type.

Claude also writes 50 full questions per library, in a fresh session that sees
only the tool's instructions. Those are reported, not judged.

**Self-test score.** One over the rank of the question's own *document* in the
first ten, averaged; zero if absent. By document, because passages differ
between indexes. The product's own measure (own passage in the first five) is
reported beside it for today's index.

**Smaller samples.** 10, 20, 50 and 100 questions are drawn from the 200, 2,000
times each.

## Two ways to choose

- **Careful (what we would ship):** stay on the default. Switch to the
  top-scoring setting only if the 95% range of its paired gain over the default,
  on the made-up questions, lies wholly above zero.
- **Greedy (what is usually done):** take the top score. Reported beside it.

## The rule

Judged for the careful way, full questions, 50 of them. Everything below must
hold **for both Gemini writers**.

1. **Safe:** the quality lost against the best of the 12 settings is at most
   0.010 on average over the five libraries, and at most 0.030 on any one.
2. **Useful:** true quality beats "always keep the default" on average, with a
   95% range (redrawing the made-up and the real questions) wholly above zero.

| Outcome | What ships |
| --- | --- |
| Both hold | The self-test may recommend a setting, saying how sure it is |
| Safe only | It says how many questions are enough and shows an honest range. It recommends no setting: keeping the default does as well |
| Not safe | It warns that it must not be used to choose settings |

If full questions fail and short ones pass, short ones must pass again on a
fresh sample (seed 30) before anything ships.

## Checks before the main run

- 100 of the questions are read by hand, 10 per writer per library. If more than
  10 are unanswerable from their passage, or copied from it, the writing step is
  fixed and all questions are written again, inside the same ₹80 stop.
- Each library's four stages must reproduce the committed figures within 0.005
  where those exist.

## What we expect, so that we can be wrong

LARMOR's nearest equivalent lost 5 points out of 100 with 1,000 questions,
choosing among 47 models. Our 12 settings are closer together, so less can be
lost, but also less can be seen with 50 questions. **Our guess: safe, not
useful.** ArguAna is the likeliest to fail, since its real questions are whole
arguments.

## Limits known in advance

Five public libraries are not a sample of people's own files. The ranges cover
which questions were drawn, not which libraries or writers. Where the "best"
setting is best by luck, the loss is slightly overstated.

---

# Notes and results

*Everything above was fixed on 2026-12-23. Everything below is dated.*

## 2026-12-24, before any question was written

Four things the rule did not say, settled before the first paid call.

- **The second writer has a new name.** Google has retired `gemini-3.7-flash`
  and answers requests for it with `gemini-3.8-flash`, at the same price. We ask
  for `gemini-3.8-flash` by name, so the record says what really wrote the
  questions, and we keep the model name each answer reports.
- **ArguAna's questions are documents in its own library.** 1,298 of its 1,406
  questions appear there word for word, and none is ever its own answer. BEIR's
  scorer drops the question's own document before grading, and so does ours. The
  other four sets have no such overlap, so nothing is dropped there. (55 FiQA
  questions share a *number* with a document, by accident; their texts differ.)
- **The questions are written at Gemini's half-price "flex" rate**: the same
  models, answered when there is room. Every call is counted at full price
  unless the service itself reports the cheaper rate, and no call starts if its
  worst case could pass $0.80 (about ₹74).
- **Claude's own 50 questions per library** come from the same 200 passages (the
  first 50 drawn), so the three writers can be compared passage by passage.

## 2026-12-25, the questions are written

All 2,000 pairs are there: 200 passages, five libraries, two writers, each with
a full and a short question
([`selftest-settings.json`](../sextant/eval/selftest-settings.json)).

- **Cost: $0.32, about ₹30**, by our own count, against the ₹45 approved. All 43
  calls were billed at the half-price rate. The run stopped once at 1,847 pairs
  when the prepaid balance ran out, and a second run wrote only the missing 153.
- **No short question is over eight words. Nine full ones of 2,000 are "copied"**
  by the tool's own test, all but one by `gemini-3.8-flash`. They stay in: the
  rule judges the writing on the 100 read by hand.
- **The 100 to read are drawn** (seed 29, ten per writer per library) by the
  `sheet` step, which hides who wrote what. The full question is judged, as it is
  the main test. "Unanswerable" includes a question that gets its passage wrong.
- **One such fault is already known.** In a glance at 30 pairs, one asked about
  beef where the passage is about pork. That glance is not the reading by hand,
  and nothing was changed or removed because of it.

## 2026-12-25, the 100 are read: 4 bad, so the questions stand

**Read by Claude, not by a person.** The rule says "by hand", and the plan gave
this to the owner, who asked Claude to do it because the subjects are
unfamiliar. So this check is weaker than the one planned: a language model
judged questions written by language models. The writers' names were hidden until
the marks were fixed, but the reader had already seen 30 pairs with names shown.

Four of 100 are bad, all because the passage does not answer them; none is
copied. The limit is 10, so nothing is written again.

| No. | Written about | What is wrong |
| --- | --- | --- |
| 31 | nfcorpus `MED-1517#0`, `gemini-3.8-flash` | asks how insulin changed; the passage only says that it differed |
| 37 | fiqa `253810#0`, `gemini-3.1-flash-lite` | asks why small investors should worry; the passage says they need not |
| 73 | fiqa `301533#0`, `gemini-3.1-flash-lite` | the passage asks the same thing and never answers |
| 95 | scidocs `cb1c010223ad1b91d0795b8b4127691ade706a3f#0`, `gemini-3.1-flash-lite` | asks how partnerships matter; the passage only says a hypothesis was formed |

Three more (39, 71 and 72) are answered only in part. Counting them too gives 7,
still under the limit. The bad ones stay in the set: a real self-test would hold
some as well, and removing only those we happened to read would be uneven.

## 2026-12-25, Claude's own questions, and the smaller passages

**Claude's 250 questions are written**
([`selftest-settings-claude.json`](../sextant/eval/selftest-settings-claude.json)):
50 per library, one for each of the first 50 passages drawn, by
`claude-opus-5-6`. None is copied by the tool's own test, and none is the same as
a Gemini question about the same passage.

- **How.** One new helper per library read one file, holding the tool's
  instructions and its 50 passages, and wrote one file back. Their records show
  no other file opened.
- **Not quite the rule's words.** The rule says a session that "sees only the
  tool's instructions". The helpers also started with the owner's general
  settings and a short list of project notes. Neither holds a Gemini question.
- **They are longer:** a median of 17 or 18 words, against 12 to 15 for Gemini's.
- **Not checked by count.** 30 were glanced at beside their passages, and none
  was clearly unanswerable. That is weaker than the reading of Gemini's 100.

**The five libraries are indexed again with 150-token passages.** Each holds
exactly the same documents as today's index. Nothing has been searched or graded
with them yet, so the check against committed figures is still to come.

| Library | Documents | Passages today (200) | Passages at 150 |
| --- | --- | --- | --- |
| SciFact | 5,183 | 12,988 | 18,079 |
| NFCorpus | 3,633 | 9,578 | 13,167 |
| ArguAna | 8,674 | 13,660 | 18,035 |
| SciDocs | 25,657 | 44,976 | 60,721 |
| FiQA | 57,600 | 85,362 | 105,761 |
| All | 100,747 | 166,564 | 215,763 |

That is 30% more passages, 87 minutes of laptop work and ₹0.

## 2026-12-26, before any of the questions is searched

The scoring and the rule are in `sextant.eval.settings_trial`, committed before the
first run. Three details the rule left open:

- **"Full with 10 reranked" is the shipped search with that one number changed.**
  It returns those ten passages and no others, so it can show fewer than ten
  documents. That lowers its score, and it is what a user would get.
- **A sample of 50 is drawn without repeats** from the 200. The range that decides
  a switch redraws those 50 with repeats, 1,000 times. A tie keeps the default.
- **The range on "useful"** comes from the 2,000 samples, each with people's
  questions redrawn as well.

A rehearsal on eight questions per group of NFCorpus showed that the program
runs. Its figures were printed, not kept, and changed nothing.

## 2026-12-26, today's index is searched: six of the twelve settings

All 6,521 questions, people's and made-up, were searched on today's index in five
libraries ([`settings-trial.json`](../sextant/eval/settings-trial.json)), in just under two
hours and for ₹0. All four stages reproduce the committed figures in every library.

**This is not the verdict.** The rule needs all twelve settings, and it has not been
run on part of them. Below is only a description.

What people's questions say (nDCG@10; the best of the six in bold):

| Library | Keyword | Meaning | Fused | Full (default) | Full, 10 reranked | `rank_mix` |
| --- | --- | --- | --- | --- | --- | --- |
| SciFact | 0.667 | 0.675 | 0.718 | 0.699 | 0.698 | **0.722** |
| NFCorpus | 0.320 | 0.314 | 0.347 | **0.368** | 0.326 | 0.363 |
| ArguAna | 0.525 | 0.501 | **0.565** | 0.488 | 0.502 | 0.554 |
| SciDocs | 0.140 | **0.200** | 0.190 | 0.171 | 0.178 | 0.183 |
| FiQA | 0.232 | 0.373 | 0.358 | 0.376 | 0.369 | **0.381** |

- **On ArguAna the made-up questions point the wrong way.** All five groups of them
  (both Gemini writers, full and short, and Claude's) score the full search highest.
  People's questions score it lowest. Trusting them there costs 0.077 against fused.
- **That is more than the rule's limit of 0.030 for one library.** Unless a setting
  on the other two indexes changes the choice, the outcome will be "not safe". We
  guessed "safe, not useful", and named ArguAna as the likeliest to fail.
- **Elsewhere the top made-up score lost between 0 and 0.043** on full questions
  from the two Gemini writers, using all 200 at once.
- `rank_mix` is best or second best on four of the five and third on SciDocs. It was
  turned down before, and this is not a reason to change that: these are the
  questions it was already tried on, or they were not drawn to test it.

## 2026-12-27, the third index is ready

All five libraries are indexed with the second meaning model, bge-small, in 32
minutes of laptop work and for ₹0. Each holds exactly the same documents and the
same passages as today's index, so only the meaning model differs. Nothing has been
searched or graded with it yet. The indexes for all twelve settings now exist; six
settings are left to score.

## 2026-12-27, smaller passages are searched: nine of the twelve settings

The same 6,521 questions were searched on the 150-token index in all five libraries
([`settings-trial.json`](../sextant/eval/settings-trial.json)), in 74 minutes and for
₹0. **This is still not the verdict**, and the rule has not been run on part of the
settings. What people's questions say (nDCG@10, and the change from today's index):

| Library | Meaning | Fused | Full |
| --- | --- | --- | --- |
| SciFact | 0.680 (+0.005) | 0.713 (-0.005) | 0.694 (-0.005) |
| NFCorpus | 0.327 (+0.013) | 0.349 (+0.001) | 0.366 (-0.002) |
| ArguAna | 0.502 (+0.001) | 0.565 (0.000) | 0.502 (+0.014) |
| SciDocs | 0.204 (+0.004) | 0.190 (0.000) | 0.168 (-0.002) |
| FiQA | 0.377 (+0.003) | 0.355 (-0.003) | 0.370 (-0.007) |

- **Passage size hardly matters here.** One change of the fifteen is larger than its
  95% range, meaning search on NFCorpus (+0.003 to +0.025). With fifteen
  comparisons, one like that can be chance.
- **Meaning search alone is a little higher in all five libraries, the full search
  is lower in four.** The full search is the default, so this gives no reason to
  make passages smaller, which would also cost 30% more passages.
- **ArguAna still points the wrong way.** All five groups of made-up questions still
  put today's full search first among the nine, 0.077 behind the best. Only the
  three bge-small settings can still change that choice.

## 2026-12-28, the second meaning model: three of the five libraries

SciFact, NFCorpus and ArguAna are searched with bge-small in 61 minutes, for ₹0.
SciDocs and FiQA did not fit in the approved time, so **there is no verdict yet** and
the rule has not been run. ArguAna took twice as long as expected because other
programs were using the processor; that changes the time, not the scores.
What people's questions say (nDCG@10, and the change from today's index):

| Library | Meaning | Fused | Full |
| --- | --- | --- | --- |
| SciFact | 0.720 (+0.046) | **0.727** (+0.009) | 0.696 (-0.002) |
| NFCorpus | 0.346 (+0.032) | 0.363 (+0.016) | **0.377** (+0.008) |
| ArguAna | **0.613** (+0.112) | 0.609 (+0.044) | 0.483 (-0.005) |

- **Meaning search is better in all three, by more than its 95% range.** Fused search
  is too on NFCorpus and ArguAna. The full search, which is the default, does not
  change by more than its range in any of them, perhaps because the
  reranker sees mostly the same passages; we have not checked. So this is not yet a reason to change the model people get.
- **The best of the twelve settings uses bge-small in all three** (bold).
- **ArguAna now has all twelve, and the gap is wider.** The default is 0.125 behind the
  best. Every group of made-up questions scores a full search highest, and the full
  searches are far behind on people's questions. The rule allows 0.030 on one library, so
  "not safe" is now very likely. We guessed "safe, not useful".

## 2026-12-28, the verdict: not safe

All twelve settings are scored in all five libraries: 6,521 questions on three
indexes, for ₹0. The rule was run once, unchanged. **Outcome: not safe**, for both
Gemini writers. By the rule, sextant must warn that its self-test is not to be used to
choose settings.

What 50 full questions cost, choosing the careful way (nDCG@10 lost against the best
of the twelve):

| | gemini-3.1-flash-lite | gemini-3.8-flash | Allowed |
| --- | --- | --- | --- |
| Average of five libraries | 0.039 | 0.041 | 0.010 |
| Worst library (ArguAna) | 0.121 | 0.125 | 0.030 |
| Gain over always keeping the default | +0.002 (-0.003 to +0.023) | 0.000 (-0.004 to +0.004) | above zero |

- **It is not useful either.** The careful way keeps the default 87% and 93% of the
  time, and gains nothing we can measure when it switches.
- **More questions do not help.** 10, 20, 50 and 100 all come out "not safe", and the
  loss hardly moves. The trouble is what the questions measure, not how many there are.
- **Short questions fail too**, so the repeat on a fresh sample is not needed.
- **Taking the top score is no way out.** It loses 0.027 and 0.042 on average, also "not
  safe". With the first writer it gains 0.014, but the range includes zero.
- **It is not only ArguAna.** SciDocs is over the 0.030 limit as well (0.033 and 0.034),
  and the other four average 0.019 and 0.020 lost.

**What "not safe" does and does not mean.** Always keeping the default loses 0.041 and
would fail the same rule. So the careful way does not make search worse; it fails to
notice when another setting is much better. The self-test counts how often a question
finds the passage it was written from. That favours the reranker, while on ArguAna
people want the counter-argument, not the passage most like the question. That last
sentence is our explanation, not something this study tested.

**Our guess was wrong.** We expected "safe, not useful".

### The rest of the second meaning model

| Library | Meaning | Fused | Full |
| --- | --- | --- | --- |
| SciDocs | 0.185 (-0.015) | 0.181 (-0.010) | 0.168 (-0.002) |
| FiQA | 0.386 (+0.013) | 0.352 (-0.006) | 0.374 (-0.002) |

On SciDocs bge-small is worse for meaning and fused search, by more than its range; on
FiQA nothing changes by more than its range. The full search changes by more than its
range in none of the five, so the model people get stays.

**Seen, not tested:** over the five libraries, bge-small's meaning search alone has the
highest average (0.450, against 0.421 for the default). Most of that is ArguAna;
without it the two are 0.409 and 0.404. It is the best of twelve looked at afterwards,
so it needs a trial of its own on unused questions before it can change anything.

### What ships (self-test 2, designed from this)

1. **A warning in the report and in the tool's description:** the score says whether
   search finds your passages; do not use it to choose between settings.
2. **No comparison of settings.** It was planned and is dropped.
3. **50 questions suggested instead of 20,** because the score moves less by chance. The
   report keeps its chance range, and says that more questions make the score steadier,
   not more right about settings.
