# Can AI-written questions tell you how to set up your search?

*A test on five public libraries, with the rules written first.*

**Draft of 28 December 2026.** The owner's rewrite is still to come. This draft was written
by Claude from the study notes and their kept scores; a test checks the results tables and
the three charts against those scores.

## Summary

People who search their own files have no marked questions to test the search with. A
popular way round this is to have an AI model write the questions. We asked whether 10 to
100 such questions can choose the search settings for a library, and whether the choice
knows when it is unsure.

**They could not.** On five public libraries with twelve settings each, choosing
carefully from 50 made-up questions gave up 0.039 to 0.041 of search quality (nDCG@10, a
scale from 0 to 1) against the best setting. Our limit, fixed beforehand, was 0.010.
Asking 100 questions was no better than asking 10. The careful method did no measurable
harm compared with leaving the settings alone, but it did not help either.

Looking afterwards for the reason, we found a split. In three libraries the made-up
questions leaned towards the same order of settings as people's questions. In the other
two they leaned the other way, whoever wrote them, sometimes strongly and sometimes barely.

We also asked whether the search knows when an answer is missing. It stays silent on
most questions about another subject (91% on average). It rarely does when the subject is
right and the answer is not there.

## 1 · The question

sextant is a free tool that lets an AI assistant search a person's own documents. It
has a self-test: the assistant writes a question for each of a sample of passages, and
the tool checks whether search finds that passage again. It costs nothing to mark,
since the right answer is known from the start.

Two uses are tempting: *how good is search on my files?* and *which settings suit my
files?* This paper is about the second, and about a related promise, *will it tell me
when the answer is not there?*

