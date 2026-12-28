# Trying to break our own results

*The checks, written 2026-12-28 before any of them was run. Results go
underneath; this section will not be edited. It re-examines
[Study 1](error-bars.md), [Study 2](selftest-settings.md) and
[Study 3](not-in-your-documents.md) from their kept scores. Cost: ₹0, no new
searches.*

## Why

Each study gave one verdict from one set of libraries and one random draw. A
verdict that turns on a single library, or on the draw, should not be published
as if it did not.

## The checks

"Redrawn" means drawn again from the same questions, with repeats.

**Study 2, "not safe"** (50 full questions, the careful way, both Gemini writers)

- **2a.** Leave out each library in turn.
- **2b.** Leave out each of the three indexes' settings in turn. Without today's
  index only its default stays, since there must be something to keep.
- **2c.** Redraw people's questions and the made-up ones 200 times.
- **2d.** Take the luck out of "best". The best of twelve is partly best by
  chance, which overstates the loss. So pick the best setting on a random half of
  people's questions and measure the loss on the other half, 1,000 times.

**Study 3, "no signal passes"** (parts 1 and 2 of its rule)

- **3a.** Leave out each library in turn, setting the cut-offs on the other two.
- **3b.** Redraw the practice and the test questions 1,000 times, setting the
  cut-offs again each time.

**Study 1 and the results page**

- **1a.** Repeat every verdict with 20 new random seeds (30 to 49).
- **1b.** Leave out each library in turn. That also changes how many comparisons
  the correction allows for.
- **1c.** The same 20 seeds for two claims on the results page: where the full
  search is above BM25 with a cross-encoder by more than its range, and which
  stages are a real gain over the one before.

## What counts as broken

A verdict **holds** if every left-out version agrees with it and at least 95% of
the redraws or seeds do. Otherwise it is **fragile**. A fragile verdict is not
withdrawn, but wherever we publish it we say what it depends on.

Nothing found here can turn a "no" into a "yes": the test questions are used up.

## What was known already

This is not blind. Study 2's losses per library were seen on 28 December, and
they make 2a almost certain to hold. Study 3's test figures make 3a unlikely to
break. The checks that could surprise us are 2b, 2c, 2d, 3b, and the comparisons
in Study 1 that sit near their line (SciFact's keyword gain, corrected chance
0.052).

## Also done today: Study 1's last two rows

Rows 5 and 6 of [Study 1's table](error-bars.md) waited for indexes that now
exist. They are read from Study 2's kept scores, under Study 1's own rule, and
reported there. Their averages have been seen already (−0.002 and +0.013).

## Not covered

The owner's 30 questions, which are still to be written. Leaving a library out
also says nothing about libraries we never had.

---

# Results, 2026-12-28

One run of each check, about two minutes in all, ₹0. **Studies 2 and 3 hold. One line
of Study 1 is fragile.**

## Study 2 holds: the self-test must not choose settings

| Check | Outcome |
| --- | --- |
| 2a. Without each library in turn | "not safe" all five times |
| 2b. Without each index's settings in turn | "not safe" all three times |
| 2c. Questions redrawn 200 times | "not safe" 200 times; average loss 0.032 to 0.050 and 0.036 to 0.053 for the two writers |
| 2d. "Best" picked on other questions | still "not safe": average loss 0.034 and 0.036 |

- **Luck explains a small part of the loss.** Taking it out moves the average from
  0.039 and 0.041 to 0.034 and 0.036. The rule allows 0.010.
- **It rests mostly on two libraries.** The fair loss is 0.114 and 0.119 on ArguAna and
  0.032 on SciDocs for both. It is 0.015 and 0.017 on SciFact, 0.007 and
  0.008 on NFCorpus, and 0.002 on FiQA. So on some
  libraries choosing this way costs little and on others a lot, and a person cannot know
  which kind theirs is.

## Study 3 holds: no signal beats today's cut-off

No signal passes with any library left out, nor in any of 1,000 redraws. That says
little about the signals: today's cut-off already catches so many off-topic questions
that a 10-point gain was out of reach here.

## Study 1: 13 of 14 lines hold, one is fragile

- **Fragile: word stems on keyword search, SciFact (+0.032), "cannot tell".** 4 of the 20
  seeds call it a real gain, and so does leaving out either other library, which leaves
  fewer comparisons to allow for. It sits on the line, so we say so where we publish it.
  With 300,000 draws in place of 10,000, a check added afterwards, the corrected chance is
  0.062 against a line of 0.05, so "cannot tell" is the better reading.
- **The one "real gain" holds:** the same change on NFCorpus, in all 20 seeds and with
  either other library left out.
- **Both claims on the results page hold in all 20 seeds.** The full search is above BM25
  with a cross-encoder by more than its range on FiQA and ArguAna only. Fusing is a real
  gain over meaning search on NFCorpus, SciFact and ArguAna, and re-reading is one over
  fusing on NFCorpus.

**What this does not show.** Redrawing asks whether other questions *of the same kind*
would agree. Five public libraries are still five, and all the made-up questions come
from two models of one family. The owner's 30 questions are still to come.

Run it again with `python -m sextant.eval.robustness`.