**What was known.** [LARMOR](https://arxiv.org/abs/2402.04853) chose among 47
meaning-search models with made-up questions. Its simplest step, close to our self-test,
lost 5.16 points out of 100 with 1,000 questions per library.
[A 2025 study](https://arxiv.org/abs/2508.11758) found made-up questions fairly good at
ranking four search settings. We found no test of the case an ordinary user
is in: a whole search (keyword, meaning and re-reading), few questions, and a method
allowed to say "not sure". Our reading was six papers, not a full survey
([notes](january-reading.md)).

## 2 · Method

### Rules first

Each study's rule, its limits and our guess were written and published before its first
run, and were not edited after. Results sit underneath, in the same files:
[the past choices](error-bars.md), [the settings](selftest-settings.md) and
[the missing answers](not-in-your-documents.md). Section 4 lists where we departed from
them.

### Libraries and true quality

Five libraries from the public BEIR collection, each with questions whose right documents
were marked by people or taken from the source.

| Library | Documents | Questions used | What a question is |
| --- | --- | --- | --- |
| NFCorpus | 3,633 | 323 | a health topic or question |
| SciFact | 5,183 | 300 | a scientific claim to check |
| FiQA | 57,600 | 648 | a personal-finance question |
| ArguAna | 8,674 | 500 of 1,406 | a whole argument, looking for its counter-argument |
| SciDocs | 25,657 | 500 of 1,000 | a paper's title, looking for related papers |

"True quality" is nDCG@10 on these questions: 1 when the right documents fill the top of
the list, 0 when none is in the first ten.

### The twelve settings

The search has four stages: keyword (BM25), meaning (a small embedding model), a
fusion of the two, and a re-reading of the best 25 passages by a cross-encoder. All four
are the shipped tool's own code. We also varied the passage size (200 or 150 tokens),
the meaning model (MiniLM or bge-small), how many passages are re-read, and a blend of
the last two stages. The **default** is all four stages, 200 tokens and MiniLM.

### The made-up questions

For 200 passages per library, one per document, two models
(`gemini-3.1-flash-lite` and `gemini-3.8-flash`) each wrote a full question and a short
one of at most eight words: 2,000 pairs in all. Claude wrote 50 more full questions per
library, reported but not judged. They cost about ₹30.

A setting's self-test score is one over the rank of the question's own document in the
first ten, averaged. People's and made-up questions together make 6,521, each run
under all twelve settings.

### Two ways to choose

- **Careful:** stay on the default, and switch to the top scorer only when the 95% range
  of its gain on the made-up questions is wholly above zero.
- **Greedy:** take the top scorer.

Each was tried on 2,000 random samples of 10, 20, 50 and 100 questions per library.

**The rule** was judged for the careful way with 50 full questions, and both Gemini
writers had to pass. *Safe* means at most 0.010 lost on average against the best of the
twelve, and at most 0.030 in any one library. *Useful* means better than always keeping
the default, with a 95% range wholly above zero.

### Missing answers

On NFCorpus, SciFact and FiQA we made three kinds of case: **answerable** (the right
document reached the re-reading stage), **off-topic** (another library's question), and
**near-miss** (every document marked right was hidden). sextant stays silent when no
passage scores 0.01 or more. We tested six other signals. To replace this one, a signal
had to catch 10 points more off-topic questions on average while silencing at most 5% of
answerable ones in every library. Cut-offs were set on practice questions, and the 4,461
test cases were run once.

## 3 · Results

### No setting is best everywhere

True quality of each setting; the best in each library is in bold.

| Setting | NFCorpus | SciFact | FiQA | ArguAna | SciDocs |
| --- | --- | --- | --- | --- | --- |
| 200-token, keyword | 0.320 | 0.667 | 0.232 | 0.525 | 0.140 |
| 200-token, meaning | 0.314 | 0.675 | 0.373 | 0.501 | 0.200 |
| 200-token, fused | 0.347 | 0.718 | 0.358 | 0.565 | 0.190 |
| 200-token, full (default) | 0.368 | 0.699 | 0.376 | 0.488 | 0.171 |
| 200-token, full, 10 re-read | 0.326 | 0.698 | 0.369 | 0.502 | 0.178 |
| 200-token, blend | 0.363 | 0.722 | 0.381 | 0.554 | 0.183 |
| 150-token, meaning | 0.327 | 0.680 | 0.377 | 0.502 | **0.204** |
| 150-token, fused | 0.349 | 0.714 | 0.355 | 0.565 | 0.190 |
| 150-token, full | 0.366 | 0.694 | 0.370 | 0.502 | 0.168 |
| bge-small, meaning | 0.346 | 0.720 | **0.386** | **0.613** | 0.185 |
| bge-small, fused | 0.363 | **0.727** | 0.353 | 0.609 | 0.181 |
| bge-small, full | **0.377** | 0.696 | 0.374 | 0.483 | 0.168 |

So there was something to gain: the default is never the best, and on ArguAna it is
0.125 behind.

### Made-up questions did not find it

Quality lost against the best setting, and gained over the default, with 50 full
questions. The first three figures are for `gemini-3.1-flash-lite`, the last three for
`gemini-3.8-flash`.

| Way | Lost, average | Lost, worst library | Gain over the default (95% range) | Lost, average | Lost, worst library | Gain over the default (95% range) |
| --- | --- | --- | --- | --- | --- | --- |
| careful | 0.039 | 0.121 | +0.002 (−0.003 to +0.023) | 0.041 | 0.125 | 0.000 (−0.004 to +0.004) |
| greedy | 0.027 | 0.068 | +0.014 (−0.008 to +0.038) | 0.042 | 0.119 | −0.001 (−0.014 to +0.019) |
| always the default | 0.041 | 0.125 | | 0.041 | 0.125 | |

The careful way, library by library:

![Bar chart of search quality lost in each library with 50 made-up questions. NFCorpus and FiQA lose about 0.01, SciFact 0.025 and 0.027, SciDocs 0.033 and 0.034, and ArguAna 0.121 and 0.125, against a limit of 0.030.](../docs/media/january-lost.svg)

- **The verdict is "not safe", and not useful either.** We had guessed "safe, not
  useful".
- **More questions did not help.** The careful way lost 0.039 with 10 questions and 0.040
  with 100 for one writer, 0.041 and 0.042 for the other.
- **Short questions failed too,** losing 0.041 with both writers.
- **"Not safe" does not mean "makes search worse".** Never touching the settings fails
  the same rule. The careful way kept the default 87% and 93% of the time: it failed by
  not noticing that something better was there.

### Why: in two libraries the questions point the wrong way

*This part was added after the verdict. It describes the failure and was not a test.*

For each library we compared the order in which made-up questions rank the twelve
settings with the order people's questions give. 1 is the same order, 0 is no relation,
−1 is the reverse. All of each writer's questions are used.

| Library | flash-lite, full | flash-lite, short | flash, full | flash, short | Claude, full |
| --- | --- | --- | --- | --- | --- |
| NFCorpus | +0.43 | +0.77 | +0.50 | +0.80 | +0.05 |
| SciFact | +0.45 | +0.22 | +0.66 | +0.24 | +0.50 |
| FiQA | +0.76 | +0.27 | +0.48 | +0.20 | +0.50 |
| ArguAna | −0.22 | −0.26 | −0.29 | −0.35 | −0.46 |
| SciDocs | −0.27 | −0.64 | −0.73 | −0.82 | −0.08 |

![Dot chart of the same figures. Every dot for NFCorpus, SciFact and FiQA is right of zero, and every dot for ArguAna and SciDocs is left of it.](../docs/media/january-order.svg)

All fifteen figures are above zero in the first three libraries and all ten are below it
in the last two. Many are weak, and with only twelve settings, several of them close
relatives, a single figure means little. The pattern across writers is the finding.

Our explanation, which we have not tested: a made-up question asks for the passage it
was written from, so it rewards whatever finds the passage most like the question.
People searching NFCorpus, SciFact and FiQA want much the same thing. People using
ArguAna want the opposite argument, and those using SciDocs want related papers. **A
self-test can only measure the kind of searching it imitates.** This would also explain why more
questions, or another writer, do not help.

It is not the whole story. Even in the three agreeing libraries the careful way lost
0.014 and 0.016 on average, still over the limit of 0.010.

### When the answer is not there

How often today's cut-off keeps the search silent on the test questions. Silence is
wrong in the first column and right in the second.

| Library | Answerable | Off-topic | Near-miss |
| --- | --- | --- | --- |
| NFCorpus | 5.2% of 250 | 99.4% of 648 | 21.1% of 323 |
| SciFact | 2.2% of 270 | 98.9% of 648 | 4.3% of 300 |
| FiQA | 0.0% of 476 | 74.2% of 623 | 2.3% of 648 |

![Bar chart of how often search returned nothing. For questions on another subject: 99%, 99% and 74%. For the right subject with the marked answers hidden: 21%, 4% and 2%.](../docs/media/january-silence.svg)

- **No other signal passed.** The best caught 1.9 points more off-topic questions. Only
  9.2 were left to catch, so our bar of 10 could not have been reached. That was a flaw in
  our rule, and the practice questions had shown it before the test.
- **Near-misses are nearly always answered.** We read the top passage in 100 of
  them. 14 did answer the question after all (95% range 8 to 22), 36 answered part of it
  and 50 did not. So the near-miss figures overstate the problem, by between a seventh
  and a half.
- In plain words: a result means "this is about your topic", not "this holds your
  answer".

### Our own past choices

We put 14 past comparisons, behind five choices about sextant's search, through a paired
test: 1 was a real difference, 3 were too small to matter and 10 could not be told from
luck. One of those ten, a new keyword rule on SciFact, is too near the line to lean on
either way. We had been deciding on differences of 0.005, finer than a few hundred
questions can show. The [table](../docs/RESULTS.md) is on the results page.

### Trying to break it

We wrote down in advance [how these verdicts might fail](breaking-our-results.md), then
checked. "Not safe" survived leaving out any library or any index's settings, and all
200 redraws of the questions. Choosing the "best" setting on separate questions, which
removes lucky winners, lowers the loss only to 0.034 and 0.036. "No signal passes" held
in all 1,000 redraws.

## 4 · Where we departed from the plan

- **A writer was renamed.** The rule names `gemini-3.7-flash`. Google had retired it, so
  `gemini-3.8-flash` wrote the questions.
- **Claude, not a person, did both readings by hand:** 100 made-up questions (4 were bad,
  against a limit of 10) and the 100 near-misses. A person would be a stronger judge.
- **Claude's question writers also saw** the owner's general settings and a list of project
  notes, though no other writer's questions.
- **One part of the missing-answers rule was not run,** because it could no longer change
  the outcome.

## 5 · What changed in sextant

The self-test now says it must not be used to choose settings, and suggests 50 questions
instead of 20, because the score moves less by chance. A planned feature for comparing settings
was dropped, and so was a planned "probably not in your documents" signal. The search
itself did not change. This ships in the next release.

One lead, seen afterwards and not tested: bge-small's meaning search alone has the
highest average of the twelve (0.450, against 0.421 for the default). Most of that comes
from ArguAna, so it needs its own trial on new questions.

## 6 · Limits

What would most change our minds comes first.

- **Five public libraries are not anyone's own files.** They are research collections in
  English, on health, science, finance and debate. We have not tested a folder of
  contracts, notes or manuals, and no outside user took part. The error ranges say what
  other questions *of the same kind* would do. They say nothing about other libraries.
- **The size of the loss rests on two libraries.** ArguAna and SciDocs carry most of it. We
  added them because we expected the best setting to differ there, so they are not a
  typical pair. Without either one the verdict is still "not safe", but the average loss
  would be smaller in a mix with fewer libraries like them.
- **The reason we give is an explanation, not a result.** We saw the split between the
  libraries after the verdict. Testing it needs new libraries, sorted into the two kinds
  before anyone looks at the scores.
- **The question writers are few.** Both judged writers are Gemini models. Claude's 50
  questions per library point the same way, but were not part of the rule. A better
  writer, or one told how people really search a library, might do better. All of these
  models may have seen these public libraries in training; we did not check.
- **We tested one way of scoring.** A question counted as answered when its own *document*
  came back, since passages differ between settings. The tool's report counts the
  *passage* in the first five. Heavier methods, such as a model judging every result, were
  not tried, and LARMOR's full method did better than its simplest step.
- **Twelve settings of one search tool.** Several are close relatives. Another tool, or
  settings further apart, could be easier or harder to choose between.
- **"True quality" is not perfect.** People did not mark every right document, and the best
  of twelve is partly best by luck. Allowing for that luck lowers the loss to 0.034 and
  0.036, still over the limit.
- **The missing-answer cases are made by hiding documents,** and unmarked ones may still
  hold the answer. In our reading of 100, 14 did. That part covers three libraries, and
  its rule asked for more than was possible.
- **An AI did the reading by hand,** and the checks in "Trying to break it" were written
  after we had seen the main results.

What we would still say with all this in mind: do not let made-up questions choose your
search settings unless you know that people search your library the way the questions do.

## Repeat it

The questions, every score and the code are in the
[repository](https://github.com/hulagerushikesh/sextant). Neither command searches
anything; each reads the kept scores and takes about two minutes or less:

```bash
python -m sextant.eval.settings_trial judge
python -m sextant.eval.robustness
```

**We also rebuilt one library from nothing.** On 29 December we took a new copy of the
code and a new download of ArguAna, the library that costs the most, then indexed and
searched it again with today's meaning model (six of the twelve settings, 30 minutes on a
laptop). All 3,000 scores on people's questions were identical. Of the 8,750 scores
compared, 9 differed, all on made-up questions from one writer. With the new scores in
place the losses in the results table are unchanged to three decimals, and every verdict is still "not
safe". We did not look for the cause of the nine. This was the same laptop, with search
models it already had, and the other four libraries were not rebuilt.

```bash
python -m sextant.eval.public_sets --set arguana --modes lexical --store ~/.cache/sextant/beir-index/arguana
python -m sextant.eval.settings_trial score --set arguana --file new-scores.json
```
