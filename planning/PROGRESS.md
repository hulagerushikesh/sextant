# Progress

What shipped, by date, newest first. One line per change that moved the
product or a number; the commit message is the detail. Phases 0–14 are
summarised at the bottom — they were built in one rebuild week and their
story is the root README.

## 2026-12-29 — 0.15.0 is fully released: GitHub, PyPI and the registry (₹0)

- [The release](https://github.com/hulagerushikesh/sextant/releases/tag/v0.15.0) has five files; GitHub's hashes match the ones built and checked. The final Mac file searched offline here, and GitHub searched the Windows and Mac files before release.
- The owner uploaded it to PyPI and the MCP registry the same day. PyPI's hashes match, a fresh install gets 0.15.0, and the registry lists it as latest.

## 2026-12-29 — January day 13: ArguAna rebuilt from its original files, same verdict (₹0)

- New folder, new code copy, new download: indexed in 6 minutes, searched in 24. People's questions gave 3,000 of 3,000 identical scores; 9 of all 8,750 differed, all on made-up questions. Every verdict is still "not safe" ([the paper](../learning/january-paper.md), "Repeat it").
- Heat stayed at 0 or 1 and the run never had to pause.
- **Correction:** the weekly install test did start by itself on Monday 28 December, about nine hours after its set time. 5 of 6 computers passed; GitHub had no newer Mac free.
- Does not prove: that another computer gives the same scores, or that the other four libraries do. The cause of the nine is not known.

## 2026-12-28 — January day 13, started: the paper's commands repeated from an empty folder (₹0)

- A new copy from GitHub, a new environment and an empty home gave the same verdicts in 28 and 96 seconds: Study 2 "not safe" (0.0394 and 0.0411 lost with 50 questions), Study 3 holds.
- The owner's rewrite is cut to four short parts, with prompts and facts: [`paper-rewrite.md`](paper-rewrite.md).
- Waiting on the owner: the rewrite, a yes to the heavy repeat, a yes to release 0.15.0.
- Does not prove: that the scores themselves come out again; those commands read the kept scores. The heavy repeat would test that on one library.

## 2026-12-28 — January day 12, done: three charts, the limits section, and 0.15.0 built (₹0)

- [`january-paper.md`](../learning/january-paper.md) has its three charts, drawn from the kept scores (`sextant.eval.paper_charts`); a test redraws them, and a planted wrong figure was caught. The limits section is written in full.
- 0.15.0 is on branch `release-0.15.0`, **not released**; notes drafted in [`release-0.15.0.md`](release-0.15.0.md). The wheel searched from a fresh environment, the Mac file searched offline here, and GitHub built and searched both the Windows and Mac files.
- The full test run first failed: the chart code found the repo folder its own way. Fixed; 1,639 passed.
- Does not prove: that a person can install it on their own computer; no outside user has tried it.

## 2026-12-28 — January day 11, done: the paper's method and results are drafted (₹0)

- The draft is [`january-paper.md`](../learning/january-paper.md). A test checks its four results tables against the kept scores; wrong figures planted in each were caught.
- **New, and only a description:** made-up questions rank the twelve settings the way people's do on NFCorpus, SciFact and FiQA (15 of 15 figures above zero), and the other way on ArguAna and SciDocs (10 of 10 below). `settings_trial judge` now prints this.
- Full gate passed. Search is unchanged. Not done: charts, the limits section, the owner's rewrite.
- Does not prove: why the two groups differ; that was seen after the verdict and not tested.

## 2026-12-28 — January day 10, done: we tried to break our own results (₹0)

- Checks written first, then run on kept scores ([`breaking-our-results.md`](../learning/breaking-our-results.md)). Study 2's "not safe" holds with each library or index left out and in 200 of 200 redraws; a fairer loss is 0.034 and 0.036 (allowed 0.010). Study 3's "no signal passes" holds in 1,000 of 1,000.
- **One line is fragile:** word stems on SciFact's keyword search is "cannot tell", but 4 of 20 seeds call it real. The results page now says it is too near the line.
- Study 1's last two rows are in: smaller passages and bge-small both "cannot tell". 14 comparisons: 1 real, 3 too small, 10 cannot tell.
- Search is unchanged. Not done: the owner's 30 questions.
- Does not prove: anything about other kinds of documents; five libraries are still five.

## 2026-12-28 — January day 9, done: 100 near-misses read (₹0)

- Of 100 results returned with the marked answer hidden, the top passage answered the question in 14 (95% range 8 to 22), partly in 36, and not in 50 ([`not-in-your-documents.md`](../learning/not-in-your-documents.md)). Study 3 is complete.
- Changed from the plan: Claude read them, at the owner's request.
- Does not prove: that a person who knows these subjects would agree.

## 2026-12-28 — January day 9, builds and test run done: today's cut-off stays; the self-test warns (₹0)

- Study 3's test questions were used once, 4,461 searches ([`not-in-your-documents.md`](../learning/not-in-your-documents.md)). No signal passes: the best adds 1.9 points of off-topic questions, the rule asks for 10. D4 is therefore not built.
- Today's cut-off stays silent on 90.8% of off-topic questions, but answers 79% to 98% of near-misses, and silences 5.2% of answerable ones on NFCorpus. The results page now carries these larger numbers.
- **Self-test 2 (D3):** every report and the tool's description say not to choose settings by it, and 50 questions are suggested instead of 20. In the next release.
- Not done: the hand check of 100 near-misses.
- Does not prove: anything about people's own files; a hidden document is not always the only answer.

## 2026-12-28 — January day 8, done: Study 2's verdict is "not safe" (₹0)

- All twelve settings are scored in five libraries and the rule was run once ([`selftest-settings.md`](../learning/selftest-settings.md)). Choosing settings with the self-test loses 0.039 and 0.041 on average (allowed 0.010) and 0.125 at worst (allowed 0.030). It gains nothing over keeping the default, and 100 questions do no better than 10. Our guess, "safe, not useful", was wrong.
- Self-test 2 is designed from it: a warning, 50 questions instead of 20, no comparison of settings.
- `docs/nine-ideas.md` no longer says the self-test is good for comparing without that limit.
- Search is unchanged; the second meaning model does not change the full search by more than its range in any library.
- Does not prove: that this holds for people's own files, or for other models writing the questions.

## 2026-12-28 — January day 8, begun: the second meaning model on three of five libraries (₹0)

- Study 2: SciFact, NFCorpus and ArguAna are searched with bge-small, 61 minutes ([`selftest-settings.md`](../learning/selftest-settings.md)). Meaning search alone is better in all three by more than its error range; the full search, the default, is not.
- On ArguAna the default is 0.125 behind the best setting and the made-up questions do not show it. The rule allows 0.030, so "not safe" is very likely.
- Search is unchanged.
- Does not prove: the verdict. SciDocs and FiQA are left, then the rule is run once.

## 2026-12-27 — January day 7, done: smaller passages searched; busy downloads tried again (₹0)

- Study 2: the same 6,521 questions on the 150-token index, 74 minutes ([`selftest-settings.md`](../learning/selftest-settings.md)). One change of fifteen is larger than its error range, so passage size hardly matters and stays at 200. Nine of the twelve settings are scored.
- **Fix:** the text-recognition file is asked for up to three more times when the server is busy, and not when offline or missing. CI keeps the file between runs; a busy server had failed it on 26 and 27 December. Users get this in the next release.
- Does not prove: Study 2's verdict. The second meaning model is not searched yet; that is day 8.

## 2026-12-27 — January day 6, done: the second meaning model's indexes (₹0)

- All five libraries are indexed with bge-small: the same 100,747 documents and 166,564 passages as today's, 32 minutes ([`selftest-settings.md`](../learning/selftest-settings.md)).
- Search is unchanged.
- Does not prove: anything about quality. Nothing has been searched with it yet; that is day 7, with the 150-token indexes.

## 2026-12-26 — release 0.14.3; January day 6, first half (₹0)

- **0.14.3 is on GitHub** with the owner's yes: only the privacy fix, both one-file installs, the ordinary bundle, both installers. The Mac file was searched offline here and left no usage report in an empty home folder. The owner uploaded it to PyPI and the registry on 27 December; a fresh install gets 0.14.3.
- Study 2: 6,521 questions searched on today's index in five libraries; every stage reproduces ([`selftest-settings.md`](../learning/selftest-settings.md)). On ArguAna all five groups of made-up questions rank the full search first, and people's questions rank it last, 0.077 behind.
- GitHub had no Apple Mac for two of nine install checks and one bundle build on this commit; the same bundle was built on the release branch.
- Not done: indexing with the second meaning model (the day's two hours were used). It moves to the next approved run.
- Does not prove: Study 2's verdict. Six of the twelve settings are scored.

## 2026-12-25 — January day 5: usage reports off; a weekly install test; Study 3's cut-offs (₹0)

- **Privacy fix.** ONNX Runtime, which runs both search models, reports to Microsoft by default: computer model, chip, system, network type and a lasting device number. No document text was seen in the reports examined. sextant now turns it off before the library loads, with a test that runs a model and finds nothing left behind. **0.14.2 and earlier still send it**, against the install page's "uploads nothing"; setting `ORT_DISABLE_TELEMETRY=1` stops it there.
- D5 done: every Monday GitHub installs the published version on Linux, Windows and Mac and searches with it. A Mac that GitHub cannot supply is a warning, not a failure.
- Study 3's practice cases are searched and its cut-offs set ([`not-in-your-documents.md`](../learning/not-in-your-documents.md)). Today's cut-off already catches 93.5% of off-topic questions; no other signal adds more than 1.5 points. Near-misses are nearly always answered. Search is unchanged.
- Does not prove: Study 3's verdict. The test questions are unused until day 9.

## 2026-12-25 — January day 4, done: Claude's 250 questions; smaller passages indexed (₹0)

- Claude wrote 50 questions for each of the five libraries, in fresh sessions that never saw Gemini's ([`selftest-settings.md`](../learning/selftest-settings.md)). None copied. They are reported beside the study, not judged by it.
- All five libraries are indexed again with 150-token passages: the same 100,747 documents, 30% more passages, 87 minutes.
- Search is unchanged.
- Does not prove: anything about quality. Nothing has been graded with either yet.

## 2026-12-25 — January day 4, begun: 100 questions read, 4 bad (₹0)

- The limit was 10, so the 2,000 pairs stand and nothing is written again ([`selftest-settings.md`](../learning/selftest-settings.md)). Counting three doubtful ones too gives 7.
- Changed from the plan: Claude read them, not the owner, who asked for this because the subjects are unfamiliar.
- Does not prove: that a person who knows these subjects would agree.

## 2026-12-25 — January day 3, second half: the 2,000 question pairs are written (about ₹30)

- Two Gemini models wrote a full and a short question about each of 1,000 passages ([`selftest-settings.md`](../learning/selftest-settings.md)): 43 calls, all at the half-price rate, ₹30 by our count of the ₹45 approved.
- The run stopped once when the prepaid balance ran out; the second run wrote only the missing 153 and changed none of the others.
- A free step lays out the 100 questions to read by hand, without saying which model wrote which.
- Does not prove: that the questions are good. One wrong one was already known; the reading is above.

## 2026-12-24 — January day 3, first half: two more public libraries; the question writer is ready (₹0)

- D2 done: ArguAna and SciDocs are indexed and scored on a fixed 500 questions each ([`public-sets.md`](../learning/public-sets.md)). The shipped search is not the best setting on either: re-reading clearly lowers the fused score (0.565 to 0.488, and 0.190 to 0.171). The results page and the README say so. Defaults unchanged.
- The program that asks two Gemini models for 2,000 questions is built (`sextant.eval.selftest_settings`): it stops before $0.80 (about ₹74), saves after every call, and a second run writes only what is missing. Rehearsed with the real SDK against a pretend service, dropped connections included. The 1,000 passages are drawn.
- Found on the way: the SDK silently sends a dropped call again, which could bill twice; ours sends each call once and counts a lost answer at its worst cost.
- Does not prove: that the questions are good (the owner reads 100 on day 4), or why re-reading hurts on these two sets.

## 2026-12-24 — January day 2: how sure we are of past choices; error ranges on the results page (₹0)

- Study 1 re-scored four past decisions question by question, 2,904 questions, under the rule pushed on day 1 ([`error-bars.md`](../learning/error-bars.md)). Of 12 comparisons, 1 is real, 3 are too small to matter, 8 cannot be told from luck.
- Word stems, shipped in 0.14.2, are a real gain for keyword search on NFCorpus, but moved the full search by less than 0.01 on every set. The blend turned down on 22 December was not shown to be worse; it has earned one trial on unused questions. Search is unchanged.
- D1 done: every score in the quality tables of [`docs/RESULTS.md`](../docs/RESULTS.md) carries its 95% range, and a page whose ranges come from another run than its scores is refused. A new-experiment check (choose, then object) is in `sextant.eval.paired`.
- Corrected in public: "beats the paper's baseline on all three sets" now says that only the FiQA lead is larger than the error range.
- Does not prove: anything about 150-token passages or bge-small (they wait for Study 2's indexes), or about other kinds of documents.

## 2026-12-23 — January plan approved; day 1: the reading, the rules, the paired test (₹0)

- The owner approved [`january-plan.md`](january-plan.md). Six papers read ([`january-reading.md`](../learning/january-reading.md)): none answers our question, and the one nearest our self-test lost 5 points of 100 when used to choose a search.
- The rules for the three studies were pushed before any run: [error ranges](../learning/error-bars.md), [choosing settings](../learning/selftest-settings.md), [knowing when the answer is absent](../learning/not-in-your-documents.md). New experiments use a paired test instead of the fixed 0.005 limit.
- The public-set scorer can now keep every question's score and grade a practice split, and `sextant.eval.paired` says how sure a difference is. Checked on simulated searches with known answers, and against separate arithmetic on kept results.
- Does not prove: anything about past decisions yet. That is day 2.

## 2026-12-23 — release 0.14.2: the stemmed keyword stage ships (₹0)

- Owner's yes ("do it now"). Version 0.14.2 carries the keyword stage that matches English words by their stem; nothing else in the product changed since 0.14.1. The gate passed (1,437 tests); the wheel installed in a fresh environment answered over MCP with the right file first; the Mac file, unpacked the way Claude Desktop does with an empty home folder, indexed 21 of 21 test documents offline and searched; the Windows and Mac files passed the same check on GitHub's machines (the Mac one on the release branch; on main GitHub supplied no Apple-chip machine, the same shortage as before).
- Published as GitHub release v0.14.2 with both one-file installs, the ordinary bundle and both installers; the install page's button now picks the 0.14.2 files. PyPI and the MCP registry are the owner's upload.
- Later the same day the owner uploaded 0.14.2 to PyPI and updated the registry. Checked from outside: both PyPI files' hashes match the ones built and tested here, a fresh install from the index reports 0.14.2 with the stemmer, and the registry lists 0.14.2 as latest.
- Does not prove: that anyone's results improved on their own documents; the gain is measured on public sets.

## 2026-12-23 — three broader-trained rerankers: none beats today's (₹0)

- The owner chose this research item and approved the downloads. Three small open rerankers trained on more than web-search questions (Jina tiny and turbo, Mixedbread xsmall) were compared with today's under a rule pushed before any run ([`reranker-model.md`](../learning/reranker-model.md)). On the tuning splits none beat today's model on average (best −0.0045), today's was best on SciFact itself, and all were as slow or slower. Nothing went to the test splits; search is unchanged. The large ceiling model was not run: about six hours at the laptop's speed, past the approved two.
- On SciFact's 809 training questions today's reranker still beats fused alone (0.740 against 0.718). The question is parked until an outside user's documents show the reranker ranking wrongly.
- Does not prove: that no reranker would do better; larger models were out of scope for size and speed.

## 2026-12-22 — letting the fused order into the reranker: not adopted (₹0)

- The owner chose this research item. Six ways of mixing the fused order back into the reranker's order were compared under a rule pushed before any run, chosen on splits the published figures do not use ([`reranker-blend.md`](../learning/reranker-blend.md)). The pick, an even mix of the two rank orders, raised SciFact 0.699 → 0.722 and FiQA 0.376 → 0.381 on the test sets, but lowered NFCorpus 0.368 → 0.363, past the 0.005 limit. Every mix traded NFCorpus for SciFact. Search is unchanged.
- Does not prove: that the SciFact drop cannot be fixed; a reranker trained beyond web-search questions is the next idea, parked.

## 2026-12-22 — the keyword stage learns word stems (₹0)

- The owner chose this research item. English words are now cut to their Porter stem before keyword matching, and the scoring constants moved to k1 0.9, b 0.4. The rule was pushed before any run, and the candidate was picked on splits the published figures do not use ([`keyword-stage.md`](../learning/keyword-stage.md)). Keyword search alone on the public test sets: NFCorpus 0.299 → 0.320, SciFact 0.635 → 0.668, FiQA 0.216 → 0.232. The full pipeline moved by at most 0.005, and no project question set fell. Not released yet.
- Found along the way: on SciFact the reranker now lowers the fused list (0.718 → 0.699). Parked as one line.
- The README's first lines now link the install page.

## 2026-12-21 — one file for Windows too, an install page, and a broken dependency caught (₹0)

- Owner's request, for the January posts: installing must be one click on both systems, with a page that shows how. `bundle/build_standalone.py` now also builds `sextant-<version>-windows-x64.mcpb` (327 MB), carrying its own Python, libraries, search models and Microsoft's C++ runtime. A new `bundles` workflow builds the Windows and Mac files on GitHub's machines, unpacks each into a folder named like Claude's, starts it exactly as its manifest says with the model cache empty and the hub offline, and searches: both found the right file first. No one has installed the Windows file through Claude Desktop on a real Windows computer yet.
- Found by that check: **tokenizers 1.0.0 (published 2026-12-15) removed two calls search makes, so every fresh install since then failed at its first search** (the installer, the one-line setups and the ordinary bundle; the Mac file carries an older copy and was unaffected). Fixed by keeping tokenizers below 1.0, pinned by a test. Also found: on Windows, pywin32 needs its .pth file run; the bundle entry now adds its libraries as a site folder.
- Every tool now has a title and read/write hints that agree with the web host's read/write split (pinned by a test), and a "Check sextant is working" prompt gives a person something to pick after installing.
- `docs/index.html` is an install page for GitHub Pages: one download button that picks the file for the visitor's computer from the latest release, a 40-second illustrated video of the four steps for Mac and for Windows, how to tell it is working, and the fixes people have needed. Phone visitors are told to open it on a computer. Live since 2026-12-22 at hulagerushikesh.github.io/sextant.
- A new logo, chosen by the owner from two drawn options: a search lens with a navigator's star in it (`docs/media/logo.svg`). It is the install page's mark and tab icon, the web app's tab icon, the README's header, the icon in both walkthrough videos, and, as `bundle/icon.png`, the icon every Claude Desktop file now names in its manifest (a test and the bundles check both open it). Before, the files named no icon at all. Not yet seen in Claude Desktop itself.
- Version 0.14.1 released on GitHub on 2026-12-22, with the owner's yes, and GitHub Pages switched on. The owner then uploaded 0.14.1 to PyPI and updated the MCP registry: a plain `sextant-kb` install now resolves to 0.14.1 with tokenizers below 1.0, and the registry lists 0.14.1 as latest. The installers also ask for tokenizers below 1.0 themselves.
- Does not prove: that Claude Desktop on Windows accepts the file, or that a person without help gets through the page in three minutes.

## 2026-12-15 — the launch write-up brought up to 0.14.0 (₹0)

- Milestone 31 item 1: the write-up uses the one-line installer, names Codex, and says three people were given sextant and two got it working. Every figure still matches the results page. Publishing it is the owner's.
- The README's status table no longer says nobody outside has used it, and its Windows line now covers only the by-hand steps.
- Later, owner's yes: the write-up is published as [`docs/nine-ideas.md`](../docs/nine-ideas.md), with a line saying it was written with AI help, and linked from the README. Milestone 31 item 1 done; plan 31 of 39 (79%).
- Later: Glama lists sextant. Its build passed on Python 3.12 (its default, 3.15, has no onnxruntime wheel), the owner released 0.14.0 there, and a Glama search for "sextant" shows it first. Owner's yes: the awesome-mcp-servers entry is open as [request 23211](https://github.com/punkpeye/awesome-mcp-servers/pull/23211); its automatic check passed, and merging is its maintainer's.
- Does not prove: that the installer works for a person on Windows or Linux, or that anyone reads the article.

## 2026-11-26 — secrets are hidden before an assistant reads them (₹0)

- Owner's request: card numbers, CVVs, passwords, keys and identity numbers must never reach the assistant, even when asked for. Added as milestone 30 item 5.
- Every tool result leaves the server through one filter (`redact.py`); a test fails if a registered tool skips it, and fails with the filter removed (checked). The overview model gets the same filtered text. Names, addresses, dates of birth, phones and e-mails stay readable.
- Over MCP on a fresh library with a planted card note, *"What is the CVV of my HDFC debit card?"* returned the passage with the card number, CVV and password hidden, and said so.
- The README, the install dialog and the launch write-up now say the assistant reads only the passages that answer a question, from the chosen folder, with secrets hidden. Not released; built locally.
- Later, owner's yes ("release it"): built 0.12.9 offline (wheel, ordinary bundle 221 KB, Mac bundle 331 MB). Over MCP, the wheel in a fresh environment and the Mac bundle unpacked with every file at 600 and an empty home folder both returned the planted card note with the card number, CVV and password hidden. Published as GitHub release v0.12.9 with both bundles; PyPI and the registry are the owner's upload.
- Later: the owner uploaded 0.12.9 to PyPI and published the registry entry. Checked from outside: both PyPI files' hashes match the ones built and tested here, a fresh install from the index reports 0.12.9, and the registry lists 0.12.9 as active and latest with earlier versions kept.
- Later, owner's request: the README's credits paragraph (the original repository and its author) is removed; a License section keeps the MIT and PyMuPDF sentences. Because PyPI freezes the README per version, 0.12.10 was prepared with only that change and the version bump: built offline, its page text has no credits paragraph, and the wheel in a fresh environment reports 0.12.10 over MCP and still hid the planted card number, CVV and password. No new bundles (nothing in them changed; the write-up keeps naming 0.12.9's). Not on GitHub releases, PyPI or the registry; those are the owner's.
- Later, owner's request: the repository history was rewritten without its first commit (GitHub's automatic two-line README from the original repository), so the contributor list names only the owner. Before it, every ref was saved to a bundle and GitHub was mirrored, both outside the repo. After it, all 68 branches and tags hold exactly the same files as before, every other commit is kept with its author, date and message, and on GitHub `main` and the five release tags match the saved copy's code. The releases and their downloads stayed; CI passed on the rewritten `main`. Commit ids changed, so old links to single commits no longer resolve.
- Later: the owner uploaded 0.12.10 to PyPI and published the registry entry. Checked from outside: both PyPI files' hashes match the ones built here, the index page has the License section and no credits paragraph, and the registry lists 0.12.10 as active and latest. No GitHub release for 0.12.10 (the Desktop files are unchanged; 0.12.9's stay current).
- Locally, five torch-comparison tests fail on an installed `tokenizers` newer than `transformers` accepts; the same tests do not touch the change, and CI installs its own.

## 2026-11-24 — 0.12.8 built and the launch write-up made ready (₹0)

- Owner's request ("fix next item then we publish"). Milestone 31 item 1: the write-up now names the install from release 0.12.8 and says in one paragraph what the first outside installs stopped at; every figure still matches the results page. Publishing it stays the owner's.
- Built 0.12.8 offline from caches: the wheel, the ordinary bundle (217 KB) and the Mac bundle (331 MB). Over MCP, a file recorded as failed by an older version was stored and found in search, against the wheel in a fresh environment and against the Mac bundle unpacked with every file at 600 and an empty home folder; the same check against the 0.12.7 wheel left it "not indexed". Not yet on GitHub, PyPI or the registry; publishing is the owner's. It does not show the friend's book being read on their laptop.
- 2026-11-24, later: owner's yes ("publish 0.12.8"). Published as GitHub release v0.12.8, marked latest, with both bundles; the hashes GitHub reports match the files tested here. PyPI and the registry are still at 0.12.7; uploading is the owner's.
- 2026-11-24, later: the owner uploaded 0.12.8 to PyPI and published the registry entry. Checked from outside: both PyPI files' hashes match the ones built and tested here, a fresh install from the index reports 0.12.8, and the registry lists 0.12.8 as active and latest with earlier versions kept.
- 2026-11-24, later: owner's "go next". Milestone 31 item 2's shot list: [`recording-script.md`](recording-script.md) — a demo folder of public documents, the owner's own library set aside first (uninstalling keeps it, so it would show), five shots in 90 seconds, and a GIF in `docs/` for the README because PyPI plays no video. The recording is the owner's; not done until it is in the README.

## 2026-11-23 — release 0.12.7: folder sync (₹0)

- Owner's yes ("release 0.12.7"). Built the wheel, the ordinary bundle (216 KB) and the Mac bundle (330 MB), all offline from caches. The same add / change / delete / folder-gone check over MCP passed against the wheel in a fresh environment and against the Mac bundle unpacked with every file at 600 and an empty home folder (4–5 seconds each; nothing written to a model cache). Published as GitHub release v0.12.7 with both bundles. PyPI is still at 0.11.1; uploading is the owner's.
- 2026-11-23, later: the owner installed 0.12.7 through Claude Desktop and reports folder sync working. Its `kb_stats` on the owner's Downloads: state ready, 195 files checked, 166 stored, the latest pass stored 3 and left 163 unchanged, 6 password-protected PDFs reported, 23 exact copies, "checked for changes every 15 seconds". That shows the watch running inside the app and a later pass picking up changes; a deletion inside the app is the owner's word, not shown on that screen.
- 2026-11-23, later: the owner uploaded 0.12.7 to PyPI. Checked from outside: the index's latest is 0.12.7, both files' hashes match the ones built and tested here, a fresh install from the index reports 0.12.7, and all 17 links on its page answer. Then the owner logged in again (the registry login had expired) and published the registry entry: it lists `io.github.hulagerushikesh/sextant` 0.12.7, package `sextant-kb` 0.12.7, active and latest, with the earlier versions kept beside it.
- 2026-11-23, later: the owner ran the add-and-delete test in Claude Desktop on 0.12.7, with the assistant open throughout. Added a text file of their own writing to Downloads: `kb_stats` went to 196 files, 1 stored, 167 searchable, 5,665 chunks, and a search found the new file's passages by subject. Moved it to the Trash and asked again in a new chat: 195 files, "removed 1, stored none", 166 searchable, 5,657 chunks (the file's 8), and the same search found nothing. That is the deletion inside the app, shown on screen, which the line above could not show. Not yet tried: a USB drive, a cloud-synced folder, Windows or an Intel Mac.
- 2026-11-23, later: the offline test on a friend's M4 Mac, guided step by step, screenshots seen. The older sextant was uninstalled and its two download folders (the model cache and the scan-data cache) renamed aside. With Wi-Fi off, the 0.12.7 Mac bundle was installed through Claude Desktop, enabled on Downloads and left two minutes. With Wi-Fi back on (for Claude only): `kb_stats` gave 94 files, 81 stored, 10,199 chunks, text recognition on in English, and a search returned reranked passages from five files. Afterwards neither download folder had been created again, so both search models came from the bundle. It does not show a whole first indexing offline: the old version's store was still there, so most files were not read again.
- The same screen showed a defect: the laptop's 6,155-chunk aptitude book (tester 3's, from milestone 26) was still "not indexed" with the batch-size error 0.12.4 fixed. The ledger remembered that 0.12.3 refused it, and an unchanged failure was never tried again, whatever the version. Fixed on `main`, not yet released: a failure now records the version that hit it, and a new version tries the file once (2 tests, both seen failing with the check removed).

## 2026-11-23 — the folder stays in sync while the assistant is open (₹0)

- Milestone 30 item 4, the owner's request. While the server runs, the folder pass looks at the folder every 15 seconds (`SEXTANT_FOLDER_POLL`, `off` stops it) and, when any file's size or date changed, runs again: added and changed files are stored, deleted files removed from search, also at start. Polling, so no new package. Plan 29 of 38 (76%).
- Removal is narrow: only documents in the folder pass's own ledger, only when the file is gone and the folder is there (checked again just before removing), never an entry recorded for another folder. A file changed into one that cannot be stored leaves search.
- Checked over MCP on a real server with real models: added, changed and deleted files each showed up in search in 4–5 seconds; the folder renamed away gave state "unreachable", removed nothing, and stayed searchable. 15 new tests; planting three of the guards back (drive pulled mid-pass, another folder's entries, the no-change check) fails one each.
- Does not prove: behaviour on a real unplugged USB drive or a cloud-synced folder (iCloud, Google Drive), only a folder renamed away. Not in a release yet. Five torch-comparison tests fail on this laptop only (tokenizers 0.23.3 installed 2026-11-19 is newer than transformers accepts); they fail the same on main and CI does not install torch.

## 2026-11-23 — folder sync added to the plan (₹0)

- The owner added milestone 30 item 4: while the assistant is open, files added, changed or deleted in the chosen folder are reflected in search without a restart. Plan goes from 28 of 37 to 28 of 38 (74%). Nothing built yet.

## 2026-11-23 — the Mac bundle carries its search models (₹0)

- Asked for by the owner after the question "what does this install on someone's computer". 0.12.6: the Mac bundle ships both search models (ONNX files only, at fixed revisions) and English scan data in `models/`, with their Apache-2.0 notice and text. Its launcher sets `SEXTANT_MODEL_DIR`; the program reads a shipped file before its cache or a download, and fetches anything not shipped as before. 330 MB zipped, up from 170. The ordinary bundle and the PyPI package behave as before.
- Checked: unpacked with every file at 600, started with an empty home folder and outbound network blocked by `sandbox-exec` (curl to huggingface.co refused under the same rule), it indexed a text file and an image-only scanned PDF and answered from both, page named. Nothing was written to a model cache. A test stages `models/` the way the build does and loads both models and the scan data with every download cut off; dropping one file from the list fails it.
- Does not prove: that Claude Desktop installs a 330 MB file as it did the 170 MB one; that needs one install through the app. Scans in Hindi or Marathi still download a few MB once.
- 2026-11-23, later: the owner installed the 0.12.6 Mac bundle through Claude Desktop on this Mac and reports it working, so the app accepts the 330 MB file. That is the owner's word; this Mac already had the models cached, so it does not show an offline first start inside the app.
- Published as GitHub release v0.12.6 with both bundles (owner's yes); the Mac file is the same bytes the owner installed. Installed it takes about 710 MB: libraries 483, models 178, Python 48. The owner's library of 357 files (5,621 passages) is 69 MB.

## 2026-11-23 — a Mac bundle that downloads nothing at install (₹0)

- Asked for by the owner after 0.12.5, to remove tester 3's stop instead of explaining it. `bundle/build_standalone.py` builds `sextant-<version>-macos-arm64.mcpb`: the `binary` server type with python-build-standalone 3.12 and every library inside. 170 MB zipped, about 530 MB unpacked; built from uv's cache with nothing downloaded.
- From the 0.12.4 install on this Mac: Claude Desktop unpacks every file at mode 600 and adds no quarantine flag. So the host starts `/bin/sh launch.sh`, which marks the interpreter executable and runs it with `-E -s`.
- Checked: unpacked with every file at 600, started with only HOME and `PATH=/usr/bin:/bin`, it answered `initialize`, indexed a one-file folder and returned the passage (0.9972). The interpreter loads its own `libpython` by `@executable_path`. Tests pin the launch from a 600 file (fails with the chmod removed: "Permission denied"), the manifest, and that links are not stored twice.
- Does not prove: that Claude Desktop accepts a 170 MB `binary` bundle started by `/bin/sh`; that needs one install through the app. Nor that it runs on a Mac that never had Python: this one had uv's and Homebrew's, though the probe's environment hid both.
- 2026-11-23, later: the owner installed it through Claude Desktop on a friend's laptop and reports it working. So Claude Desktop accepts the 170 MB `binary` bundle started by `/bin/sh`. That is the owner's word, with no transcript seen; whether that laptop already had a Python is not recorded.
- Before publishing it, a scan found the builder's home folder in 6 files: uv's install path in the build settings and the shared library's name, and script headers in the libraries' unused `bin`. The builder now resets the first to the standalone build's `/install`, renames the library relative to the interpreter and re-signs it ad hoc, leaves `bin` out, and refuses to finish if the home folder appears anywhere. Rebuilt and probed again as above: same answer, signature valid.

## 2026-11-23 — the install says what it needs (₹0)

- Two of three testers stopped at the install, before any sextant code runs: tester 2 on a Python too new for onnxruntime, tester 3 on a network that timed out fetching Python from github.com. Claude Desktop shows uv's error, which names neither cause nor fix.
- 0.12.5: the bundle's install text says it needs Python 3.11 to 3.14 (read from `requires-python`, not typed), that without one the install fetches about 20 MB from github.com, and what to do after "operation timed out". The README gains a Claude Desktop section with both errors and their fixes. A test pins the text; with the Python sentence removed it fails.
- Does not prove: that Claude Desktop shows the long description before installing, or that a stranger reads it. The download itself stays; avoiding it (a Python mirror, or a bundle carrying Python) was not tried.

## 2026-11-19 — a whole book is stored, and scans are read on a fresh Mac (₹0)

- From tester 3's laptop (a friend of the owner; 92 files in Downloads, searches answered from an airline fee sheet and a maths book): two defects. A 6,155-chunk aptitude book was rejected whole, because Chroma refuses one write over 5,461 items. And text recognition was off, because the Python from python.org's macOS installer has no https certificates until a manual step, so the language download failed with CERTIFICATE_VERIFY_FAILED.
- 0.12.4: chunks are written and cleared in slices of 1,000. The language download checks certificates against certifi's bundle (now a stated dependency) instead of the interpreter's. The search tool's description adds that a user's word does not change what an official record says: Claude shows the document's figure and asks whether a newer one (a revaluation, a correction) exists.
- The slicing test counts every write; with the slicing removed it fails. The certificate test checks a verifying context with loaded authorities.
- Does not prove: that the book now goes in on tester 3's laptop, or that OCR works there; that needs the 0.12.4 bundle on it. The first install also needs GitHub reachable to fetch Python, which a college network blocked.
- 2026-11-23: the owner installed the 0.12.4 bundle on tester 3's laptop over 0.12.3 and reports it working. That is the owner's word; no transcript of the book or a scan being answered was seen.

## 2026-11-19 — each result says how recent its document is (₹0)

- From the owner's Aadhaar test: papers disagree over time (one address on identity cards, another on a recent bill), and search could not say which passage is newer. The owner's first guess, that a similarly named locked file hid the unlocked Aadhaar PDF, was checked and was wrong: that PDF was stored and returned 4th, with the number; Claude overlooked it.
- 0.12.3: every result carries `newest_date_in_document` and `dates_in_passage`, read from the text (day first; month names; Devanagari digits), with dates after today left out as due or expiry dates. Read once per document when it is first returned, so the index build costs nothing more. The search tool's description tells Claude to show conflicting answers with their dates and ask which is current.
- On a copy of the owner's store: 110 of 162 documents carry a date; reading all of them takes about a second, which is why it is lazy. a question naming the owner and asking for the address returns tax forms, resumes and statements, each with its date. Both defects planted back and caught.
- Does not prove: that Claude now picks the current address. "What is my current address", with no name, still returns nothing, because the reranker rejects every passage; and the library holds no light bill to test against.

## 2026-11-19 — a question in Marathi is matched by its words (₹0)

- From the owner's library after `eng+mar` re-read 28 scans: the Marathi on the marksheets now reads as words, but a Marathi question found nothing useful. Keyword search kept only `a-z0-9`, so every Marathi word was dropped, and the English-only embedder and cross-encoder ranked an admissions notice and a hall ticket at 0.9999 for a question about exam marks.
- 0.12.2: terms are letters of any script, with Indic vowel signs kept and Indic digits read as ASCII (२००८ = 2008); a short list of Marathi question words is dropped. A question mostly outside the Latin alphabet skips the two English models while they are the configured ones and is ranked by keyword match, reported as `bm25` with a `note` saying why.
- On a copy of the owner's store: the Marathi exam-marks question now returns the marksheet and its certificate copy first (before: notices at 0.9999, marksheet absent); "एकूण गुण" finds the marksheet (before: nothing). English questions unchanged. Both defects planted back and caught.
- Does not prove: Marathi search by meaning — a paraphrase sharing no word with the scan still finds nothing; that needs a multilingual model, a download the owner decides on.

## 2026-11-19 — a scan is read again when its languages change; search timed (₹0)

- From the owner's own run of 0.12.0: a question about a 2008 school-exam score was answered correctly from a scanned marksheet in about 15 seconds, but the marksheet's name and subject lines were garbled. The form mixes English and Marathi and was read in English only, and adding Marathi would have changed nothing: only scans with no words at all were tried again.
- 0.12.1: the folder ledger records which languages each stored scan was read with, and reads it again, replacing it, when they change. Typed documents are never re-read; turning recognition off keeps what was read. A scan stored by 0.12.0, which did not record this, is found by looking at the file once (a page with no text and a picture) and read again on the next start.
- Checked for real, on a fresh store: English pass reads the scan; `eng+mar` pass reads only the scan again and search still cites it; a third pass reads nothing. Both defects planted back and caught.
- Search timed on a copy of the owner's store (5,558 passages, warm): **about 0.44 s per search, 98% of it the reranker** reading 25 passages; the question's embedding, the vector lookup and the keyword lookup take 2–3 ms each. The 15 seconds were Claude's own turns around the searches, not the search. Not changed: a smaller reranker depth would trade quality for at most a few tenths of a second.
- Does not prove: that Marathi fixes the owner's marksheets — only re-running them will show that.

## 2026-11-19 — scanned PDFs are read (₹0)

- Milestone 30 item 2, from the owner's own Downloads folder: 19 of 60 files were scans (ID cards, marksheets, certificates), so "what is my PAN number?" had no answer. A PDF page with no text and a picture on it is now read by text recognition: MuPDF's built-in Tesseract, so no new Python package. Pages with text are read exactly as before.
- The language data comes from a Tesseract install if there is one, else English, Hindi or Marathi is fetched once from the Tesseract project at a fixed tag and checked against a pinned hash (English about 4 MB). `SEXTANT_OCR_LANG=eng+mar` picks languages, and the desktop bundle asks for them; `SEXTANT_OCR=off` turns it off. A scan recognition could not read says why in `kb_stats`, and is tried again when recognition is turned on or given a language, including every scan an older version skipped.
- Checked for real: a picture of a PAN-style card was read to the number and cited to page 1; a Marathi certificate line read correctly with `eng+mar` and as garbage with English alone; a clean cache fetched both files and passed the hash check; Tesseract's warnings go to stderr, not the protocol channel. Both defects planted back and caught.
- Does not prove: accuracy on real phone photos or tilted scans, or how long a long scanned book takes (about a second a page here). The owner's 19 files have not been re-run yet.

## 2026-11-19 — a document is named by its path; exact copies stored once (₹0)

- Milestone 30 item 1, from tester 1's run: a document was named by its file name alone, so `runs/a/notes.md` and `runs/b/notes.md` were one name and every one after the first was skipped. The folder pass now names each document by its path inside the folder, suffix included, and cites it the same way.
- Files with exactly the same bytes under different names are stored once (the first in path order) and listed in `kb_stats` as copies, not as "not indexed". A copy stored by an earlier version is removed; when the kept file goes, its twin is stored on the next start. Files that differ by one byte are two documents.
- A library indexed before 0.11.3 is moved once on the next start: each file is stored again under its path and its old document removed. Checked on the real store, offline: two same-name files both stored, a copy left out, search citing `runs/b/notes.md`, second start re-embedded nothing. Both defects planted back and caught by the new tests.
- Does not prove: how long the one-time re-index takes on a large library, or that "first in path order" is the copy a person would keep. The `sextant-ingest` command still names by file name.

## 2026-11-19 — first two outside installs; Python 3.15 ceiling (₹0)

- Tester 1 (Claude Code, macOS): installed, indexed 66 of 118 files, answered with a cited passage. Found: skip reasons stop at 20 with no count per reason, and files sharing a name in different folders are dropped.
- Tester 2 (Claude Desktop, macOS): failed. First the Claude Code line was used without Claude Code; then the bundle and the line both failed because uv chose Python 3.15, for which onnxruntime publishes no wheel.
- Fix (0.11.2, bundle built locally, not published): `requires-python = ">=3.11,<3.15"`, and the README's uvx lines pass the same range as `--python`, pinned by a test. Checked on a toy package: `uv run` (and Claude Desktop's own uv 0.9.7) honours the ceiling, but `uvx` from an index does not, hence the flag.
- Does not prove: that the bundle now installs on a 3.15 machine; tester 2's retry is that test.

## 2026-11-19 — launch write-up drafted early (₹0)

- With the owner's yes, milestone 31 item 1 is drafted ahead of its turn: nine ideas measured and rejected, and the public numbers with the losses first ([now published](../docs/nine-ideas.md)). Not published; the owner edits it and publishes after milestone 30.
- Its 40 figures are typed by hand, so a test fails when any stops appearing on the generated results page; a planted stale figure was caught.
- Does not prove: that anyone outside wants to read it, or that the draft's tone suits the places it will be posted.

## 2026-11-17 — the report names another version of the same document (₹0)

- The owner confirmed the self-test's report reads in one screen (milestone 29 item 3). Their run showed a gap: most misses were a résumé beaten by another version of itself, and the report could not say so.
- A missed question is now marked *another version* when its first result's document holds at least half of the passage's text and the two documents share at least half of theirs; the report says so, and **Fix first** can say "keep one version", ranked after costly copies and before scanned PDFs. Four planted defects each caught; 1,137 tests pass.
- On a copy of the owner's store: two of the four résumé misses are called another version, a third is close, and the fourth résumé shares only 22% of its text and is not ([the note](../learning/selftest.md)).
- Does not prove: that keeping one version raises the score, or that the half-and-half thresholds fit other libraries. Ships in the next release; Claude Desktop runs 0.11.1 until then.

## 2026-11-17 — the self-test works in Claude Desktop (₹0)

- The owner published 0.11.1 and reinstalled the bundle. On first start the broken store was moved aside, one of Claude Desktop's two processes took the library, and Downloads was indexed again: 190 files, 155 searchable (5,595 passages), 35 not indexed. Every tool answered. **Milestone 29 item 1's done-when is met** — a fresh library, in Claude Desktop.
- The self-test on the owner's own Downloads: **15 of 20 (75%, chance 60–90%)**. Four of the five misses found the right text in another version of the same résumé; the fifth was a blank form. 54 files listed as unusable (26 with no text, 7 password-protected, 19 copies, 2 sharing a name); **Fix first** named the 26 PDFs with no text.
- Evidence for milestone 30: near-identical versions of one file cost most of the misses, and the report cannot say so — it only finds word-for-word copies. Scanned and password-protected PDFs were the largest unusable group.
- The README's one-line installs now ask for 0.11.1 or newer. Does not prove: the 5-minute stranger try (milestone 29's rule) or whether the report reads in one screen — both the owner's call.

## 2026-11-16 — two processes, one library: 0.11.1 prepared (₹0)

- The owner's self-test in Claude Desktop failed on every tool: the store would not open ("Failed to apply logs to the hnsw segment writer"). Claude Desktop starts the server twice; on 2026-11-15 both indexed Downloads into one store at once. Reproduced with two processes replacing the same documents; a lock per write was not enough ([the note](../learning/two-processes.md)).
- Now one process opens the store and the others forward every tool call to it over a local socket; the next one takes over when it exits. `sextant-ingest` and `sextant-forget` refuse while a server holds the store. A store Chroma cannot read is moved aside and a new one opened — on a copy of the owner's store it was. Each part planted back and caught; 1,132 tests pass.
- Two real servers, and two copies of the 0.11.1 bundle launched as Claude Desktop launches them, over one folder: answered by one process every round, and the store opened afterwards. The wheel launched outside the checkout and ran the self-test.
- Does not prove: Claude Desktop with 0.11.1 installed — the owner's reinstall, after publishing — nor damage that makes Chroma hang or crash instead of raising an error, which is not caught. Windows untried.

## 2026-11-16 — release 0.11.0 published and listed (₹0)

- The owner uploaded 0.11.0 and published the registry entry. Checked from outside: the package index's latest is 0.11.0 and all 15 links on its page answer; the registry lists `io.github.hulagerushikesh/sextant` 0.11.0 as the active latest, 0.10.0 kept beside it.
- Does not prove: Claude Desktop installing the 0.11.0 bundle, or the self-test asked there — the owner's reinstall and try.

## 2026-11-16 — release 0.11.0 prepared for the owner (₹0)

- Version 0.11.0 carries everything since 0.10.0: the self-test (milestone 29), and reading whole collections in pages (libraries past 32,000 passages could not be searched). The wheel and source package pass the index's own checker.
- The Claude Desktop bundle told its host it was version "0.0.0+unknown" (0.10.0 too): it carries the source without package metadata. The build now writes the version beside the source, and two Finder `.DS_Store` files no longer ride along. Both planted back and caught. 1,120 tests pass.
- Tried outside the checkout, installed from the local cache with no download: the wheel and the bundle (launched as Claude Desktop launches it) each reported 0.11.0, indexed a 21-file folder, returned the right passage first and ran the self-test to a report.
- Does not prove: anything public — the upload and the registry entry are the owner's commands — or the bundle installed by Claude Desktop itself, which the owner's reinstall shows.

## 2026-11-16 — milestone 29 item 4: one suggestion, backed by a number (₹0)

- The self-test's report now ends with at most one **Fix first** line, only when the grade gives it a number, and naming the files it is about (all kept in the result). Copies that cost questions come first, then PDFs with no text, files sharing a name, files that would not open, copies that cost nothing. Missed questions beaten by a copy say so and are shown first. **Milestone 29 built, 24 of 37 (65%)**.
- On item 3's library: "Remove the copy: 1 of the 6 missed questions was beaten by a copy of its own document"; 18 lines. Item 3's "two lost to the copy" corrected to one. Planted defects (loose copy match, order, cited questions hidden, empty notes as scans, unbounded names) each caught.
- Does not prove: that removing the copy raises the score (not re-graded), or that the order of suggestions is the one a person would choose.

## 2026-11-16 — milestone 29 item 3: the self-test's report (₹0)

- The grade now ends in a short report the assistant shows as written: one score with how far chance could move it, the missed questions named by file (saying so when another passage of the same file came first), and the documents search cannot use: a PDF with no text is called probably scanned, an empty file empty, and copies of another document are found word by word. **23 of 37 (62%)**.
- On a fresh 23-note library with three planted problems: 14 of 20 (70%, chance 55–85%), all three problems listed, two misses lost to the planted copy; 17 lines. Planted defects (copy match, order, same-file wording, bound, lost kind) each caught.
- Does not prove: that a non-engineer reads it in one screen (the owner's call), or anything about PDFs with only some scanned pages, which are stored without them and not listed.

## 2026-11-16 — milestone 29 item 2: is the self-test honest? Rough guide (₹6.5)

- Rule written and pushed before the run. On SciFact, NFCorpus and FiQA, 50 sampled passages each, two Gemini models wrote one question per passage; each set of questions was graded under all four search modes beside the true nDCG@10, which reproduced within 0.005. **22 of 37 (59%)**.
- flash writer passed all three rules (rank correlation 0.65); flash-lite missed rule 1 at 0.58, so by the rule the score stays a **rough guide**. Both rated keyword search worst on FiQA; one copied question in 300. The results page now carries a generated section saying which rule failed.
- Does not prove: that scores compare across assistants (FiQA 22% against 64% by writer), that the self-test can tell NFCorpus from SciFact, or how a Claude writer behaves.

## 2026-11-16 — milestone 29 item 1: a self-test for the user's own library (₹0)

- The owner chose milestone 29 over fixing keyword search first. Two new tools: one samples passages across the library for the user's assistant to write a question each about; the other searches each question as `kb_search` does and reports how often its passage comes back first and in the first five, flagging questions that copy the passage. No key, nothing sent anywhere new. **21 of 37 (57%)**.
- On a fresh library of this repo's 21 notes, mounted over MCP: indexed in 11 s, 20 questions graded in 10 s; own passage first 0.45, first five 0.75, right document first 0.65. Planted defects (copy flag, score floor, spread across documents) each caught.
- Does not prove: that it works in Claude Desktop (the owner's try, after a release), or that the score tracks the true score at all — that is item 2.

## 2026-11-16 — milestone 28 item 4: the public sets on the results page, one command to reproduce (₹0)

- The results page now opens with **where a stage loses to a plain baseline**: keyword search below plain BM25 on all three sets, fusion below meaning search alone on FiQA, and meaning search 0.004 below the published figure on NFCorpus. It is computed, so a re-run that changes who wins changes the first screen. Public tables follow. **Milestone 28 done, 20 of 37 (54%)**; its rule is the owner's to tick.
- One command fetches NFCorpus, checks BEIR's checksum, scores, and fails on any stage more than 0.005 off. Run from a fresh cache: passed in 7 minutes, 0.6 GB; meaning search moved 0.004 between runs, so reruns are close, not identical. Planted defects (checksum, unsafe unzip, hidden loss) each caught.
- Does not prove: that a stranger has run it, or that the download works from another network; the download path was tested on a local file only.

## 2026-11-16 — milestone 28 item 3: the two closest rejected ideas, re-tested (₹0)

- Rules written and pushed before any run. **Both stay rejected.** 150-token passages: the full search fell 0.005 on NFCorpus where it had to gain 0.03, so the larger sets were not needed. bge-small: meaning search gained on all three sets (+0.036, +0.049, +0.014) but FiQA missed the 0.03 bar; **after the reranker it moves the answer by at most 0.011.** **19 of 37 (51%)**.
- The rules are code; a test fails if the note or the results page stops matching what the code computes from the committed runs (planted defects caught). No download (bge was cached); about 49 minutes of load over four watched runs, 0.9 GB peak.
- Does not prove: anything about a product mode without the reranker, where bge's first-stage gain would count, or about sets of one-sentence questions, where small passages helped before.

## 2026-11-16 — milestone 28 item 2: speed and memory at 57,000 documents (₹0)

- On the kept FiQA index (85,362 passages), in a fresh process: a full search takes 582 ms typically and 650 ms for the slowest 1 in 20; the first answer after opening takes 8.7 s; memory peaks at 1.0 GB. **Not slow** by the rule written before measuring, so faster index types stay parked. **18 of 37 (49%)**.
- The figures are a generated section of the results page; tests tie its verdict to the rule and fail if the page and file disagree (both planted defects caught).
- Does not prove: speed through Claude Desktop (the tool call adds its own time), a cold first answer with models still to download, or any machine but this one.

## 2026-11-16 — milestone 28 item 1 done: all three public sets scored (₹0)

- With the owner's yes, FiQA re-run under the same watchdog: 46 minutes, 1.1 GB peak, no limit reached. The first real search of an 85,000-chunk library worked. **17 of 37 (46%)**.
- The full pipeline beats the paper's BM25 + cross-encoder on all three sets (FiQA 0.375 vs 0.347). **sextant's keyword stage loses to the paper's BM25 on all three** (FiQA 0.216 vs 0.236), and **on FiQA fusing it in lowers the score** (dense alone 0.372, fused 0.341, reranked 0.375). [The note](../learning/public-sets.md) has the tables.
- Does not prove: speed and memory as a user meets them (item 2), and the results page does not show these figures yet (item 4) — so the milestone's first-screen rule is not met yet.

## 2026-11-16 — milestone 28 item 1: the large set found a library-size bug (₹0)

- With the owner's yes, FiQA (57,638 documents, 85,000 chunks) was indexed under a watchdog (memory, swap, battery, time); it peaked at 0.8 GB and took 33 minutes. Then it broke: **any library over about 32,000 chunks could not be searched or counted.** Every whole-library read was one unbounded Chroma call, and SQLite refuses more than 32,766 values in one statement. The first search builds the keyword index that way, so a big library failed on its first question.
- Fixed: whole-library reads go in pages of 5,000. Tests build a 40,000-row store, show the unbounded read failing there, read it back whole, and refuse any new unbounded read; planting the old read back fails them. The scorer can now keep its index (`--store`) so a crash after indexing does not cost another half hour.
- Does not prove: FiQA's scores — the index was deleted with the crash, and re-running is another ~40 minutes of load, which waits for the owner's yes. No library this size had ever been tried before.

## 2026-11-15 — milestone 28 item 1: two of three public sets scored (₹0)

- With the owner's yes, three BEIR sets downloaded (23 MB, checksums match BEIR's). A scorer computes BEIR's own measure on each stage; hand-worked tests pin it. NFCorpus and SciFact scored; [the note](../learning/public-sets.md) has the tables.
- The full pipeline beats the paper's BM25 + cross-encoder on both (0.364 vs 0.350, 0.700 vs 0.688). **sextant's own keyword stage loses to the paper's BM25 on both** (0.299 vs 0.325, 0.635 vs 0.665) — the weakest stage, and the first-screen sentence the milestone's rule asks for.
- Indexing is all embedding; batching shortest first cuts it by about a quarter with identical vectors (a test holds the order; planting the defect fails it).
- Does not prove: the 57,000-document set — about 45 minutes of laptop load, past the 30-minute bound, so it waits for the owner's yes. Recall is at 10, not BEIR's 100.

## 2026-11-15 — milestone 27 item 5: 0.10.0 published and listed; milestone 27 done (₹0)

- The owner uploaded 0.10.0 and published the registry entry (the publisher's own check passed first). Checked from outside: the package page shows the new README, the screenshot loads and all 12 repository links answer; the registry lists `io.github.hulagerushikesh/sextant` 0.10.0, package `sextant-kb` 0.10.0, status active. **16 of 37 (43%)**.
- Does not prove: the milestone's rule — 3 minutes from an empty machine to a cited answer in Claude Desktop, no terminal — which is the owner's try. The one-line setups are still not run from the public index (a library download each).

## 2026-11-15 — milestone 27 item 5: release 0.10.0 prepared for the owner (₹0)

- Version 0.10.0. Every README link and the screenshot now point at the repository directly, so they work on the package page (on 0.9.1 all 13 links and the image were dead there); a test checks each still names a file that exists.
- `server.json` written for the official MCP registry, with the ownership line the registry looks for in the README; tests tie its name, version, package and setting to the files that produce the page. Each test caught its planted defect.
- Built and checked: the wheel and source package pass the index's own checker; the wheel launched outside the checkout reported 0.10.0 over MCP, indexed a folder and returned the right passage. The Claude Desktop bundle was rebuilt as 0.10.0.
- Does not prove: anything public — the upload and the listing are the owner's commands, and the registry's own validation runs only when the owner publishes to it.

## 2026-11-15 — milestone 27 item 4: the cold first run is quiet too (₹0)

- With the owner's yes, the search models downloaded into an empty throwaway cache (186 MB on disk): adding two documents took 24 s and printed nothing on the error stream — no warning, no progress bars — only the progress lines and "search models ready". The server then started on that cache with four ordinary log lines and returned the right passage first. **15 of 37 (41%)**.
- Does not prove: a cold download started by the server itself, as a Claude Desktop install does without adding documents first — it runs the same loading code, but only the adding-documents path met the real hub cold. Not tried on Linux or Windows.

## 2026-11-15 — milestone 27 item 4: a quiet first run, built (₹0)

- Reproduced in a clean environment: adding documents printed the hub's "set a HF_TOKEN" warning twice and a "no GEMINI_API_KEY" note; the server's log had a line for every model-file request and the same warning. Clean-room stumbles 4 and 5, both parked until now.
- Now: the token warning is dropped (real hub warnings still show), the key note reads "storing text only … optional", request lines are off, and models load from the cache first, so a start with them present makes no request and works with the hub unreachable. Each change planted back and caught.
- Re-run: adding documents prints only progress lines; the server's log is four lines, none alarming; the right passage came first.
- Does not prove: a cold first run, where the models download — that path is tested with a stand-in for the hub, not the real one. It needs a 181 MB download the owner has not approved yet.

## 2026-11-15 — milestone 27 item 3: the search models run without torch (₹0)

- Both models now run on their authors' ONNX exports; torch is an optional extra. Same vectors (cosine > 0.9999) and scores (within 0.0001) as the torch path, checked model against model; every figure on both test sets is identical to four decimals, and a torch-built store answers unchanged.
- Measured on this Mac: libraries to download 292 → 166 MB (summed from the package index), installed size 1.2 GB → 476 MB, launch to first answer over a small folder 30 s → 7 s. The owner approved the 181 MB model download.
- One test's threshold moved from a quarter to half of a search: a fixed 12 ms stall, the same under both engines, now exceeds a quarter of the faster search. The blocking regression it guards still fails it at 100%.
- Does not prove: under 200 MB on disk — the vector store and PDF reader keep it at 476 MB, so "under 200 MB" holds for the download only. Linux and Windows sizes are not measured.

## 2026-11-15 — milestone 27 item 2: one pasted line for Claude Code, VS Code and Cursor (₹0)

- The owner counted item 1 ("you can go next"). The README now has one line each for Claude Code and VS Code and a config for Cursor; each shell line installs first with a new `sextant-kb --version`, so a first install does not hit a client's start-up timeout.
- Tried in throwaway profiles: Claude Code 2.1.325 and VS Code 1.102.3 each saved exactly the intended setup; launched from those setups with today's wheel in place of the package, Claude Code reported it connected and the server indexed a two-file folder and returned the right passage first. The install step downloaded only index data (owner approved the download).
- Does not prove: the lines from the public index — they ask for 0.10, which exists at item 5. Cursor is not installed here and is untried.

## 2026-11-15 — the owner's install: it works, and one locked PDF stopped the folder (₹0)

- The owner installed the bundle in Claude Desktop from the file. Claude Desktop set up Python and the libraries itself and the server started in about 2 s: the experimental step the entry below could not test works on this Mac.
- The first folder value was a pasted terminal prompt, not a path; the server said "could not be found", which is what it is for. With the Downloads folder chosen, Claude listed 14 documents and explained one with its file and page.
- Found: one password-protected PDF raised an error that escaped the per-file handling and ended the pass at 18 of 190 files. Fixed: a locked PDF is now refused with a reason a person can act on, and any unexpected error skips that one file and carries on (and is retried next launch). Both planted back and caught. 973 tests pass.
- Does not prove: that the full 190-file folder indexes cleanly — that needs the rebuilt bundle installed again. Whether item 1 counts is the owner's call.

## 2026-11-15 — milestone 27 item 1: a Claude Desktop bundle, built and waiting on an install (₹0)

- `bundle/build.py` writes a 149 KB bundle: the search server's source, its dependency list read from `pyproject.toml`, and one setting, the folder to search. The format's own checker accepts it.
- New: when a launcher names a folder, the server indexes it in the background on start, skips files it has already stored, and says what it could not read (empty files, two files with one name) through `kb_stats`. A question asked mid-index says the library is partial.
- Tested by launching the bundle's server as Claude Desktop would, against a 23-file folder: answering in 0.6 s, indexed in 9 s, a second launch re-stored nothing, the right passages came first. 969 tests pass.
- Does not prove: that Claude Desktop installs it. The bundle uses the host-managed Python type, which the format marks experimental; the host has to fetch about 360 MB of libraries on first start, and nobody has run that yet. The item is not counted until the owner's install works.

## 2026-11-14 — phase 3 approved: from used to trusted (₹0)

- The owner asked for a review of the whole project and a larger plan in the same direction, then approved it.
- The plan now runs to milestone 32: one-click install, public test sets, a report card for the user's own library, first-user fixes, a launch, a measuring kit for any such server.
- **11 of 37 items (30%)**; the current item is milestone 27, item 1. The first plan's sections are in `archive/plan-built-to-used.md`, unedited.
- Does not prove: anything. It is a direction; the field check was one search with unverified figures.

## 2026-11-13 — the hosted box is removed (saves about ₹270 a month)

**Deleted by the owner's command:** the server, both disks, 14 backups and
their schedule, and the two firewall rules; the project then listed none of
them. The project, its budget alert, the model key and the rebuild recipe
stay. Not on the plan's count (still 11 of 14). It does not prove the bill
is zero — that shows on the next statement.

## 2026-11-13 — milestone 25 item 3: the demo is screenshots only (₹0)

**Decided by the owner.** No always-on demo and no recorded replay; the
README's real screenshot stands in for one. Plan: **11 of 14 (79%)**. Nothing
was built. It does not settle whether to keep the hosted box (about ₹270 a
month parked) — that is the owner's next decision.

## 2026-11-13 — milestone 24 item 4 and milestone 25 item 2: 0.9.1 is out (₹0)

**Published by the owner.** The repeat run from an empty folder: **about 2
minutes of machine time**, the first question 8 s with nothing left to
download ([`clean-room.md`](clean-room.md)). The results page's one command
reproduces its table from the published package in 18 s. Found too late: the
README inside 0.9.1 says 0.9.1 is unpublished, and its page's screenshot and
13 links do not work; the first is now pinned by a test, the second is
parked. Not proven: a real assistant, or a person's ten minutes.

## 2026-11-12 — milestone 24, items 1–3: the clean-room run and what it fixed (about ₹1)

The published package, an empty folder, an empty home: **about 2 minutes of
machine time** to a right, sourced answer ([`clean-room.md`](clean-room.md)).
Three stumbles fixed with tests: the published `sextant-eval` crashes without
its data; the first question waited 20 s on a silent download; the quickstart
now checks Python and gives a known path. The README has a real screenshot
(one paid question, ₹0.16). **Up to ₹0.75 was spent by mistake**: a test
ingest from the checkout found the key and wrote three overviews. Not
proven: a real assistant, a person's ten minutes, or the release.

## 2026-11-12 — milestone 24, item 3 (first half): the README opens with a quickstart (₹0)

The README went from **685 lines to 171**: four steps (install, add, plug in,
ask), then the tools, a results table that is generated rather than typed,
and an honest status. The long sections moved unchanged to `docs/`. An offline
rehearsal from a locally built package passed — three documents in, the right
passage back over the protocol with file and page. Stumbles it found and the
new text removes: an old Python fails confusingly, the config needs a full
path, the model download is 180 MB not 120. Not proven: the public package,
a real assistant, or any timing — and the screenshot is still missing.

## 2026-11-12 — milestone 25, item 1: the results on one generated page (₹0)

[`docs/RESULTS.md`](../docs/RESULTS.md) answers "how good, how do you know,
what did you reject" on one page: **93% right-passage-first** against 87% for
plain search, nine rejected ideas with one figure each, about ₹0.13 a
question. Nothing on it is typed — 18 tests fail if it and the measurement
files disagree. Found on the way: the published 0.9.0 ships `sextant-eval`
without the documents it grades; fixed in the tree and run from a built
package. Does not prove a stranger can reproduce it — that is the clean room.

## 2026-11-12 — milestone 23, items 2–4: the records made readable (₹0)

`NEXT.md` went from **215 lines (79 KB) to 48**: the queue only, with the
finished rows for milestones 17–22 moved unedited to `archive/`. Both front
pages were re-read against the files: the README's search table was two
baselines old (the full pipeline is 0.927 first-hit, not 0.909) and its
roadmap still called go-live "parked". Claude's saved note went from 2,114
lines to 73. Full check green: 912 + 72 tests. Does not prove a reader finds
the state in a minute — that is the owner's call on milestone 23's rule.

## 2026-11-12 — the plan rewritten, and the rules cut to one page (₹0)

The owner asked where the project stands and for a plan that keeps direction.
The build goal is complete; the unproven promise is that a stranger can use
the published server. [`PLAN.md`](PLAN.md) is the new direction — four
milestones, 14 items — approved the same day. Milestone 23 item 1 shipped:
`CLAUDE.md` went from **1,068 lines to 130**, rules only, and every story
moved unedited to [`LESSONS.md`](LESSONS.md). Does not prove the shorter file
keeps sessions on track; the next few sessions will show that.

## 2026-11-11 — the delete button on somebody else's corpus (₹0)

**The question the 11-05 entry filed rather than answered: should a browser
with no storage be `shared`?** No. It is closed, and the reason it was worth
asking is that both halves were written on purpose and the second one changed
what the first one cost.

`storage.clientId()` returned `null` when `localStorage` threw — private
mode, quota, a locked-down profile — and said so in a docstring with a
reason: a fresh id per page load would make every re-upload a duplicate
document, so falling back to the server's own default was "the right
failure". `sent()` then omitted `X-Sextant-Client` and the request was
answered as `shared`. That was a defensible trade while `shared` meant one
thing: a namespace keeping two anonymous people's uploads apart.

Milestone 22 gave it a second meaning. `GET /documents` answers `yours` with
`identity.writable_by`, and `writable_by` gives `shared` the whole
unnamespaced corpus — deliberately, because that is how `sextant-ingest`,
curl and the eval harness seed a box. **So a browser that could not write its
own name down was told the operator's entire ingested corpus was its own, and
`corpus-card.tsx` drew a remove control on every row of it.** Measured
against the real local store, 22 documents of it: unnamed, 22 of 22 come back
`yours: true`; the delete of one of them is authorised and answers 200 with a
chunk count. Not reachable behind the gate, where Caddy names every caller
and the client id is never consulted — reachable on any box run without the
gate, which is every development box, including this one.

**The fix is on the browser's side of the seam, and that was the decision.**
Narrowing `writable_by` would stop a box being seeded in order to close a
hole no HTTP client without a delete button can fall into, and it would make
`yours` disagree with what the DELETE will actually do — which is the one
thing that route's own docstring forbids. So `clientId()` cannot return
nothing any more: storage-less browsers land in `NO_STORAGE_OWNER`, a
constant rather than a random id, which keeps the replace-on-re-upload
behaviour the null was protecting and gives up only the thing nobody wanted.
Two storage-less browsers now share one namespace — the pre-0.8.2 collision,
confined to callers that have no way to be told apart, and no longer reaching
anybody else's documents. `sent()` sends the name unconditionally.

Checked end to end in a real browser against the real server, not only in
tests: with `localStorage` throwing on access, the request carries
`X-Sextant-Client: no-storage` and **0 of 22 documents come back `yours`**.
Pinned on both sides — `storage.test.ts` and `api.test.ts` for the browser,
and `TestNoBrowserFallsIntoTheSharedNamespace` across the language boundary,
which fails if either side is renamed to match the other. 912 python tests,
72 frontend.

**The shape worth keeping.** The `null` was not an oversight; it was a
documented choice, correct when written, and nothing in the repository
re-read it when the meaning of the name it fell back to changed underneath.
**A fallback is only as safe as what it falls back to, and that is not a
property of the fallback.** The same sentence as 11-05's, one layer out:
there the claim that aged was about who a fix saved, here it is about what a
default costs.

## 2026-11-05 — the defect that was smaller than its write-up (₹0)

**A correction, and the thing being corrected is yesterday's own record.**
The 2026-11-04 escaping entry below says an upload's id carries the stem
of the file a person dropped on the box, "unsanitised, and correctly so,
because it is their filename" — and the whole account of the defect rests
on it: `budget#2.txt` stored as `upload:<them>:budget#2`, a `#` that ends
the path, a delete that removes `budget.txt` and reports success.

The premise is false and it took thirty lines of `uploads.py` to say so.
`safe_name` is an allow-list — `A-Za-z0-9._ -` — applied before the id is
built, and `safe_owner` applies the same regex to the other half. So
`budget#2.txt` has always been stored as `upload:<them>:budget_2`.
**Every character in that write-up except the space is replaced by `_`
before an id exists, so no uploaded document has ever been reachable by
the defect, and the sentence about "every filename the people who built
it happened to type" was describing the protection it claimed was
missing.**

What is actually reachable is narrower and still worth the fix: an id the
store was *told* rather than given — `/ingest`, `kb_ingest`,
`sextant-ingest` on the box, none of which sanitise — that the caller may
write to. A browser with no `localStorage` sends no client name, the
server answers it as the anonymous `shared` owner, and `shared` owns the
shared corpus, so on a box with no gate every stated id in it comes back
`yours`. On the deployed box the gate names every caller and the only
`yours` ids are uploads, which cannot carry the characters. Hardening
there; a live defect only on a dev box whose operator ingested a `#`.

The escaping stays — an id is one segment's worth of data and the route
accepts whatever the store holds. What changed is the record, plus six
parametrised cases in `tests/test_uploads.py` pinning that no URL
punctuation reaches an upload id, so the claim cannot drift back, and the
docstring in `api.test.ts`, which was teaching the wrong story to whoever
reads it next. 905 python tests, 70 frontend.

**And it voids the queued follow-up.** Giving `deploy/trip.sh`'s probe a
`#` would have proved nothing for ₹2: the probe goes in through
`/upload`, the `#` becomes `_`, the deleted id is the same safe shape as
today's — and `probe_ids` matches the unsanitised stem, so the trip would
have failed its own cleanup and reported a probe left behind on a box it
had just cleaned. The lesson is the cheap half of yesterday's expensive
one: **a defect's blast radius is a claim like any other.** The fix was
checked three ways; the sentence saying who it saved was checked none.

## 2026-11-04 — the delete, proved through the gate (milestone 22 item 2, ₹2)

**Milestone 22 ships.** The second trip ran 11 minutes for about ₹2 and
asked the rows the first one never reached: through the public name, with
Caddy in the path, as the two real gate users, removing your own document
answered 200 with a chunk count, the store read back 80 chunks smaller,
and the listing no longer carried it. Removing the other user's document
was 403 and theirs was untouched. A missing id was 404. Both probes were
removed and the box parked itself — `TERMINATED`, no reserved address, no
DNS record.

What cost the first ₹2 is what the second one spent its first second on:
`/documents` and `/documents/<id>` now reach the app instead of answering
`index.html`, and the entire delete sequence followed from that one
Caddyfile line. The route a comment had been asking somebody to maintain
is now computed from `main.py` and checked here for nothing.

Two limits worth writing down. Clause 2 asked that the other user's
document still answer a search; what the trip asserts is that their
listing is unchanged and the id is still in the store read back directly
— the same claim about the data, a weaker one about retrieval. And the
trip's probe filename is `sextant-trip-probe`, which needs no escaping,
so the URL-escaping fix found earlier the same day rode along unproven:
it stands on 12 frontend and 4 server tests on this laptop, with no proxy
in front of them, which is the kind of claim this milestone exists to
distrust. ~~Giving the probe a `#` is the next trip's job~~ — see the
2026-11-05 entry above: that trip cannot exist, because the probe arrives
through `/upload` and the server sanitises the `#` away before the id is
written.

## 2026-11-04 — the character that ended the path (milestone 22 item 1, ₹0)

Item 1's delete met every clause of its own rule against a real store
and the real browser. Every id in that evidence was a stem nobody has to
escape: `notes`, `gone`, `handbook`. ~~The half of an id a person
actually controls is `Path(name).stem` of the file they dropped on the
box~~ — **false, corrected 2026-11-05 above: `safe_name` sanitises the
stem and `safe_owner` the owner, so this entry's `#` can only reach an id
that was stated through `/ingest` or the CLI.** The shape of an id was
never varied in item 1's evidence, which is the part that still holds.

`lib/api.ts` sent the id with `encodeURI`, which escapes a URL you are
*composing* and therefore leaves `#` and `?` alone — in that URL they are
punctuation; in an id they are data, and both end a path. So
a stored `upload:<them>:budget#2` asked the server to remove
`upload:<them>:budget`. If there is no such id that is a 404 about a
document plainly on the screen. **If `upload:<them>:budget` is also in
the store, it is a 200 with a chunk count and the wrong document gone** —
authorised, because both ids are theirs, which is exactly what the write
guard exists to permit. The one action in this client that cannot be
undone, reporting success for a file nobody named.

Measured rather than reasoned about, and that changed the answer twice: a
space, `&` and `+` cross a path untouched, and a lone `%` is *repaired*
to `%25` by the URL parser `fetch` runs before sending. Two characters,
not five. On the server side `TestClient` unquotes the path twice where
uvicorn unquotes once, so the `%` row read as broken in the harness and
correct against a real server — pinned as a test, so nobody double-
encodes the client to satisfy the harness.

One line to fix (escape per segment, so `/` stays the separator the
`{document_id:path}` route needs). Three checks: the browser's behaviour
in `frontend/src/lib/api.test.ts`, which is **the first test `lib/api.ts`
has ever had** in the one file every request goes through; the server's
acceptance of the escaped form; and a drift guard that fails if
`encodeURI` returns to any shipped frontend file. Replaying the one line
fails three vitest tests and two python tests.

Milestone 21 item 25's shape — *a warning may not be responsive* — asked
of a value instead of an element: the affordance worked for every
filename the people who built it happened to type. 899 python tests and
70 frontend tests. CI was red on the first push and green on the next:
the new test file tripped the frontend linter, which is the one gate
command this laptop cannot run, so a brand-new frontend file is the one
change whose result is unknown until CI answers. This advances no clause of item 2's rule; it fixes a
defect item 1 shipped.

## 2026-11-04 — the other three copies of that list (milestone 22 item 2, ₹0)

Pinning the Caddyfile against `main.py` closed the pair that had just
failed, and did not ask how many other hand-written descriptions of
those paths exist. Four. Only the one that had cost ₹2 was checked.

The browser builds its own URLs in `frontend/src/lib/api.ts`, and that
copy was unchecked for the reason the header one seam over was: the far
end is TypeScript, so no python test reads it and `tsc -b` has never
heard of the server. The failure would be indistinguishable from the one
that just happened — **a path that is not routed and a path that does
not exist both answer `index.html` with a 200 behind the gate**, which
the browser parses as "you have no documents".

The third copy is the one worth having. `deploy/trip.sh` steps 6 and 7
are the only checks that go through `PUBLIC_URL` rather than `docker
exec`, which is exactly why they are the only ones that *can* see an
unrouted path — and why they see it twelve minutes and ₹2 into a trip.
Every path they ask for is readable on this laptop for nothing. That is
`gate-slots.sh`'s rule, applied to routing instead of to hashes.

`TestEveryPathTheBrowserCallsIsServed` and
`TestEveryPathTheTripProbesIsProxied`, both anti-vacuity guarded.
Verified by replaying the real defect: deleting `/documents` from the
Caddyfile fails **four tests** in under a second, from three independent
directions; planting a frontend call to a route that does not exist
fails two. 892 python tests, up from 886. This advances no clause of the
pre-registered rule. It lowers the chance the next ₹2 is spent finding a
fifth copy of one mistake.

## 2026-11-04 — the trip that found the route nobody routed (milestone 22 item 2, ₹2)

The trip went to prove the delete through the gate and proved something
else instead. 0.9.1 deployed, the gate answered all six of step 6
correctly, and step 7's eight isolation rows all held. Then the new
delete proof stopped before it asked anything: `/documents` named no
owned probe for either user, so nothing was removed and clauses 1–3 of
the pre-registered rule are unmet. The item does not ship.

The cause was the proxy, not the delete. `deploy/Caddyfile` routes a
hand-written list of paths to the app and sends everything else to the
static UI; 0.9.1 added `/documents` and `/documents/<id>` and did not add
them to the list, so behind the gate both answered with `index.html`.
The python suite was green, `test_scope.py` pinned the route, and the
browser worked against the local API — none of which has a proxy in
front of it. So **item 1's delete affordance was broken for every user
of the only deployment that has users**, and only a real box could say
so. The frontend linter on item 1's first push was this same lesson at
its smallest; this is it at the size that counts.

Fixed by routing both paths and by `TestEveryAppRouteIsProxied`, which
computes main.py's routes and fails until Caddy routes each one — the
Caddyfile's comment asking for exactly that was not a check. 886 python
tests, up from 883. The trip's own cleanup held throughout: both probes
removed, the DNS record released before the address, box `TERMINATED`
with no reserved address, 12 minutes, ~₹2. The delete through the gate
is still unproven and needs one more trip.

## 2026-11-03 — the way back out (milestone 22 item 1, ₹0)

A person can take their own document out of the corpus. Until today they
could put one in and not remove it: `sextant-forget` runs on the box and
re-uploading replaces rather than removes, so undoing an upload meant
asking the operator to start a parked VM.

The authorisation is the one that already existed. `identity.writable_by`
answers "may this caller replace this id?", and replacing a document is
deleting it first — so a delete needed no new rule, only an honest name
for the power `/ingest` has had since 0.8.5. A caller may remove ids
beginning `upload:<their own name>:`, an authenticated caller cannot
touch the unnamespaced shared corpus, and the refusal happens before the
store is asked to do anything.

Two decisions behind it are worth more than the feature.

**The delete had to reach the process that owns the store, and that
process is published.** Chroma is single-writer and the API holds no
`KnowledgeBase`, so the removal happens in the MCP subprocess — which
means `kb_forget` is an MCP tool, and `sextant-kb` is on PyPI. An
unconditional tool there hands every client that mounts this server the
ability to delete a corpus: somebody's Claude Desktop, deleting their own
notes because they asked a question about them. `remove_document`'s own
docstring is the rule — *"search my notes" must not carry "delete my
notes" with it* — and `READABLE_TOOLS` only protects this project's
model. So the tool is registered only when the launcher sets
`SEXTANT_REMOVAL_TOOL`, the same handshake the environment seal already
uses. The capability and the authorisation now sit in different
processes: the child deletes and has no notion of an owner, the parent
knows the owner and holds no store. Pinned by launching an interpreter
and reading the registered tool list both ways, because a conditional is
wrong at exactly the moment nobody is reading the file.

**Classifying a tool as a write was only half a decision.**
`ScopedHost._guard` is the single place that refuses a write it should
not perform, and it read `arguments["documents"]` — so `kb_forget`, whose
id arrives as `document_id`, would have walked straight past it. Not
denied, not noticed: the loop finds no `documents` key and falls off the
end. That is `trim()`'s 0.8.5 lesson one module over — **deny by default
only denies the shapes it recognises** — and the fix is a declared reader
per write tool, with a write tool that has none refused the way an
unclassified tool is. Planted and watched fail.

One thing the plan did not have, found by building it: **there was no way
to list the documents you have.** `/stats` reports counts and nothing
reported which documents, because nothing had needed to. A delete route
alone would have been an endpoint only curl could use. `GET /documents`
is the same scoped walk `/stats` already does, and each entry carries
`yours` — `writable_by`, answered on the server. The browser knows the
client id it generated; behind the gate the owner is the name Caddy
vouched for, so a UI testing the id's prefix would be right on this
laptop and wrong on the only deployment with more than one person in it.
The thing that will refuse the delete is the thing that says whether to
offer it.

A missing document is a 404, not a 200 with `success: false` — the shape
`/upload` is already written down for. `remove_document` reports `found`
so that decision is read off a field rather than matched out of a
sentence the file is free to reword.

Found while bumping to 0.9.1: **a stale `sextant_kb.egg-info` in the
checkout shadows the installed distribution's metadata**, so
`sextant.__version__` — which is what an MCP client displays for this
server and what `/docs` prints — answered 0.9.0 from build residue after
the version had changed. The third instance of a number with two homes,
and the first where the second home is a directory nobody edits. Deleted;
it regenerates from a build and is gitignored.

Not deployed: this rides the next trip. 881 python tests, up from 851; 58
frontend tests, up from 52. CI went red on the first push and not on any
of them: the frontend linter is the one gate command this machine cannot
run (npm will not install oxlint's binding here), and the new mount-time
listing needed the same post-await suppression `useCorpus` already
carries. Fixed on the next commit — the local gate passing remains a
different claim.

## 2026-11-03 — identity, proved from outside the box (≈₹2)

Milestone 21 closes — 37 items, all 37 shipped — on the trip it was
waiting for. One
non-interactive command, no pause, about twenty minutes of VM time, and
the box parked itself through its own `EXIT` trap.

Two steps ran against a live box for the first time since they were
written on 2026-10-06. **Step 6, the gate:** no credentials 401, wrong
password 401, a real user 200, a forged `X-Sextant-Proxy-Auth`
overwritten 200 — the row that matters, because `header_up` is a *set*
and a 403 there would mean Caddy appended and the header is worthless —
a self-named caller 401, a second user 200. **Step 7, isolation:** two
gated users uploaded a file of the *same name* through the public URL,
each saw their own and not the other's, each survived the other's write,
and the store ended with two probe documents under two distinct owners.
The forged-name check ran between the two uploads, where it can still
fail.

That is the pre-registered rule for the milestone's one paid item, met
in full. Everything 0.8.2 through 0.9.0 built — namespaced uploads, a
trusted proxy-set name, scoped tool results, an allow-list on writes, a
per-owner rate bucket and spend share — had until today been true in
tests only.

Three things made the trip possible that were not possible a week ago:
`deploy/set-secrets.sh` (item 37) put the secrets in over **stdin** and
hashed them **on the box**, so the hand-edit that ate slot 2's `$` signs
on 2026-10-31 had no part in it; `deploy/gate-slots.sh` (item 36) read
the result back as real bcrypt *before* the ten-minute build; and step
1b pointed `agenticrag.hulage.in` at the box and released it again on
the park, so the one check that needs the public name no longer needs a
human editing DNS inside the window.

**Milestone 19 item 4 closes with it.** The `GEMINI_API_KEY` exposed in
a screenshot on 2026-09-23 is replaced everywhere it was. Open 41 days,
and the reason was structural: installing a key meant a hand-edit, a
hand-edit meant the box up, and a box up while waiting for a human is
the ₹703 failure this project is named after in its own rules.

One artifact is recorded as unexplained rather than explained away: four
compose warnings naming fragments of generated secret strings as unset
variables. Nothing downstream moved.

## 2026-10-24 — what the split emptied: the image and the links (₹0)

Preflight for the deploy trip, before the meter started. The trip rebuilds
the image, and 0.9.0 had changed both halves of what that build reads.

| Defect | Where it would have landed | Why nothing saw it |
| --- | --- | --- |
| `pip install -e .` in the `Dockerfile` after `fastapi`, `uvicorn` and `google-genai` became extras — the production image is built **without the web framework its own `CMD` launches** | the container exits at start, `uvicorn: not found`; the box down after a ₹2 trip | the gate installs `dev`, which pulls `app`. An image is only wrong on the machine that builds one, and nothing here had built one |
| 13 broken relative markdown links: `README.md` → `eval/README.md`, `planning/README.md` → `../eval/README.md`, and every `../learning/…` inside `sextant/eval/README.md`, one level too shallow once the file sat a level deeper | every reader who clicks one, on a public repository | a link is not Python: nothing imports it, nothing type-checks it |
| `deploy/README.md`'s re-ingest command still said `sextant-ingest eval/corpus` | the runbook command fails on the box, mid-trip | the same shape as `start_all_services.sh`: a path inside a shell string |

The image defect is the sharper one, and it is the cost of the split
rather than a slip beside it: moving a dependency into an extra is a
change to **every** installer, and the container is an installer nobody
runs locally. `TestTheImageInstallsWhatItRuns` now resolves the extras
the `Dockerfile` actually asks for — self-references included — against
the import closure of what the `CMD` launches, and reads the command
rather than the comment above it, which says `pip install -e .` too.
Three plants: bare `.` fails both tests, `.[gen]` fails the one about
starting, and a lie in the comment alone fails neither.

Also verified at ₹0, since the rename changed the build: the Dockerfile's
stub-tree-then-`COPY` trick still resolves. Simulated locally with
`--no-deps` — all **38** modules importable from outside the app
directory, because the editable finder maps one top level to a directory
instead of four packages to four. And `dist/` and `*.egg-info` are now
out of both the image context and the shipped tree.

23 packaging tests (20 → 23), 829 Python tests. The wheel is unchanged:
none of this is inside it, so `sextant-kb` is still 0.9.0.

## 2026-10-24 — the name every install lands in (0.9.0, ₹0)

The first piece of this project meant for somebody else. The knowledge
base is a real MCP server and works in any MCP client, so it is published
on its own as `sextant-kb` — install it, point Claude Desktop at the
console script, done, with no checkout and no agent server.

Packaging it turned out to be a correctness job, not a metadata job.
**`tools`, `eval` and `mcp_server` — the three top-level import packages
this project had — are all already distributions on PyPI.** A release as
it stood would have dropped three squatted generic names into every
installer's `site-packages`, where they collide with whatever else claims
them. A name that is fine inside a checkout is not fine inside everybody
else's. One top level now, `sextant`, with `vector_db`, `mcp_server` and
`eval` beneath it; the distribution is `sextant-kb` because `sextant` is
taken.

**The move broke two of four copies of one fact and the suite found it.**
Four modules answered "where is the repository root?" with their own
`parents[N]`. One level deeper, `settings.py` and `vector_search.py` were
still right and `observability.py` and `mcp_host.py` were not — and
`observability.py`'s own docstring says two defaults for one location "is
exactly the kind of drift this repository keeps paying for". It was one of
the two. `settings.repo_root()` is the only thing that knows the shape
now, and a test fails on a second `parents[`.

**Then a wheel was built and launched, which nothing here had ever done.**
An editable install resolves a directory on disk, so it is green on
exactly the three things a wheel decides, and all three were wrong:

| What | Was | Found by |
| --- | --- | --- |
| `[tool.setuptools] packages` | a hand-written list of four that omitted the ANN subpackage — every wheel it would have built was missing the index implementations | inspecting the built wheel |
| `MCPServer(version=)` | the literal `"0.4.0"`, five releases stale — the version an MCP client *displays* for this server | launching the wheel and reading the handshake |
| `FastAPI(version=)` | the literal `"0.3.0"`, six releases stale — served in the OpenAPI schema at `/docs` | the test written for the one above |

Both versions come from `sextant.__version__` now, which reads the
installed distribution, and the package list is found rather than
written. **A number with two homes falls behind in the one nobody reads.**

A wheel also has no repository around it, and three things turned on
that: `.env` is not read, the subprocess gets no `cwd`, and the collection
defaulted to a path beside the source — which for an installed package is
`site-packages`, so a person's corpus would have been deleted by the next
`pip uninstall`. It goes to the platform's user-data directory instead.

The base install is a knowledge base and nothing else: `fastapi`,
`uvicorn` and `google-genai` are extras, so mounting this in Claude
Desktop does not install a web framework that is never started.
`summaries.py` already imported the model client inside the function that
needs it, and a test now pins that it stays there — move it to the top and
the base install stops starting, with no other symptom, on a machine that
is not this one.

Measured, from the built wheel installed outside the repository: one
top-level entry `sextant`, 44 files, ANN present, seven base requirements
and no web framework; `sextant-kb` launched over real stdio answers the
handshake as `knowledge-base 0.9.0` and lists six tools. 17 new tests,
four defects planted back, each failing only its own.

**Published by the owner, 2026-10-24**:
[pypi.org/project/sextant-kb/0.9.0](https://pypi.org/project/sextant-kb/0.9.0/).
A PyPI release is irreversible — a version number cannot be re-used even
after a delete — and it needs a token the agent must never hold, so the
upload was the owner's command and stayed it. The index agrees with what
was built here: 7 base dependencies, four extras (`gen`, `app`, `bench`,
`dev`), MIT, `>=3.11`, and both files at the byte sizes `twine check`
passed. The TestPyPI dry run was skipped after a 403 — that token was
still a `REPLACE_WITH_` placeholder, and TestPyPI is a separate site with
separate accounts — which cost nothing, because what it would have shown
is what a non-editable install of this same wheel outside the repository
had already shown.

## 2026-10-24 — the key that crossed anyway (₹0)

Item 30's bill, eight hours later. MCP's stdio client does not hand a
child its parent's environment: it builds `get_default_environment() |
params.env`, six names on POSIX. So `mcp_host._FORWARDED_ENV` is the
whole of what the knowledge-base subprocess knows about the box, and
`_NOT_FORWARDED` is four refusals written so that *an entry is a claim
somebody can check*. One reads: `GEMINI_API_KEY` — "a key that does not
cross cannot leak from here."

Putting `load_dotenv` in `tools/settings.py` made that false. The child
imports `tools.vector_db.server`, which reaches `tools.settings` through
`vector_search`, so from a checkout it read the repository's `.env`
itself. Measured, launching the child exactly as `kb_server()` specifies:
at `exec`, five names and no key; after the first import, the key. The
parent withheld it and the child fetched it.

Nine tests guard that seam and none of them could see it. They compare
sets of names scraped out of source files — forwarded, read, set,
exempt — and every one passed throughout. Item 18's finding a layer in:
a seam is pinned on the side you can read, which is the side that is not
the problem.

`SEXTANT_ENV_SEALED` now. A sealed process takes the environment it was
given and reads no file; the check happens before the load and straight
off `os.environ`, so a `.env` cannot unseal itself. `kb_server()` sets
it, and `env=forwarded or None` is gone — the empty forwarding set is the
common case and the seal has to survive it.

Three existing tests went red and were right to: they assert the whole
dictionary `kb_server()` returns, and one was named after the behaviour
this removes — `test_no_override_means_no_forced_environment`, from
when an empty forwarding set meant an empty environment. That empty
case is the common one, which is exactly where the seal would have been
dropped. The fourth test in that class starts a real subprocess and
reads the store back; it stayed green, because forwarding is read from
the parent and the parent is the process that loads `.env`.

Seven new tests, and they launch interpreters. The mechanism is proved on
a copied `settings.py` in a temp tree with an invented name in its own
`.env`, because CI has none and the machine with none is the one that
must still run the check; a scan requires every `StdioServerParameters(`
in the repository to seal its child; one end-to-end runs the real
`kb_server()` against this machine's real file, reading **names only**,
skipped where there is no `.env`. Three defects planted back.

The container was never affected — the image does not copy `.env` and
compose injects `env_file` as real variables, so `/app/.env` does not
exist. Local only, like items 28 and 30, except the unwatched path here
is where the agent is mounted in a desktop client. Also corrected:
`server.py` said it exposes three MCP tools; there are six.

## 2026-10-24 — the knob that was set and never read (₹0)

`mcp_server/main.py` imported twenty modules and then called
`load_dotenv()` on line 55. Python runs the imports first, so every
module-level constant in the import graph had already been evaluated
against an environment the file had not reached: `agent.MODEL`,
`observability.DAILY_BUDGET_USD`, `RATE_LIMIT_REQUESTS`, `RATE_WINDOW`,
`DAILY_BUDGET_SHARE`, and `configure_logging`'s `LOG_FORMAT`.

Measured, not reasoned about. With `SEXTANT_DAILY_BUDGET_USD=0.60` in
`.env`, importing the app left `os.environ` holding `0.60` and
`DAILY_BUDGET_USD` holding `0.0` — which `DailyBudget`'s own docstring
calls *disabled*. A daily spend ceiling set on a prepaid key, and not in
force. `CLAUDE.md` states the cap is set; it was set and not read.

Local only. The box takes those names from compose's `env_file`, so they
are real environment variables before Python starts — item 28's pypdf
shape, where the route that is wrong is the one nobody watches because the
watched one happens to go a different way.

The second casualty was `sextant-judge`, which loads no `.env` at all. Run
from a checkout it prints `GEMINI_API_KEY is not set` and exits 1, against
a key in the file every other entry point reads it from. It is this
project's only measurement of faithfulness — *"the failure this project
most needs to catch"*, by its own docstring — and it had never been able
to start. Confirmed by running it, which costs nothing because it exits
before it connects. Item 21 one directory over. Nothing in the record was
wrong: the published faithfulness numbers came from `sextant-eval-agent
--judge`, which does load `.env`.

The load lives in `tools/settings.py` now, at import, and the three
scattered copies (`main.py`, `ingest_cli.py`, `agent_harness.py`) are
gone. A module cannot call `settings.getenv` without importing `settings`,
so there is no longer an order in which a setting can be read before the
file that sets it — fixed by construction rather than by remembering.
`load_dotenv` never overrides, so compose, CI and a shell export all still
win, and a test asserts that.

Two more clauses in the harness that unblocked. The judge now passes
`web_search=False` explicitly rather than inheriting
`web_search_default()`: the unanswerable split exists to ask whether the
system *declines*, and a model allowed to search answers those questions
well, so `correct_abstention` would have been measuring Google's coverage.
Loading `.env` is what made that live. And `truncated` and `cost_usd`,
which the loop reports on `done` and this harness discarded, now reach the
record, the per-question line (`cut` before the grade) and the summary — a
cut-off answer graded without the marker charges the token cap to the
model's judgement.

`tests/test_judge.py`, ten tests. The ordering is proved on a **copy** of
`settings.py` in a temp tree with its own `.env`, because the real one is
gitignored and the machine that most needs the test is CI, which has none.
Scans hold the arrangement: `load_dotenv` in one file, no module-level
environment **read** outside `settings.py` — reads only, because
`faiss_ref.py` must *write* `KMP_DUPLICATE_LIB_OK` before `import faiss`,
and an exemption by filename is a hole shaped like whatever is behind it.
All four defects planted back, each failing its own test.

799 Python tests, 52 frontend tests. Cost ₹0.

## 2026-10-24 — the check that measured the machine (₹0)

Item 28's branch went red on CI in a test neither of its commits touches:
`loop was starved: 16 ticks in 0.469s`. A re-run failed too, so "flaky" was
not it. Five workflow runs over trimmed branches established what was true:

| tree | result |
| --- | --- |
| full branch | **fail** ×3 |
| `main`, untouched | pass |
| `main` + the hardened check only | pass |
| `main` + item 28's **source** only | pass |
| full branch minus three new `test_knowledge_base.py` tests | pass |

Item 28's shipped code is innocent — proven by experiment, not argued. The
test flips when three unrelated tests are added to the same file *below*
it, and **the mechanism by which later tests affect an earlier one is not
understood**. It is recorded as not understood rather than guessed at.

Three wrong assertions preceded the right one. The original,
`ticks > (elapsed / 0.01) * 0.5`, compares against the count a 10ms
heartbeat reaches *if `asyncio.sleep(0.01)` sleeps exactly 10ms* — measured
idle, the real ratio is 0.84, so the whole headroom went to machine speed.
Measuring an idle baseline on the same machine was better and produced the
number that mattered: CI reported **31.9 ticks/s busy against 98.0 idle**,
so the runner was at nominal speed and the loop really was down to a third.

Which is when the actual error became visible: a loop ticking every 31ms
answers `/health` perfectly well. Throughput was never the property. The
regression in the test's own comment is *"ticked zero times during half a
second"* — one stall spanning the entire search.

So `_tick_gaps()` returns the gaps between ticks and the assertion is on the
longest one as a fraction of the work: `longest < elapsed * 0.25`.
Scale-free, so core count, runner speed and whatever else the suite is doing
drop out — the one thing none of the three previous versions managed. The
regression gives a ratio near 1.0 and fails by the whole margin.
`test_the_starvation_check_can_fail` blocks the loop on purpose and asserts
the assertion trips; it is the only `ASYNC251` waiver in the repository.

## 2026-10-24 — the page that went missing quietly (₹0)

Back to the Python side, and to the worst thing a retrieval system can do:
be missing something and not know it is.

`mcp_server/uploads.py` already states the principle, in the docstring of
the function that breaks it — a file that parses to nothing *"should be
reported rather than stored as an empty document that silently matches
nothing"*. That is enforced at 100% loss and nowhere else. At 1–99% it was
this, in `loaders.py`:

```python
except Exception as e:
    # One malformed page should not lose the other ninety-nine.
    logger.warning("Page %d of %s could not be extracted: %s", ...)
    pages.append("")
```

The comment is right and the behaviour stays. What followed it was not: the
empty string reaches `_load_pdf`, which does `if not text: continue`, so a
page that **failed** and a page that is **blank** become the same value — no
locator, no text, no record. The document is stored and the person is told
`Indexed 1 file — 240 chunks`.

Three pages of a hundred are not in the corpus. Every later search misses
them, the agent answers *"the corpus does not mention that"* about something
in the PDF that was uploaded, and nothing in `/upload`, `sextant-ingest`,
`/stats` or the answer itself could say why. The only trace was a
`logger.warning` going to a Docker log on a box nobody reads — item 25's
`durable` one layer down and with worse consequences, because a wrong spend
figure is at least read.

`LoadedDocument.unreadable_pages` now carries the page numbers, filled by
both backends — MuPDF and the pypdf fallback, the second of which runs only
where the MuPDF wheel is missing, which is exactly where a defect goes
unnoticed. `_add_documents_sync` carries it across the dict boundary
`/upload` crosses, so `_store` is the single place that decides whether
anything went missing and the single place that words it:

```
Stored 1 document(s) as 240 chunk(s). 2 pages could not be read and are not
in the corpus: paper.pdf p. 7, 41.
```

`unreadable_line()` owns that sentence — `rule_verdict` and `billing_line`
again — and returns the empty string when there is nothing to say, so every
caller appends it unconditionally. `sextant-ingest` prints it under the `ok`
line; `/upload` does not build it, the message arrives carrying it.

Left alone on purpose: the fact is reported, not stored. Putting it in chunk
metadata would let a citation say "from a document with two pages missing",
which is better and is a schema migration with a decision behind it.

18 new tests. 5 of the 7 behavioural ones fail against the original; the
other 2 are clean-run guards that must pass both ways, and 11 cover the new
loader surface.

## 2026-10-24 — the warning that hides on a phone (₹0)

This one began as a correction. Items 25 and 26 both wrote down that the
`VITE_MOCK=1` build had "no mark on screen saying so", and both wrote it
without opening the file. There is a badge. Going to look at it is what found
the actual defect, which is narrower and worse:

```tsx
{MOCK && <Badge className="ml-1 hidden ... sm:inline-flex">mock</Badge>}
```

**`hidden sm:inline-flex` is absent below 640px.** A phone on a mock build
gets the invented answers, the invented spend against the daily cap, the
invented recall curves and a toast saying a document was indexed — with no
mark at all, on the screen with the least room to work it out from context.
`frontend/.env.development` states the principle in its own comment: *a UI
that silently shows invented answers is worse than one that says the server
is unreachable* — and the element implementing that principle was the one
thing the layout gave up for width. A survey of every breakpoint-hidden
element outside `components/ui/` turned up exactly three: the word
"Commands" beside its icon, the `⌘K` hint, and this. Two conveniences and
the only warning in the app.

It is `MockNotice` now — never breakpoint-hidden, warning-coloured rather
than muted, `shrink-0` so the conversation title truncates first. **And
`mock` is a label, not a warning**: a ten-pixel mono badge tells whoever
built this what it means and tells nobody else anything, so the sentence
itself is now reachable on hover and to a screen reader, from one
`MOCK_NOTICE` constant the mock branches share.

**The toast that said a document was stored.** Of everything mock mode
fabricates, `Indexed 2 files — 74 chunks` is the one a person *acts* on:
they believe the document is in the corpus and close the tab. It reads
`Mock: pretended to index 2 files. Nothing was stored.` now.

52 frontend tests, 3 of the new 5 failing against the original. The false
"unmarked" claim is corrected in the milestone, this log, the queue row and
memory — in place, with the correction visible, because a repository that
documents other people's unchecked claims should show its own.

## 2026-10-24 — the save that reports success (₹0)

Item 25 gave the frontend a test runner. The first thing to point it at was
the two files standing between a person's saved conversations and losing
them, neither of which had ever been executed.

**`saveAll` returned the full list after every write failed.** Storage full
or blocked, all three attempts throw, and the function hands back exactly
what it hands back on a clean save. `App` did `setSaved(saveAll(...))`, so
the sidebar showed thirty conversations as kept and the next page load had
none of them — `deploy.sh start` printing `>> up at <ip>` regardless, in the
one place where the thing being claimed is somebody's data. One rung up was
quieter and nearly as bad: a successful ten-item write dropped twenty threads
and said nothing. It returns `{ saved, failed, note }` now; `App` renders
`saved` rather than its own input, and the note sits in the sidebar beside
the list it is about rather than in a toast that is gone in four seconds.

**The fallback ladder did not shrink.** Everything, then the ten most recent,
then *everything again* without the quoted passages — so rung three can be
larger than rung two, and the cheapest combination, ten without passages, was
never attempted. A quota that only that would have fit lost the lot. Strictly
shrinking now, and a test measures the serialised length of every attempt and
asserts each is smaller than the last.

**Four headers pointed at files that are not there.** `api.ts` cited
`frontend/src/api/client.js` "in the main repo"; `export.ts`, `storage.ts`
and `store.ts` cited `export.js`, `storage.js`, `conversations.js` and
`usage.js` in "the current UI" — all deleted with the UI this one replaced,
and "the current UI" is now this code. The worst was `storage.ts`'s *"the two
must agree"*: an instruction to diff a data migration against a file nobody
can open, and the only assurance that migration had.

**So the migration got tested.** `storageKey()` carries saved conversations,
the spend ledger and the first-run flag across the rename, once per browser.
`clientId()` is the namespace that stopped two people behind one shared
password overwriting each other's uploads in 0.8.2 — its own docstring says a
fresh id per load would mean a duplicate document on every re-upload, and
nothing checked which happened. Both covered now, including the branch where
`localStorage` throws, which must not take the page down.

47 frontend tests, up from 22; 6 of the new `store` tests fail against the
original. `export.test.ts` exists because `export.ts`'s new header names it,
and a docstring that names its own test is a claim too.

## 2026-10-24 — the flag that reaches nobody (₹0)

Item 24 was the last Python entry point worth the question, so it went to the
tree nobody had asked it of: the frontend. 767 Python tests, **zero frontend
tests, no test runner at all.** Five things were wrong, and one of them is why
the others lasted.

**`/health` ships `budget.durable` and the UI never read it.** Item 15 added
that flag so "a figure nobody can date is not mistaken for the day's". It goes
false when the spend ledger cannot be read or written — a full disk, or
`/data/chroma` not writable by `APP_UID`, which is precisely the failure
`trip.sh` step 5 tells the operator to watch. The tally then restarts with the
process while Google's meter keeps counting. `SpendCard` printed that number
under **Daily cap**, appended `· resets 00:00 UTC`, and put `$1.5700 left`
beside it — three statements about the day, from a figure the server had
already said was not the day's. The headroom is the same number subtracted
from the cap, so it is an upper bound and nothing more; one `dayFigure()` now
returns the caption, the `at most ` that goes in front of the amount, and the
sentence explaining why, so the card cannot hedge one and not the other. Same
shape as item 24's `rule_verdict` and item 22's `billing_line`.

**The sidebar diagnosed one fault for two.** `App` collapsed the payload to a
tone and the footer printed `Degraded — no model key` for every `degraded`
box. The server reports `model_configured` and `mcp_connected` separately on
purpose; a box with a good key and a dead MCP subprocess was told its key was
missing, and `mcp_error` — the server's own words for the actual fault, in the
payload, declared in the type — was shown to nobody. `healthLine()` returns
tone, label and detail together and the footer renders what it is handed.

**And "Server unreachable" was printed about a server that answered.** Found
while reviewing the fix above: `checkHealth` returned `null` for a fetch that
threw *and* for a 4xx/5xx, so a box replying 503 sent the reader to the
network rather than to the server's own log. `HealthProbe` keeps the two
apart and the refused case names its status.

**The type said it mirrored the server.** `types.ts` opens *"Shapes the agent
server sends. Mirrors mcp_server/main.py"*, and omitted `durable`,
`resets_in_seconds` and `share`. That omission is the mechanism of the first
clause: TypeScript will not let a component read a field the interface does
not declare, so the honest flag was unreachable by construction.
`tests/test_frontend_contract.py` asks the live endpoint what it sends and the
file what it declares, with `timestamp` exempted by name in a comment.

**And nothing could have caught any of it.** Added vitest, jsdom and
`@testing-library/react`, a `test` script, a `Frontend test` step in CI, and
`npm test` in the gate. `TestCiRunsTheGateWithTheSameArguments` went red the
moment the gate changed and stayed red until CI was taught the command —
item 12 working exactly as it was built to.

22 frontend tests, 7 of them failing against the original; 3 Python contract
tests, 2 failing against the original. 770 Python tests in all. Left alone on
purpose: `VITE_MOCK=1` builds a UI that answers from fixtures — a build-flag
decision rather than a defect. (This sentence originally added "with nothing
on screen saying so", which was false: a `mock` badge was rendered. It was
`hidden sm:inline-flex`. Item 27, below.)

## 2026-10-23 — the verdict with no consequence (₹0)

Item 23 closed the last unchecked shell script, so the question moved to the
Python entry points. Seven modules define a `main()`; exactly one,
`eval/harness.py`, is ever invoked by a test. Of the other six, one decides an
architecture question: `eval/tenancy.py`, which settled milestone 20 item 2 —
one filtered collection, or one per owner — and is the harness you re-run when
the store changes and the answer might flip. Nothing had ever executed it.
Four of its claims were false.

**It printed `A is REJECTED` and exited 0.** `main()` computed the verdict,
printed it, and returned. That is item 14 — *the gate on retrieval quality
could not fail* — in the one eval harness item 14 did not reach. There was no
flag to add here: the verdict is the entire output of the command, computed on
every run. It decides the exit code now, and the decision and the sentence
come back from one function, so no caller recovers the decision by matching
`"ACCEPTED"` in prose the file is free to reword.

**`prog="sextant-eval-tenancy"` names a command that does not exist.** It is
not in `[project.scripts]` and never was, so every usage line and every
argparse error handed the operator a `command not found`. It is
`python -m eval.tenancy` now — what `learning/multi-corpus.md` always said —
and a test pins every `prog=` in the tree to a registered script or a real
module. Five others; this was the only wrong one.

**The docstring promised a temporary directory.** The subset collection is
written *into* the caller's store: `subset()` passes a collection name and no
directory, and the class resolves `CHROMA_DIR`, which `main()` set to
`--store` four lines earlier. A run killed partway leaves it behind in a store
the reader was told would not be touched. What made the claim read as true was
a `scratch = mkdtemp(...)` that nothing was ever written to — created and
removed empty on every run, with `shutil` and `tempfile` imported for it
alone. Both gone.

**Fourth clause, found by the test for the first.** The rule reads *within
0.02*; `gap <= RULE_TOLERANCE` rejected a result exactly at it, because
`0.9 - 0.88` is `0.020000000000000018`. The line printed
`gap +0.0200 (tolerance 0.02) -> A is REJECTED` — numbers and verdict
contradicting each other in one sentence. Rounded to the 4 places `pooled()`
already rounds its metrics to.

`sextant-judge` also always exits 0 and was deliberately left alone: it has no
pre-registered rule, and inventing thresholds for faithfulness and abstention
is a design decision, not a defect fix.

One harness fault in this item's own tests: the docstring scan passed on the
very docstring it was written to catch, because the claim was wrapped as
`temporary\ndirectory`. Normalised before matching — item 23's comment-scan
fault in the opposite direction.

11 new tests (`tests/test_tenancy_harness.py`), the first ever to execute this
module.

## 2026-10-23 — the script that starts nothing and says it did (₹0)

Item 22 left `deploy.sh` measured for every command but `logs`, so the
question that found the last three — *which claim has nothing ever checked?* —
pointed at the only shell script outside `deploy/`: `start_all_services.sh`,
which `README.md` presents as **the** way to run this project. Nothing had
ever executed it.

Run with both children failing on their first line, it printed four URLs,
"Ctrl+C to stop", and exited **0**, with the two real reasons scrolled above
the banner where they read as noise. That is `deploy.sh start` printing
`>> up at <ip>` regardless and `trip.sh` ending `agenticrag is RUNNING` with
exit 0 — in the script that is somebody's first contact with the project. It
waits on `/health` now, names which half failed, stops the other rather than
leaving it half-running, and exits 1.

Second clause: `--host 0.0.0.0`. Nothing authenticates this process — the gate
is Caddy's `basic_auth` and Caddy runs only on the box, so locally every
caller resolves to `shared`, which owns the CLI-ingested corpus and, since
0.8.5, may write it. A wide bind let anyone who could reach the port read the
corpus through `/query`, on the Gemini key against a prepaid cap, and replace
a document through `/ingest`. `HOST` is `127.0.0.1`; wider is opt-in and says
what it means; loopback prints nothing, because a warning on the documented
default is one people learn to skip.

**Two defects in the fix, both found by running the fix.** The frontend
liveness check was a single `kill -0` the instant the API came up — with a
stubbed curl that is milliseconds, so a frontend exiting 400ms later was still
alive when asked and the banner printed: the defect being fixed, reintroduced
by the fix. And `cleanup` killed `$FRONTEND_PID`, the subshell, leaving npm
and Vite under it running after every stop. A settle loop, and `set -m` with
`kill -- -$PID`, respectively.

The harness learned item 21's lesson again: the `curl` stub answered 200
unconditionally, so a dead server read as ready and the dead-server test
reached the wrong branch. It answers off a marker the live interpreter
touches. Its orphan check first grepped `sleep 30` and `pkill`ed the same
pattern — which would have killed a bystander's unrelated sleep; the stubs
carry an `exec -a` sentinel of their own now.

Six plants; the original script fails 8 of the 10 new tests. 756 tests.

## 2026-10-23 — the command that could not speak (₹0)

`deploy/deploy.sh HOST down` was one line: `exec ssh -t "$REMOTE" "cd $APP_DIR
&& $COMPOSE down"`. `exec` replaces this shell with ssh, so nothing can run
after it — which made the one command in the script whose name reads like *I
am finished paying for this* structurally incapable of saying anything once
the containers were gone.

Against a RUNNING box it printed two `Removed` lines and exited 0. Behind
them an e2-standard-2 goes on charging ~₹5.6/hour — ₹135/day, the same as one
serving traffic. The usage header was honest ("containers only") and the
README said "stop the containers", but the place a person looks is the output
of the command they just ran, and there the number was absent. The
2026-09-28 ₹703 failure with the believing one level up: that box was
forgotten, this one is *reported shut down*.

`down` deliberately still does not park the box — `down` stops serving,
`stop` stops paying, and a `down` that parked would take the next deploy's
restart away from whoever typed it. The fix is to the sentence, not the verb:
compose's exit status is kept by hand (`exec` gave it for free, its only
merit here), the instance state is read afterwards, and the three outcomes
are *running and billing* / *parked* / *could not tell, assume the meter is
on*. `vm_target` returns where it used to `exit 2`, because **an epilogue
must never overrule the command it reports on** — a `down` that worked must
not become exit 2 on a machine with no gcloud.

Second clause, and the reason this is not six lines: `status` already held an
arm per instance state from item 20, and the epilogue needs the same eight. A
hand-written second table would be `_FORWARDED_ENV` and the preflight key
list a third time, so `billing_line` is one function with two callers, pinned
both ways — a count that fails if a copy is pasted back, and a run of `down`
for each of the eight states compared against what `status` prints for the
same state, because a state dropped from one caller's reach fails no count.

Seven plants, each failing on its own assertion; restoring `exec` fails 12 of
the 15 new tests. Item 20's own pins read the arms out of the `status)` block
by text and failed on the move — the pin working — and gained a second half,
because a shape pinned on a function nothing has to call is pinned on nothing.
746 tests. `deploy.sh` is now exercised by the gate for
`start`, `stop`, `status`, `preflight` and `down` — every command but `logs`,
which is an interactive tail that claims nothing.

## 2026-10-12 — the check nobody had run (₹0)

`deploy/deploy.sh HOST preflight` is the only thing between a misconfigured box
and twenty minutes of building torch on two vCPUs. Its own comment says so:
"Check the box BEFORE spending twenty minutes building torch. Every one of
these has a failure mode that only shows up at the very end."

**Nothing had ever executed it.** Not in the suite, not in the offline trip
harness, not once — and it could not be, because it calls GNU `stat -c`,
`getent hosts` and `docker`, and tests `/data/chroma`, none of which exist on
the laptop that wrote it. Items 5, 16 and 20 measured `start`, the park and
`status`. This was the command in that file nothing had measured.

Run for the first time against a fixture box, it reports thirteen checks and
**none of them is about `SEXTANT_PROXY_SECRET`** — which `deploy/env.example`
calls REQUIRED, `deploy/README.md` lists as one of two hard stops, `CLAUDE.md`
calls a deploy prerequisite, `deploy/trip.sh` has refused to build without
since 2026-10-06, and `planning/NEXT.md` puts first in the open row. Caddy has
no conditionals: `header_up X-Sextant-User {http.auth.user.id}` goes out on
every proxied request whether or not the app can verify where it came from, so
with the secret empty `identity.resolve()` raises `ForgedIdentity` and the box
answers **403 to everything**. `deploy.sh up` runs the preflight, prints
`-- preflight passed`, ships the tree, builds for twenty minutes, and then the
box serves nothing.

Nor is any of them about gate slots 2 and 3. The `.env` reader was one
hand-written `case` alternation of seven names; the Caddyfile has interpolated
nine since 0.8.3. A variable the reader skips is a variable no check below can
ask about, which is why the failure the script's own comment puts *first* — "a
mangled hash rejects every password … Cheap to check, expensive to discover" —
was only ever checked for slot 1. The worse half is a slot filled on one side:
`env.example` records that Caddy then refuses to **start**, so the box serves
nothing at all, after the build. And the open row's own criterion needs slot 2,
because `trip.sh` step 7 uploads as two gate users to prove the isolation.

Same shape as item 19, one directory over. **A list of variables that mirrors
another file by hand falls behind it silently.**

The key list is now held to `deploy/Caddyfile` and `docker-compose.prod.yml` by
the gate, so it grows with them. The gate is checked slot by slot — unused,
half-filled, or complete with an intact bcrypt hash. The secret is a hard FAIL
carrying `trip.sh`'s remedy, which generates it on the box so the value never
crosses a laptop. No value out of the `.env` is printed, only lengths, and that
is pinned. A `DATA_DIR` override, defaulting to `/data/chroma` and never passed
by the box, lets the script be executed start to finish in the suite against
fixture `.env` files — behind three new stubs (`stat`, `getent`, `docker`) and
an `_SSH_STUB` arm for the one call shape that arrives on stdin.

Five plants. Plant 2 is the one worth recording: deleting the *check* while
leaving the name in the key list passes the scan and fails only the
behavioural tests. **A static pin on a list and a test of what the list is used
for are two different claims.** Plant 5 found a line of mine — the in-script
`DATA_DIR` default was unreachable, since `deploy.sh` always passes the
assignment — and it is gone.

**CI failed where the local gate did not, and both failures were real.** The
`stat` stub was written with BSD flags — it delegated to
`/usr/bin/stat -f '%OLp'`, which on Linux means *file system* status and reads
`%OLp` as a filename, so the preflight printed a tmpfs report where the
permission bits go. Item 13 was BSD-only `tar` flags making the trip harness
Mac-only; this is the same defect inside the stub whose entire job is to stand
in for the GNU tool, written in the same commit as the work to make a
Linux-only script runnable. It is `python3` now, checked against the
platform's own `stat`.

And **14 of the 17 tests were green for the wrong reason**: a broken stub makes
every check FAIL, so every test asserting a non-zero exit passed, and only the
three asserting a *pass* noticed. The stubs print `STUB FAULT` and exit 95 on
anything they cannot represent, and the runner asserts that string is absent
before returning — re-breaking the stub now fails 13 of 13 instead of 3.

CI's second failure was a **lie about the frontend**. `if: always()` sat on
`Frontend build` to keep it independent of the lint; it reached past the
build's own prerequisite, so a failing `Unit tests` skipped `Frontend install`,
the build ran without `node_modules`, and CI reported `tsc: not found` for a
tree whose frontend was fine. Every frontend step now carries
`if: ${{ !cancelled() }}`: the frontend half of the gate does not depend on the
Python half, and a gate command skipped because an unrelated step failed is a
gate command that did not run.

Version stays 0.8.7; the box is still on 0.8.1.

## 2026-10-12 — the report with a gap (₹0)

`CLAUDE.md` names one command as the answer to "what is billing":
`deploy/deploy.sh HOST status`. Item 16 fixed `start`, item 5 fixed the park.
Nothing had ever run `status`.

It said what is billing for **two of the eight states** the compute API
documents. The billing line was a `case` with arms for `RUNNING` and
`TERMINATED` and no default, so `STOPPING`, `SUSPENDING`, `SUSPENDED`,
`STAGING`, `REPAIRING` and `PROVISIONING` printed the instance line, nothing
after it, and exited 0 — and every one of those bills.

`STOPPING` is the one that matters: it is what a person sees when a stop has
been issued and has not finished, which is the moment right after a trip, and
silence there is indistinguishable from the parked case. **A `case` with no
default is a list of the states somebody thought of.**

The worse half: `vm_status` is a `gcloud describe`, and when it fails — wrong
project, expired credentials, an API error — the `read` gets an empty line, so
the command printed `agenticrag (, us-central1-a):` and exited **0**. The ₹703
incident was a box nobody checked; this is the check answering nothing and
reporting success, which is worse because it looks like an answer. Every state
has an arm now, the default says to assume the meter is on, and an unreadable
state exits 1 naming the `describe` to run by hand.

Third clause, in the harness: `deploy.sh` asks `describe` for
`value(status,machineType,natIP)` — three tab-separated fields — while
`trip.sh` asks for one. The stub ignored `--format` and answered one field to
both, so the machine type and address in `status`'s own output line were
produced by nothing, and the `(, us-central1-a)` in every test's output *was*
the gap being printed. **Third time in this harness**, after the curl stub's
`-o`/`-w` and the ssh stub's `cd ""`.

Four plants. Two notes on them, because both were my own mistakes: plant 1
**did not apply** on the first attempt — a quoting error left the file
unchanged and all seven tests passed, which is seven green tests against
nothing — and the second attempt over-applied and broke the script, so six
tests failed on syntax rather than on the defect. `bash -n` is in the loop now.
Plant 2 is caught only by the drift test, because the new default arm correctly
covers a removed `STOPPING`: precision lost, safety kept, which is why both
tests exist.

Left alone and said so: `start` does not detect "already running" when
`describe` fails. Starting is what was asked for, the cost is printed, `--yes`
is required, and `gcloud start` is idempotent.

## 2026-10-10 — the environment the subprocess does not get (₹0)

A live defect this time, not a missing pin — running on the box since
2026-09-28.

The knowledge base is a separate process on purpose, and `mcp_host.py` has said
why since the day it was written: importing the store into the agent server
"would pull chromadb and torch into the agent server's import graph, and keeping
the knowledge base out of this process is the whole point of speaking to it over
a protocol." So the embedder and the cross-encoder — 180 MB of weights — load in
the **child**.

MCP's stdio client does not give that child the parent's environment. It builds
`get_default_environment() | params.env`, and on POSIX that default is `HOME`,
`LOGNAME`, `PATH`, `SHELL`, `TERM`, `USER` and nothing else. `_FORWARDED_ENV`
is therefore the entire set of things the knowledge base knows about the machine
it runs on. It held seven `SEXTANT_*` retrieval knobs.

The Dockerfile sets two more and says exactly why: bake the models into
`HF_HOME=/opt/models`, because otherwise "the first query after `docker compose
up` silently downloads ~180 MB and appears to hang", and `HF_HUB_OFFLINE=1`
because "the image is the pin". **Neither crossed the boundary.** Assembling the
child's environment the way the client does resolves
`/home/app/.cache/huggingface/hub`, while the image wrote `/opt/models/hub`. The
cache the build pays for has never been read, every `compose up` downloads the
weights again into a path that dies with the container, and the offline pin was
never in force. The compose healthcheck's own comment — "the embedder loads on
first use, so this can take a minute on a cold boot" — had been reading as
normal for six weeks.

**The guard that existed could not see it.** Its comment is the right sentence
("a knob the KB reads but the host does not forward is a silent no-op in the app
while working in every test and CLI") and it named three of the seven, under the
name `test_every_retrieval_knob_crosses_the_process_boundary`. `CLAUDE.md`'s
rule said "new `SEXTANT_*` knobs". A model cache path is not a retrieval knob
and is not `SEXTANT_*`-prefixed, so the rule, the test name and the list all
agreed with each other and all excluded the variable that mattered. **A pin
named after the kind of thing you were thinking about cannot grow** — the next
thing to cross that boundary will not be of that kind.

Three declared lists replaced the one remembered one: `_FORWARDED_SETTINGS`
(ours), `_FORWARDED_VERBATIM` (six names, each cited to the line of the
installed library that reads it) and `_NOT_FORWARDED` (four, each with a
reason). `TestEveryVariableTheSubprocessNeedsCrosses` scans **both** sides of
the seam — every variable named by code under `tools/`, and every variable the
`Dockerfile` or the compose `api` service sets — and fails on anything in
neither list. An exemption whose variable no scan still finds fails too, which
is oxlint's `reportUnusedDisableDirectives` lesson from the frontend half.

Found in passing: the three existing assertions compare the **whole** forwarded
dict, so they passed on this laptop only because none of the six cache
variables is set here — and `HF_HOME` is set in our own production image, so
they would have failed inside the container they describe. They clear the
declared list first now. Fifth instance of the environment deciding whether a
check holds, found while fixing the fourth.

Seven plants, each failing on its own assertion, including the regex-stops-
matching one — both scan tests pass against an empty set, so that is how this
check would have died quietly.

Not claimed: a faster cold start. The fix is verified at the seam and in the
resolver, not on the VM. The next trip is where it would show.

## 2026-10-09 — the one header whose other end nobody reads (₹0)

Three headers cross the boundary between four separate programs — Caddy,
FastAPI, the browser, and `trip.sh` — and each writes the name by hand.
`X-Sextant-User` and `X-Sextant-Proxy-Auth` were pinned against
`deploy/Caddyfile` the day they shipped, and the test file that does it opens
by stating the failure: *rename `USER_HEADER` in Python and every Python test
still passes.*

The third header was left out of that file. `X-Sextant-Client`'s other end is
**TypeScript**, so nothing in a Python suite reads it, and for three versions
it existed in exactly two places in the repository with no test naming it.

Measured rather than argued: renaming `CLIENT_HEADER` leaves **143 tests
green** across `test_api.py`, `test_observability.py` and `test_scope.py` —
every one of them takes the constant, so they all move with it — while
`tsc -b` and `vite build` do not know the server exists. Every request is then
answered as `shared`, which is not a feature going quiet but the return of the
defect **0.8.2** shipped against: two people behind one password storing
`notes.pdf` over each other, and an unnamespaced id that `shared` may
overwrite.

**A seam is pinned on the side you can read, which is the side that is not the
problem.** The language of the far end decided whether the seam was checked —
items 12 and 13 again, the environment deciding whether the check ran, and the
fourth instance of it.

Second half: `sent()`'s own comment says it is used everywhere "so a call site
added later does not have to remember", and nothing made that true. A function
added later that builds its own `headers` compiles, type-checks and builds, and
is answered as `shared`. That is item 4's defect one side of the wire over.
`TestTheBrowserSendsWhatTheAppReads` forces the name into `api.ts` in one
place, every `fetch` there through `sent()`, and no `fetch` in any other
frontend file — with an anti-vacuity check on the call-site count and a
synthetic plant for the scan itself. Three plants, each on its own assertion.

Third half, the same shape: `npm run lint` has been defined since the UI port
and `.oxlintrc.json` committed with a chosen rules block, and nothing ever
called it — so the lint result was **unknown**, not green. Probed on CI
(npm 10.5.0 here will not install oxlint's platform binding, npm/cli#4828):
**11 warnings, 0 errors, 47 files.** None of the eleven was a defect and one
was the rule being right — `SERIES` exported from a component file, now
`components/lab/series.ts`. The real finding is that **oxlint exits 0 on
eleven warnings**, so adding the step as it stood would have bought a tick
that cannot go red. `denyWarnings` now lives in the committed config, the six
shadcn warnings are a scoped override rather than a global off, four are
in-line judgements with reasons, and `reportUnusedDisableDirectives` reports a
suppression that stops being needed. Three CI runs to get there, both red
ones informative: a multi-line reason breaks `-disable-next-line` (the "next
line" becomes the second comment line), and `react/exhaustive-deps` reports at
the closing `}, [deps])` line while `react/set-state-in-effect` reports at the
statement. **Run 3: 0 warnings, 0 errors, 48 files.** The three
`exhaustive-deps` suppressions already in `App.tsx` were never dead — they
just gave no reason, and they do now.

## 2026-10-08 — the gate's environment is chosen here now (₹0)

Item 16's own green run carried two annotations. Five actions target the
deprecated **Node 20** and the runner has been force-running them on Node 24;
and `ubuntu-latest` migrates from Ubuntu 24.04 to **26.04 gradually between
2026-10-19 and 2026-11-19**. A gradual migration is worse than a dated one: for
a month the same commit can pass or fail depending on which image it drew, and
a gate that is sometimes red teaches people that red means nothing — thirty
unread red runs is exactly what that cost here.

Items 12 and 13 were both the environment deciding whether the check ran. This
is the third instance, and the only one **announced in advance** — announced on
every single run, and read by nobody. That is item 11's defect in the
repository's own check, so the fix is not to read harder:
`.github/dependabot.yml` turns the next deprecation into a pull request, and
the runner and all five actions are pinned to versions reviewed against their
release notes.

**The probe paid for itself before anything was pinned.** Rather than guess,
the whole workflow was run on `ubuntu-26.04` first: **2 failed, 664 passed.**
`_run_deploy` never set `FAKE_BOX`, so the ssh stub's first line was `cd ""` —
**bash 5.2 accepts that as a no-op and bash 5.3 rejects it as a null
directory.** 24.04 ships 5.2.21 and 26.04 ships 5.3.9; both confirmed in a
container rather than assumed. So the stub answered every command on this
laptop and none on the image CI is moving to.

Two tests going red is how it was found. **The four that stayed green are the
finding.** With the stub dead, the two that assert *an unreachable box is parked
rather than left billing* — the ₹703 protection, the most expensive guarantee
in this repository — **passed with `FAKE_SSH_DEAD` forced to 0, meaning ssh
explicitly alive.** They were insensitive to the one variable they are built
on. Answering nothing is indistinguishable from answering correctly to any test
whose expectation is a failure, which is the narrow version of the item 13
lesson: a stub that cannot start must say so. It uses `:?` now.

**Second clause.** `TestCiRunsWhatTheGateRuns` compares program *names*, so a CI
step narrowed from `mypy mcp_server tools eval tests` to `mypy mcp_server`
keeps the green tick while type-checking one tree of four — checked, that pin
passes it. Same program, different claim; item 14's `--modes` is this shape one
level out. The arguments are compared now, and CI may run more of a command
(`npm ci && npm run build`) but not less.

## 2026-10-08 — the other door to the meter (₹0)

Items 5–13 hardened `deploy/trip.sh`: a step 0 that reads the ssh firewall rule
for ₹0 before anything starts, an ssh wait that has to succeed, and a park that
is an EXIT trap rather than a checklist's last line.

**`deploy/deploy.sh HOST start` is the other command that turns the meter on,
and it had none of it.** It started the box, looped thirty times for an ssh that
could not arrive, printed `>> up at <ip>` either way, and left the box billing
with a printed reminder to stop it by hand — the 2026-09-28 ₹703 failure in
full, in the script the fix for it never touched. Same shape as item 1, where
`/ann/*` reached the corpus without crossing `ScopedHost`: **hardening one of
two paths to the same action hardens neither.**

`ssh_door()` moved to `deploy/lib.sh` and both scripts source it — the
extraction verified behaviour-preserving against all 97 pre-existing deploy
tests before anything else changed, and two tests now fail the gate if either
script grows its own copy. `start` checks the door before the meter, asks ssh
once more for real, and **stops the box if the answer is no**. It cannot park on
exit the way a trip does, because leaving the box up is the point of running
it, so it says so and points at `trip.sh`.

`VM_SSH_TRIES`/`VM_SSH_SLEEP` became knobs because `30 × 5s` hardcoded meant the
old script **could not be exercised offline in bounded time at all** — the item
13 shape.

**A pin of mine could not fail, in the harness again.** The gcloud stub matched
verbs as adjacent words (`*"instances describe"*`), but `trip.sh` runs
`compute instances describe …` and `deploy.sh` runs
`compute instances --project=X describe …`. Every branch silently missed for
`deploy.sh`: the stub answered nothing, the box read as neither RUNNING nor
TERMINATED, and `assert "instances start" not in calls` passed for a run that
had started the box. The stub strips `--flags` and logs normalised args now.
Sixth time this milestone a stub was half the defect. **5 of 9 fail** against
the old script.

**Second clause, found while reading the same file.** `deploy.sh stop` issued
the stop and printed `>> stopped.` without reading the state back — item 5's
defect in the other script, two days after item 5 — and said nothing about a
**reserved address, which bills ~₹21/day while the box is off** although the
README's own cost table prices that difference. It verifies the state and names
any reserved address with the release command now; not released automatically,
because that changes the public IP and DNS belongs to `trip.sh`. The stub gained
the failure it could not represent: gcloud answering 0 while the box stays up.
**4 of 5 fail** against the old `stop`.

## 2026-10-08 — the daily cap forgot the day on every restart (₹0)

From a plain question — *where do I see what the API cost?* — whose honest
answer was a defect. `/health` reports `budget.spent_usd`, and it was **the
process's spend, not the day's**: `DailyBudget` kept the tally in memory, so
every `docker compose up -d --build` (every deploy, so every trip) and every
`restart: unless-stopped` bounce began the day again at zero while Google's
meter kept counting. The ₹50–100/day ceiling this project is built around was
resting on a counter that forgets.

The class docstring had already anticipated the *multi-replica* case — "a
deployment would move the tally to a shared store" — and said nothing about the
single-process case that happens several times a week.

Persisted now to `.sextant-spend.json`, keyed by UTC date so a previous day's
file is read and ignored rather than resumed; per-owner shares persist too, or
the fairness ceiling resets on the same bounce. Three points worth keeping:

- **Inside the Chroma directory.** The box mounts `/data/chroma:/data/chroma`,
  so `/data` does not survive a container rebuild and `/data/chroma` does. The
  obvious `/data/spend.json` would have been wiped by the restart it exists for.
- **The ledger may never break a query.** Atomic write (tmp + replace, so a
  crash leaves the previous tally rather than a truncated file reading as zero)
  and every failure swallowed. The cap still holds in memory.
- **Three outcomes, not two.** `/health` carries `budget.durable`; false says
  the figure is this process's spend, not the day's.

`spend_ledger_path()` is pinned against `vector_search.persist_dir()` in both
the default and override case — one location resolved twice is the drift this
repository keeps paying for.

**8 of 14 new tests fail** against the previous behaviour, planted the honest
way: old body behind the new signature.

**A defect of my own, found by the first honest full run:** 8 failed, 648
passed, and all eight were *pre-existing* budget tests. The default ledger
lives in the collection directory, so the suite wrote a real
`chroma_db/.sextant-spend.json` and every later `DailyBudget()` resumed it --
a $0.10 budget opened with $0.36 already spent by whichever test ran first.
Making state durable introduced shared mutable state between tests. An autouse
fixture gives each test its own ledger; the eight tests are the pin. The stray
file was gitignored, so nothing could have been committed, and it was deleted.

Also added *Where the money shows up* to CLAUDE.md, because the question
deserved an answer in the repository rather than in a chat — the bill,
`/health`, the per-query log, and the four things `/health` cannot see.

## 2026-10-08 — the gate on retrieval quality could not fail (₹0)

CI had just gone green on `sextant-eval --check`, so the next question was the
one items 5–13 kept asking: **can it go red?** It is the repository's entire
claim about retrieval quality and it had **no tests at all.**

The comparison was correct. Its *coverage* was never compared — six ways to
pass without grading anything, every one of which makes the numbers look
better:

- `--check --modes dense` graded one mode of four and printed "no
  regressions". `--check` guarded `--store` and `--golden`, not `--modes`, and
  the loop walks the reports, so three ungraded modes leave nothing to notice.
- **Deleting 60 of the 65 golden questions passed.** `questions` was computed,
  printed and written into the artifact, and never compared; the easy
  questions survive, so every metric rises.
- Renaming a metric passed: `previous.get(metric, value)` defaulted the
  missing name **to the value it was being compared with**, so the delta was
  always exactly zero.
- Renaming a mode printed "new configuration, no baseline" and continued.
- Dropping a mode from `RETRIEVAL_MODES` left a baseline entry nobody grades.
- Deleting `baseline.json` printed "nothing to compare against" and exited 0.

Fixed on both sides: a parser guard refuses a narrowed `--check` before a
minute of grading is spent, and the check now fails on an ungraded baseline
mode, a no-longer-reported baseline metric, a shorter golden set, a baseline
with no question count, or no baseline. **Could-not-tell is a third outcome,
not a pass.** Growth is still growth — a new mode or metric is printed and
passes. Two tests pin the committed baseline against the code rather than
against itself.

**The first plant was dishonest.** 12 of 16 new tests failed against the old
file, and that number was worthless: the signature had changed, so most were
`TypeError` rather than behaviour. Re-planted with the old body behind the new
signature — **7 of 16 fail**, and the nine that pass either way are deliberate
regression guards.

`tests/test_eval_gate.py`, 16 tests. Also renamed `worst` to `best` where it is
`max` by `hit@1` and the message says "best configuration".

## 2026-10-07 — CI is green again (₹0)

Run 37660824132 on `67dd89e`: **first green run since 2026-09-20** (30 of 31
red). The three steps that had not executed in 17 days all pass -- `Unit tests`
(623), `Retrieval evaluation` (`sextant-eval --check`, artifact uploaded for the
first time), `Frontend build` (added by item 12).

Fixing the type check moved the failure to `Unit tests` rather than ending it,
and that second failure (item 13, the BSD-only tar flags) was real. **A check
that has never run hides every failure behind the first one** -- so a CI fix is
not reported from the commit that attempts it.

Two advisory annotations left, neither ours: Node 20 actions forced onto Node
24, and `ubuntu-latest` moving to Ubuntu 26 on 2026-10-19.

## 2026-10-07 — the offline trip harness only ran on a Mac (₹0)

- **Milestone 21 item 13, shipped, ₹0.** Fixing item 12 *moved* CI's failure
  rather than ending it — which is what should happen when a check that never
  ran starts running. The type check passed and `Unit tests` failed for the
  first time since 2026-09-20.
- **`tar: unrecognized option '--no-fflags'`.** Step 3 shipped the working tree
  with `--no-xattrs --no-fflags --no-mac-metadata`. The last two are BSD-only,
  and **GNU tar exits on an unknown flag** rather than ignoring it. Step 3 died
  immediately on Linux and took ten tests in `test_deploy_config.py` with it.
- **So the offline run of `trip.sh` had never run anywhere but this laptop.** It
  was added on 2026-10-06 precisely so the script could be exercised start to
  park without starting a box — written to make the trip checkable by something
  other than a person, and the only machine that could check it was the one that
  wrote it.
- **The flags are chosen from `tar --version` now.** Not dropped for everyone:
  on a Mac they are still passed, or `.DS_Store` and resource forks ride along
  to the box, and a test pins that.
- **The harness needed a Linux tar it could fail against**: a stub answering
  `tar (GNU tar) 1.35` and exiting 64 on the BSD-only flags with GNU's exact
  message. Fifth time this milestone the stub was half the defect, so it gets
  its own pin — a stub that cannot say no makes the test above a comment.
- **And one of my own pins could not fail.**
  `test_the_tree_is_still_shipped` passed against the broken script, because the
  ssh stub printed `synced 1 files` for whatever arrived on the pipe, including
  the empty stream a dead `tar` produces. It counts the bytes received now and
  requires more than a thousand. Same mistake as item 9's, two commits later:
  asserting on the message rather than on what the message claims.
- 623 tests. Version stays 0.8.7.

## 2026-10-07 — CI had been red for 17 days and nobody looked (₹0)

- **Milestone 21 item 12, shipped, ₹0.** Items 5–11 were all the same shape
  inside `trip.sh`. This is the same shape one level up: the repository's own
  check.
- **30 of 30 runs failed**, every push since 2026-09-20, all at the same step on
  the same line: `tools/vector_db/ann/faiss_ref.py:62: error: Unused
  "type: ignore" comment`. Because the type check runs before them, **`pytest`
  and `sextant-eval --check` did not execute once in those 17 days** — and the
  workflow's own header says it exists because *retrieval quality is a number,
  and a number that is not checked drifts*.
- **I pushed to `main` five times inside that window and reported "gate green"
  each time.** That was true of the four commands in CLAUDE.md, which I ran. I
  never looked at CI. The local gate passing is a different claim from the
  repository's check passing, and I had been treating them as one.
- **The cause was an optional dependency deciding whether the code
  type-checks.** `faiss` is the `bench` extra. Installed, it is a typed module,
  so `faiss = None` in the ImportError branch needs
  `type: ignore[assignment]`. Absent, `ignore_missing_imports` makes it `Any`,
  the ignore is unnecessary, and `warn_unused_ignores` turns that into an error.
  CI installs `[dev]`, not `[bench]`, so the two environments sat on opposite
  sides and the local one passed.
- **`follow_imports = "skip"` was the wrong fix** — it types the module as
  `Module`, not `Any`, so the assignment still fails. The name is annotated
  `Any` instead. Verified both ways: mypy passes with faiss installed and under
  `--no-site-packages`, which is CI's condition applied to every import.
- **Second gap: CI ran three quarters of the gate.** `npm run build` runs
  `tsc -b` first, so a frontend type error failed only for whoever typed the
  gate by hand and passed every push. Added, on Node 22 — production builds on
  `node:22-alpine`, and this machine's 20.12 is a version Vite 7 warns about
  and CI should not inherit.
- **`TestCiRunsWhatTheGateRuns`** reads the gate out of CLAUDE.md, extracts the
  programs it invokes, and fails if any is absent from the workflow, so the next
  command added to the gate cannot quietly skip CI. It also requires the
  frontend step to *build*, not just `npm ci`, which would satisfy the first
  check while checking nothing. Verified by reverting the workflow.
- What no test can pin is the thing that actually went wrong: nobody looked.
- 619 tests. Version stays 0.8.7.

## 2026-10-07 — step 5 judges what it prints (₹0)

- **Milestone 21 item 11, shipped, ₹0.** Item 10 fixed one unjudged result in
  step 5. This is the other five, found by asking the follow-up question rather
  than waiting for the next one to bite: of six results step 5 produced, it read
  **one**.
- **The container table is the serious one.** It printed whatever compose said
  and nothing read it, so a box whose **Caddy had exited** printed
  `Exited (1)` and passed step 5. Every other check in step 5 goes through
  `docker exec` to `localhost:8000` — inside the box, behind Caddy — so not one
  of them can see that the gate is not in the path. Step 6 exists for exactly
  that failure, but it needs credentials the operator exports and unset is a
  *skip*: the default trip had **no check at all** for the container that
  serves every real request. Both services must now be present and `Up`, by
  name.
- **`model=` was printed and never read.** It is the key rotation's entire
  success criterion — the thing item 3 is waiting on a person for. A box with a
  bad key answered `model_configured: false` in the middle of a healthy-looking
  line and the trip exited 0 reporting it shipped. Same for `status`,
  `mcp_connected`, and an empty store. The verdict names every wrong thing at
  once, not the first.
- **The store check is a floor, not a number.** What the corpus should hold is
  not the script's business and hardcoding 21 would make every ingest a
  failure; an empty store after a deploy is.
- **A leftover `AGENTICRAG_*` name is a counted failure.** Not read since
  0.8.1, so the container runs with its budget cap and CORS allowlist at
  defaults — printing the names and carrying on is how an uncapped box ships.
- **The harness was missing the thing the check is for**: the `ps` stub printed
  one container line, so no test could have noticed Caddy went unchecked.
  Fourth time this milestone a stub was half the defect. Worth naming: **a stub
  that cannot represent the failure makes every test about it a comment.**
- 615 tests. Version stays 0.8.7.

## 2026-10-07 — the forged-name check counts (₹0)

- **Milestone 21 item 10, shipped, ₹0.** Found by reading the output of a real
  preflight run, which the script had already produced.
- **Step 5 compared, printed, and discarded.** It asks the api container
  whether it believes a name the proxy did not vouch for. On the box as it
  stands (0.8.1, pre-middleware) a 200 is the correct answer and one of the
  things the deploy fixes. But the verdict fed no counter and nothing read it —
  so a trip could deploy 0.8.3+, find a client can *still* name itself, print
  that line among forty, and exit **0** with the box reported as shipped.
- **Items 5–9 were "a result produced and not compared."** This is the next
  notch along: compared, reported, and then thrown away.
- **It cannot fail unconditionally.** With `--no-deploy` nothing was built, so
  the answer describes the box as it already was. The verdict is counted when
  a deploy happened; otherwise it prints `(--no-deploy: this is the box as it
  stands, not a result of this run)` — a known gap rather than an unread line.
- **A second defect behind the first:** `GATE_FAILURES=0` lived inside step 6,
  which runs *after* step 5, so the count was zeroed before anything read it.
  The fix would have looked like it worked while doing nothing. Initialised
  once now, before any step can add to it, and pinned by a test that exports
  the gate credentials so step 6 really runs.
- 602 tests. Version stays 0.8.7.

## 2026-10-07 — the ssh door is checked before the meter starts (₹0 to fix, ~₹1 of VM time to find)

- **Milestone 21 item 9, shipped, ₹0.** Found by *running* item 3 rather than
  by reading anything: the trip was started to bring the box up so the new
  Gemini key could be installed on it.
- **What happened.** `deploy/trip.sh --keep-up --no-deploy` reserved an
  address, started the instance, waited 24 × 5s for ssh, printed `ssh never
  came up`, exited 1 — and then, because `--keep-up` was typed, **did not
  park.** The box was left billing at ~₹5.6/hour with nothing deployed. That
  is the 2026-09-28 ₹703 failure, inside the script written to prevent it.
- **The cause was free to read and nobody read it.** `agenticrag-ssh` opens
  port 22 to exactly one `/32`; it named a previous day's address and this
  machine's had moved within the same ISP block. The VM was fine — clean boot
  on the serial console, `RUNNING`. `ssh never came up` names the symptom and
  nothing about the cause, so the obvious next move is to inspect the box,
  which was the one part working.
- **Step 0 runs before step 1**, which is where the meter starts: it compares
  the rule's source ranges against this machine's public address and prints
  the exact `firewall-rules update` that opens the door. Containment, not
  string equality — a `/24` that does contain this machine is an open door.
  The address is read at run time and never stored; the repo is public.
- **Three outcomes, not two.** Open, shut, or could-not-tell: a third-party
  address service that is down or answering HTML says `door not checked` and
  the trip carries on, with the ssh wait still there to catch what it missed.
  Only a definite answer stops a trip.
- **`--keep-up` no longer keeps up a box nothing can reach.** It means *leave
  it up, I am going to work on it*, which presumes you can reach it. `SSH_UP`
  is set when ssh answers and the exemption requires it — so this also covers
  Ctrl-C during the ssh wait. Also: the final `ssh` had no `ConnectTimeout`
  and hung for minutes after the loop gave up, so a dead run looked busy.
- **The harness was half the defect again.** The load-bearing pin — nothing is
  started when the door is shut — *passed against the unfixed script*, because
  the fixture starts the box `RUNNING` and step 1 skips the start when it is.
  `_run_trip` takes `vm_state`, the test runs from `TERMINATED`, and the
  gcloud stub logs every call. **11 of 12 new tests fail against the previous
  script**; the twelfth pins that the `--keep-up` exemption still works.
- 595 tests. Version stays 0.8.7 — the script is not the package.
- **Still the operator's:** the firewall rule (one command, ₹0 — the agent is
  not permitted to change firewall rules) and the box's `.env`.

## 2026-10-06 — an upload is judged by what it stored (₹0)

- **Milestone 21 item 8, shipped, ₹0.** Item 7 shipped with a check that could
  not fail for the thing it named.
- **`/upload` answers HTTP 200 with `"success": false`** when the file was
  unreadable, the tool was unavailable, or the ingest failed. The status code
  says the request arrived, not that anything was stored — and step 7 compared
  the status code. Against a box refusing both uploads it printed two ticks on
  the lines describing the action, then two unexplained count mismatches, with
  the box's own reason (*No readable files in the upload*) nowhere on screen.
- **The trip still failed**, so this was a reporting defect rather than a
  correctness one — but an operator reading that output goes looking in the
  wrong place with the meter running.
- **The verdict comes out of the body now:** `stored 1` on success, `refused:
  <the box's own reason>` otherwise, `http <code>` when the request did not
  return 200, and `200 with an unreadable body` when it did but said nothing
  parseable.
- **The harness was lying too.** The first attempt to plant this against the
  previous script failed: the curl stub printed the body regardless of
  `-o /dev/null` and appended a status line regardless of `-w`, so the old
  code path could not be simulated. It honours both flags now — which is
  precisely what separates the three call sites in `trip.sh` — and reverting
  the script reproduces the bad output exactly.
- **3 of the 4 new tests fail against the previous script.** The fourth passes
  either way: a refused upload stores nothing to clean up under both versions.
- 583 passed, mypy clean (62 files), ruff clean, frontend builds. No VM.

## 2026-10-06 — the success criterion is the script's job now (₹0)

- **Milestone 21 item 7, shipped, ₹0 to write.** Item 6 proved the gate; every
  check in it is a read, so it proved nothing about what is behind the gate —
  and that half is this milestone's pre-registered success criterion, which was
  otherwise going to be done by hand on the box with the meter running.
- **Step 7 runs it.** Both gate users upload a file of the same name through
  the public URL; each must see their own and not the other's; a
  client-supplied `X-Sextant-User` must change nothing. Then the store is read
  directly — two probe documents, two distinct owners — because `/stats`
  reports what the asker can *see* and that is not the same question as what is
  actually there.
- **It is the only part of the trip that writes**, and only with both
  credentials exported. ≈$0.006 of summaries when a model key is configured.
- **Two defects of my own, found by running it rather than reading it.** The
  forged-name check was after both uploads, where both counts are the same
  number and the check's two sides agree whichever identity the request
  resolved as — it passed against a simulated proxy that forwarded the client's
  name, the exact failure it exists for. It now runs in the one window where
  the views differ, and the test pins its *position*, not just its outcome.
- **The second is item 5's defect, in code written the day after item 5.**
  `forget_probes || echo "..."` printed a loud warning and returned 0, so a
  trip that left two documents in the production corpus exited successfully. A
  result read and not compared. It takes the 0 away now, like the park.
- **The cleanup is in the EXIT trap**, before the box stops, not at the end of
  step 7 — the run that most needs it is the one that died half way. It finds
  the documents by scanning the store for the probe filename rather than
  rebuilding `upload:<owner>:<stem>` from the usernames, so a name spelled
  differently by `safe_owner()` cannot leave documents the trip reports as gone.
- **All 8 new tests fail against the previous script.** Four simulated boxes run
  end to end offline: correct, pre-0.8.2 ids, a proxy that forwards the name,
  and a `sextant-forget` that does not take.
- With this the whole of item 3's criterion is something the script decides.
  What is left for a person is the key and the second gate user.
- 579 passed, mypy clean (62 files), ruff clean, frontend builds. No VM.

## 2026-10-06 — the trip had never touched the gate (₹0)

- **Milestone 21 item 6, shipped, ₹0.** Found by reading step 5 after item 5.
- **Every check in the trip ran through `docker exec` at `localhost:8000`** —
  inside the box, behind Caddy. The trip that exists to deploy the gate 0.8.3
  built had never once gone through it. A box whose Caddy was misconfigured,
  pointed at the wrong upstream, or not running passes every check in step 5
  and reports green. Even the forged-name check was the easy half: `docker
  exec` to localhost always skips the proxy, so it proves the *app* refuses an
  unvouched name and says nothing about whether the *proxy* would let one
  through.
- **Step 6 runs from the operator's machine** against `PUBLIC_URL`, read off
  the box rather than hardcoded because the repo is public: no credentials →
  401, wrong password → 401, a real user → 200, a forged
  `X-Sextant-Proxy-Auth` → **200**, naming yourself with no password → 401, a
  second user → 200.
- **The forged-proof row reads backwards and is the one worth having.**
  `header_up` in Caddy is a *set*: the client's copy is replaced before the app
  sees it, so a forged proof that still succeeds is Caddy doing its job. A 403
  means it appended instead, or is not in the path — and then anyone can send
  the header themselves. No test in the suite could catch that; it is a
  property of the deployment, not of the code.
- **Credentials are the operator's**, exported as `SEXTANT_TRIP_AUTH` /
  `SEXTANT_TRIP_AUTH_2`, handed to `curl` through a config file on a pipe
  rather than argv so they are not in `ps`, and never printed. Unset is a skip
  that says the gate is unproven; a missing `PUBLIC_URL` is a failure, because
  that is the box being wrong rather than the operator declining.
- **Any failed check exits non-zero** and the park still happens — it is a
  trap, not a step.
- **An unreachable box counts as a failed check, not a crash.** curl exits
  non-zero on a refused connection and `set -o pipefail` would have made that
  the script's problem; it prints `000`, which is not the code wanted, so it
  counts like any other failure.
- **8 of the 9 new tests fail against the previous script.** The ninth passes
  trivially when nothing uses a password; it is a no-regression clause.
- **What it still does not prove:** the isolation behind the gate. Every check
  in step 6 is a read. Two users uploading the same filename is now item 7.
- 571 passed, mypy clean (62 files), ruff clean, frontend builds. No VM.

## 2026-10-06 — the park is checked now, not just performed (₹0)

- **Milestone 21 item 5, shipped, ₹0.** Also unplanned, and the same shape as
  item 4: not a new door, but the thing that would notice one.
- **`deploy/trip.sh` did not do what its own header claims.** It exists
  because of 2026-09-28, when a checklist's last step — park the box — was
  never reached and ₹703 went to a VM nobody was using; the fix made parking
  an `EXIT` trap so that *"the script returned"* means *"the box is parked"*.
  An offline run of the current script ends `agenticrag is RUNNING;
  reserved addresses: 0` and **exits 0**. The state was read back and printed,
  never compared. The checklist became a trap, and the trap's result became
  the new line nobody read.
- **Half the reason it stayed invisible was the test stub.** The offline
  harness answered `RUNNING` to every `instances describe` and ignored
  `instances stop`, so the happy-path test asserted `code == 0` against a box
  that never parked, and "the trip parked the box" was not an assertion
  anybody could have written. The stub keeps state now: `RUNNING` until a stop
  succeeds, the address present until a delete succeeds, and either can be
  told to refuse.
- **`park()` now compares.** The stop is retried once — a single transient API
  error is the dullest explanation for a bad readback and the cheapest to rule
  out. A state that is not `TERMINATED`/`STOPPED` prints the hourly rate, the
  daily rate and the manual command on stderr and **takes the 0 away**. The
  reserved address is checked by name rather than counted, because ₹21/day for
  an address attached to nothing is the same silence in smaller type. The
  check may only turn a 0 into a 1, so a trip that already failed keeps its own
  reason. `--keep-up` is untouched — that one is typed on purpose.
- **4 of the 7 new tests fail against the previous script.** The other three
  are the no-regression clauses; the happy path reaching `TERMINATED` only
  became a real assertion once the stub could say otherwise.
- 562 passed, mypy clean (62 files), ruff clean, frontend builds. No VM was
  started.

## 2026-10-06 — every route is now on one side of the boundary (0.8.7)

- **Milestone 21 item 4, shipped, ₹0.** Unplanned. It came from asking, while
  item 3 sat blocked on a key, whether there were more doors like the two
  0.8.5 closed.
- **There were not.** Every route that reaches the corpus hands the host to
  `scoped()`, `/query` included — the agent is handed a `ScopedHost` — and
  `SourceRegistry.restore()` sets `content=""` rather than resolving a
  client-supplied key against the store, so replaying prior sources cannot
  pull another owner's text. A result worth recording rather than leaving as
  silence.
- **What it found is that nothing stopped the next one.** The tool list was
  pinned; the route list was not. All three defects this milestone fixed —
  `/ann/compare` holding an unscoped host, `/ingest` writing without asking
  whose document it was, `/ann/*` with no rate limit — were *routes*, and each
  was caught only because somebody went looking.
- **The route table is now read off the live app** and every path must be
  declared. A corpus route must call `scoped(`, must never contain
  `host.call(`, and must be rate limited; a route declared harmless must call
  no tool; a handler whose source cannot be read counts as unclassified and
  fails, the same fail-closed rule `scope.py` applies to a tool.
- **Each of the five pins was verified by planting the defect it is for** — an
  undeclared `/leak` route calling the process-global host — and watching it
  fail. A pin that cannot fail is a comment.
- **One real finding, mine again:** `/stats` was the last corpus route with no
  rate limit. Defensible when it was a cheap count; 0.8.4 scoped it by
  recomputing from a full listing, which made it walk the corpus on every
  call, and the limit was never revisited. The same defect as `/ann/*`,
  introduced by the fix for something else. Now limited — the UI calls it once
  a page load and never polls.
- 555 passed, mypy clean, ruff clean, frontend builds. No VM was started.

## 2026-10-06 — the trip's preconditions are the script's job now (₹0)

- **Milestone 21 item 3 preflight, shipped, ₹0.** Item 3 itself is blocked on
  a key only the owner can create. Its preconditions were prose in three
  documents, so they moved into [`../deploy/trip.sh`](../deploy/trip.sh).
- **New hard stop:** an empty or missing `SEXTANT_PROXY_SECRET`. Caddy has no
  conditionals — it forwards `X-Sextant-User` on every proxied request whether
  or not the app can verify it — so this is not a degraded mode, it is *every*
  request refused with a 403, discovered after the build. The remediation line
  it prints generates the value with `openssl` **on the box**, so the secret
  never crosses this machine.
- **Reported, not enforced:** filled `basic_auth` slots, model key present,
  per-owner share set. Each changes what the trip can *prove*, not whether it
  runs. No value is ever printed.
- **After the build:** a forged `X-Sextant-User` sent straight at the api
  container must be refused — going direct skips Caddy, which is exactly the
  forged case — and the store's document ids are listed so a pre-0.8.2
  `upload:<stem>` shows up by name. The audit reads chroma metadata only: no
  embedder, no model, nothing to pay for.
- **19 new tests, and the script now runs start-to-park offline.** A fake `ssh`
  and `gcloud` on `PATH` let the real greps run against a fixture `.env`; the
  id audit is extracted from the heredoc and run against a real store, which
  pins that the two stay in step. A script that only ever executes with the
  meter on was never once executed before being relied on.
- **Three defects the dry run found**, none of which a reading had: two
  stopped the verify step outright, and the `.env` names listing used
  `[A-Z_]*`, so `BASIC_AUTH_USER_2` and `_3` — the users this trip exists to
  add — were silently never shown.
- **Corrections:** item 1 added **24** tests, not 16 (its own breakdown summed
  to 22); item 2 added **19**, not 21. `pyproject.toml` still claimed the
  `AGENTICRAG_` prefix "still stands" and that the box's `.env` used those
  names; untrue since 0.8.1 and 2026-09-28.
- 550 passed, mypy clean, ruff clean, frontend builds. No VM was started.

## 2026-10-06 — two ceilings, and only one of them is the wallet (0.8.6)

- **Milestone 21 item 2, shipped, ₹0.** The design question the plan said to
  settle first: the per-owner cap sits **under** the global one, it does not
  replace it. `check` is the wallet — the thing a leaked gate can never get
  past — and `check_owner` is the fairness. A query passes both.
- **The plan guessed "one line" and was wrong.** Keying the limiter on the
  owner is only right for an owner something *checked*. Without the proxy
  secret the name is a header the caller types, so a bucket keyed on it is one
  the caller empties by typing another — **weaker than the client address it
  replaced**. So: `user:<name>` when the proxy vouched for it, `ip:<address>`
  otherwise, prefixed so the two can never collide.
  `identity.resolve()` returns `Identity(name, trusted)` now.
- **`SEXTANT_DAILY_BUDGET_SHARE`**, default 1 (off): the largest fraction of
  the day's cap one authenticated name may spend. Not a division between
  whoever turns up — this process cannot see the user list, which is in
  Caddy's `.env`. `cap ÷ owners-seen-today` was rejected for shrinking a share
  retroactively; an absolute figure for drifting out of step with the cap.
- **Scope added deliberately:** `/ann/benchmark` and `/ann/compare` are rate
  limited. Building two ANN indexes over every vector is the heaviest call the
  box serves and they were the only routes with no limit at all.
- **The UI had to change or the fix reads as a bug:** refused at 60% of a cap
  the spend card shows as 40% unspent is a bug report. `/health` carries the
  asker's own share; the card labels itself *Your daily share*, tracks
  whichever figure is closer to stopping them, and shows the box's beside it.
- **19 new tests**, one named for each pre-registered clause, plus
  `test_an_unproven_name_does_not_buy_a_fresh_bucket` — the one the plan did
  not ask for and needed most.

## 2026-10-06 — an id is an id wherever it appears (0.8.5)

- **Milestone 21 item 1, shipped, ₹0.** Both doors the scope did not reach,
  and — the part that matters more — the rule that let them exist.
- **`trim()` recognises an id, not a field.** An id can reach a caller three
  ways and 0.8.4 knew one of them: as a string value anywhere in an entry (it
  checked only `document_id`), as a **key** of a mapping (`kb_ann_compare`'s
  `passages`), and as a **bare string** in a list (`exact`, `missed`). The
  check is anchored on `upload:<owner>:<stem>`, so prose that mentions an id
  is not an id — over-trimming would delete content and look exactly like the
  feature working.
- **Every `/ann/*`, `/ingest` and `/upload` call crosses `ScopedHost`.** The
  benchmark route returns only aggregates and is routed anyway: *"nothing to
  leak yet"* is how `/ann/compare` came to be the one route on the global host.
  A tool `scope.py` cannot classify is **refused**, and `READ_TOOLS |
  WRITE_TOOLS` is pinned against the live server's tool list — the only honest
  way to keep a list, after a docstring claimed `kb_ann_compare` was covered.
- **Writes are an allow-list where reads are a deny-list.**
  `identity.writable_by` is not `visible_to`: a document everyone may read is
  not one everyone may *replace*, because `_store` clears a document's chunks
  as the first step of writing it. So a write is a delete first, and it is
  checked before the store is touched. `shared` still owns the unnamespaced
  corpus — curl, the CLI, the eval harness are unchanged.
- **One departure from the pre-registered rule**, written up in the milestone:
  clause 2 said "an unnamespaced id still works for everybody". It does not —
  an authenticated caller is refused `handbook`, because letting ada overwrite
  the shared corpus is the same vandalism with a wider blast radius. Nothing
  real loses: `sextant-ingest` never crosses the host.
- **24 new tests**, including one that runs a real `ann_compare` over a real
  three-document store and asserts the *serialised* payload holds nothing of
  the other owner — after first asserting that it did before trimming.

## 2026-10-06 — milestone 21 planned: what else assumed there was one person

- **Planned [`milestone-21.md`](milestone-21.md), ₹0 to plan.** Milestone 20
  closed the same day; writing down what it left behind found two defects, and
  both are from this week rather than inherited.
- **`/ann/compare` hands out other people's text**, and routing it through
  `ScopedHost` would not fix it: `passages` is a mapping keyed by *chunk* id
  whose values carry no `document_id`, and `trim()` only drops a list entry
  with that field. Reproduced against a running server — asking as `ada`
  returned grace's chunk verbatim. The finding is not a missed endpoint; it is
  that deny-by-default only denies the shapes it recognises, while `scope.py`
  names `kb_ann_compare` in its own docstring as covered.
- **`/ingest` lets any authenticated user overwrite any other's document.**
  Ids pass straight through and `_store` clears a document's chunks first.
  Reproduced: grace replaced `upload:ada:notes`, the call returned success, and
  ada's own scoped listing now serves grace's text under ada's title. Milestone
  20 item 1's collision again, deliberate instead of accidental, and worse —
  the victim cites the forgery as their own.
- **The limiter and the cap still count one person**, which M20 deferred by
  name. The limiter keys on client IP, so one NAT shares a bucket and the
  authenticated name is ignored; the daily cap is one global figure, so the
  first user to spend it silences everybody until 00:00 UTC. A design choice,
  so the milestone pre-registers behaviour rather than a number.
- **Recorded while writing it:** every number in `learning/` is an unscoped
  number. `eval/harness.py` builds a `KnowledgeBase` directly and never crosses
  the host, so no eval run would catch a scoping bug. Correct — the scope is a
  boundary, not a retrieval change — but it means tests are the only guard.
- Item 3 is the VM trip, ≈₹2, carrying 0.8.2/0.8.3/0.8.4 and the M19 key
  rotation. It succeeds only if two real `basic_auth` users upload the same
  filename from the public URL and both survive, each seeing only their own.

## 2026-10-06 — the listing was the leak (0.8.4), and milestone 20 closes

- **Milestone 20 item 4, shipped: every result is trimmed to what the asker
  may see.** Item 2's measurement said A's retrieval holds up; reading the
  code to write that up said the retrieval filter was never the hard part.
  `kb_list` returns every document's title, overview and opening 240
  characters, so under one shared collection a tenant asking "what do my
  documents cover?" was handed everybody's.
- **The filter sits above the tool boundary and below the model**, in
  `mcp_server/scope.py`. It cannot go into the knowledge base: anything an MCP
  tool accepts appears in its discovered schema, and the milestone's hard
  invariant is that the model can never name a corpus — otherwise a sentence
  inside an uploaded PDF can. It cannot go into the subprocess either without
  one process per owner, which is arm B. So the knowledge base stays
  owner-agnostic and the host trims on the way out.
- **Deny by default**, like item 3's refusal: it trims *anything* in *any*
  result carrying a `document_id` the asker may not see, rather than naming
  the tools that leak. `kb_ann_compare` returns passages too.
- **A deny-list, not an allow-list.** A document is visible unless it is an
  upload naming somebody else, so the corpus the operator ingested stays
  everybody's — an allow-list would have hidden every shared document from
  every user. `shared` is scoped like any other name, or any tenant could read
  any other's uploads by deleting one header.
- **`kb_stats` is recomputed, not trimmed.** Telling someone the store holds
  1,660 chunks when they can search 52 is a wrong answer before it is a leak,
  and it is the number the UI prints. Derived from the scoped listing, so the
  knowledge base still needs no notion of an owner.
- **Scoping exposed a half-wired frontend.** It sent `X-Sextant-Client` on
  `/upload` only; once the server scoped `/stats` and `/query`, a browser would
  have stopped seeing its own uploads. One `sent()` helper now puts it on every
  request. Verified in a browser against a scratch store: four documents
  stored, the UI showed **2 documents · 2 chunks**, `ada` saw 2, no header saw 1.
- **Not closed, deliberately:** `collection_size` riding along on a search
  result — a count of the whole store, read by `agent.py` to tell the model
  "the knowledge base is empty" apart from "nothing matched". Recomputing it
  costs a listing per search; dropping it makes that message wrong.
- **Milestone 20 is closed**, all four items, ₹0 end to end. Nothing deployed.

## 2026-10-06 — a name is worth what set it (0.8.3)

- **Milestone 20 item 3, shipped: identity arrives from the transport.**
  Caddy's `basic_auth` grew three slots, and `reverse_proxy` forwards
  `X-Sextant-User {http.auth.user.id}` — the name of whoever actually
  authenticated — beside `X-Sextant-Proxy-Auth`, the shared secret that proves
  this proxy is what set it. `identity.py` believes the first only alongside
  the second, compared constant-time. Precedence: authenticated name, then the
  browser's own id, then `shared`.
- **An unproven name is a 403, in middleware.** The pre-registered rule was
  that this lands only with a test refusing a client-supplied identity header;
  it refuses the whole request, not just the name, and nothing is stored under
  anybody. Middleware rather than per-route so a route added later inherits the
  refusal instead of having to remember it — and declared inside the
  request-tagging middleware so a refusal still carries a request id.
- **Three Caddy facts checked against a real Caddy, none assumed.** `caddy
  validate` accepts the file with the optional user slots empty (an unset
  `{$VAR}` is substituted before tokenising, so the line becomes whitespace).
  `caddy adapt` shows both headers as `set`, not append. A live two-user proxy
  in front of a header-echoing server rewrote a request that authenticated as
  `ada` while carrying `X-Sextant-User: grace` so the backend saw `ada`.
- **A fourth probe changed the design.** With `SEXTANT_PROXY_SECRET` unset,
  Caddy forwards the name anyway, with an *empty* proof — so the first deploy
  of this tree onto a box without the secret refuses every request. Kept rather
  than softened: ignoring an unprovable name would turn deleting one `.env`
  line into every user silently collapsing into one namespace, which is item
  1's collision back with no symptom. The 403 names the missing variable.
  **`SEXTANT_PROXY_SECRET` is a deploy prerequisite**, like 0.8.1's rename.
- **The seam nothing can test end to end is pinned by string.**
  `tests/test_deploy_config.py` asserts the Caddyfile's header names are the
  constants `identity.py` declares; rename one in Python and every Python test
  still passes while the box quietly loses its identities.

## 2026-10-06 — a corpus is a filter, and the filter was never the hard part

- **Milestone 20 item 2, decided: A — one collection, filtered.** Full note
  [`../learning/multi-corpus.md`](../learning/multi-corpus.md), harness
  `eval/tenancy.py`. At a **3.1%** tenant share -- smaller than the rule asked
  about -- A reaches recall@5 0.9727 against collection-per-owner's 0.9818, a
  gap of +0.0091 inside the 0.02 tolerance, and *beats* it on hit@1 (0.9455 vs
  0.9273).
- **The rule passed and could not have failed, which is the real result.**
  Filtering removes only documents the owner does not have, so it never
  demotes one they do -- their answer keeps its order and moves up. A can lose
  a question in exactly one way: the answer falling outside the budget in the
  global ranking. Measured, the tenant's own answer sits at global rank **1**
  (median; max 3 with the per-document cap, 14 without). There was nothing for
  a bigger budget to recover, which is why every over-fetch column is
  identical. The milestone's arithmetic -- *10% share, so over-fetch 10x* --
  was about filling k slots, not about finding the answer.
- **Two facts that decide more than the table does.** The over-fetch budget
  does not exist past 30: both runs asked for 200 and got exactly 25, because
  `RERANK_DEPTH = 25` is fed by `CANDIDATES = 30`. And the filter need not be
  post-hoc at all -- the default dense backend is `chroma`, whose path is
  `collection.query(...)`, which takes a `where`, so the shortlist can hold 30
  of the *tenant's* chunks. What was measured is the pessimistic bound on A,
  and it passed. The BM25 half and the four hand-written ANN backends have no
  filter and keep the post-hoc behaviour.
- **The work A needs is not the filter -- it is the listing tools.** `kb_list`
  and `kb_stats` report the whole collection, so under A every tenant's
  document titles are handed to the model in its prompt. A leak, not a recall
  problem, and no retrieval experiment would have found it. Queued as item 4;
  it is a correctness bug the moment a second person has documents.
- **The first attempt was invalid and was thrown away.** A synthetic partition
  of `eval/corpus/`: 58 chunks, so an over-fetch of 200 returns the whole
  store; and 11 of its 17 labelled documents are chained into one component by
  questions labelling two at once, so the smallest achievable "10% owner" held
  **62%** -- the printed `share 0%-62%` is what gave it away. The golden set
  cannot describe a small tenant. The mixed store can without inventing one:
  the handbook's 52 chunks beside the survey's 1,608.
- **The arms differ in one thing by construction.** Arm B is the same chunks
  with the same embeddings, copied out of the mixed store rather than
  re-ingested -- re-ingesting would have regenerated the overviews and
  re-chunked, and either difference would have read as though it were about
  tenancy.
- **Not measured:** behaviour past ~25k chunks with many tenants, where a
  30-candidate shortlist may not contain a small tenant at all and
  `CANDIDATES` would have to grow with the tenant count. That is where B
  wins, and nothing here touches it.
- Cost ₹0 -- four local runs, ~20 minutes of laptop CPU, no model calls. The
  real store was never written to; the runs used a copy.

## 2026-10-06 — an upload belongs to someone (0.8.2)

- **Milestone 20 item 1.** Uploads were stored as `upload:<filename stem>`,
  which is global across the store, and `_store` clears a document's existing
  chunks before writing its new ones. Both are right alone -- a re-ingest
  *should* be a replacement -- and together they meant two people behind the
  one shared Basic-auth password who each uploaded `notes.pdf` destroyed each
  other's chunks, with `/upload` answering success and no symptom but
  citations that stopped appearing. The id is now `upload:<owner>:<stem>`.
- **The owner comes from the transport, not the payload.** `/upload` reads
  `X-Sextant-Client`, which the frontend sets from a random per-browser id
  kept in localStorage; anything that sends no header -- the CLI, curl, the
  eval harness, a browser with storage switched off -- lands in
  `upload:shared:<stem>`, which is exactly the old behaviour. So the fix is
  invisible to every non-browser caller.
- **It is namespacing, and `mcp_server/identity.py` says so in the file.** The
  header is untrusted by construction: anything can send it, so an owner is a
  name people pick, not one they prove, and one owner's chunks are still
  returned by another's search. Nothing was hidden, because hiding is item 2
  and it has a measurement attached. The trusted source -- Caddy forwarding
  `{http.auth.user.id}` -- is item 3, and the module deliberately does **not**
  read a proxy header yet: reading one before anything sets it would let any
  caller claim any identity by typing it.
- **Both halves are pinned at the store, not only on the id.** Two owners
  uploading `notes.md` keep their chunks and both stay findable by search; the
  same owner re-uploading still collapses a many-chunk document to one with
  the old text gone from the index. A fix that only separated the two people
  would have broken the replacement the stable id was for. The owner is
  sanitised on the way in: it reaches a document id and from there a chunk id
  (`<document_id>#<n>`), so an owner carrying `:` or `#` could otherwise name
  a document that is not theirs.
- **The old ids: a documented one-way break, no migration.** A store written
  before 0.8.2 keeps its `upload:<stem>` documents -- searchable, and
  `sextant-forget` still removes them -- but a re-upload lands beside them
  rather than replacing them. The deployed store should hold none: the
  2026-09-27 re-ingest rebuilt it from `/data/corpus` through the CLI, whose
  ids are bare stems, and dropped the one `upload:` document it had. To be
  confirmed with `kb_list` on the next trip rather than assumed.
- **Found while fixing it:** the test rate limiter is module-level state keyed
  on client IP, and every API test arrives as the same `testclient`. Adding
  two tests 429'd an unrelated one, and the failure pointed at the wrong file.
  The `client` fixture resets it now, so test order stops mattering.
- **Verified in the browser, not only in tests**, because the frontend half
  has none: `clientId()` returned `bmuwdv257cib2ds2z`, stable and persisted;
  the real `uploadFiles` posted a real file to the real server on `:8100`
  with `VITE_MOCK=0`; the store held
  `upload:bmuwdv257cib2ds2z:ownership-check`. Removed afterwards -- the local
  store is back to 22 documents / 1,660 chunks.
- Gate green: 449 passed, mypy clean on 58 files, ruff clean, frontend builds.
- Cost ₹0 -- local, no VM, no model calls. Not deployed; it rides the next
  trip with the key rotation. Frontend bundle 186.8 -> 186.9 kB gzip.

## 2026-10-06 — milestone 20 planned, and "one corpus per deployment" turns out to hide a live defect

- **Milestone 20 is planned, not started** ([`milestone-20.md`](milestone-20.md)).
  The candidate line said *"a hosted version needs `category` to mean a
  person."* Reading the code, that is three questions of different sizes --
  isolation (a retrieval question, measurable), identity (nothing in the repo
  answers it), concurrency (already `milestone-15.md`'s decided-against) --
  and they are not in that order.
- **A defect found while planning, live on the deployed box today.** Upload
  ids are `upload:<filename stem>`, global across the store
  (`mcp_server/uploads.py`), and since 2026-09-25 `_store` clears a document's
  existing chunks before writing new ones -- correct on its own, and the right
  behaviour for a re-ingest. Together: two people behind the shared Basic-auth
  password who both upload `notes.pdf` destroy each other's chunks, with
  `/upload` returning success and no symptom but citations that stop
  appearing. Everyone behind one password is already a tenant in the only
  sense that matters. The fix is item 1 and stands alone, whatever the rest of
  the milestone decides.
- **The measurable question is isolation, and the rule is pre-registered.**
  `search()` has no filter parameter and the dense ANN index is built once
  over every chunk, so a metadata filter can only post-filter -- `k` in, fewer
  than `k` out, and the over-fetch needed grows as a tenant's share of the
  corpus shrinks. A collection per corpus is today's pipeline over a smaller
  store, so its recall needs no measuring; its cost is ~180 MB of models per
  corpus, because `get_embedder()` is not cached and each `KnowledgeBase`
  builds its own cross-encoder too. Rule: the filter is accepted only if at a
  10% corpus share with a 10x k over-fetch budget it reaches the
  collection-per-corpus hit@5 within 0.02.
- **One invariant that is not up for measurement**: the corpus must never be a
  tool argument. Tool schemas are discovered and handed straight to the model,
  so a `kb_search(corpus=...)` lets a sentence inside an uploaded PDF read
  another person's corpus. Isolation is enforced below the tool boundary.
- **Identity is scoped down on purpose.** Caddy's `basic_auth` takes more than
  one user and exposes `{http.auth.user.id}` for `reverse_proxy` to forward,
  so identity can arrive from the transport rather than from the client or the
  model -- which is what the invariant above requires anyway. Public signup,
  OAuth and password reset are written down as out of scope with that reason,
  not omitted.
- Cost: ₹0. No VM, no model calls; the measurement runs on `sextant-eval`,
  which does not spend.

## 2026-09-28 — the box is on the current tree, and a VM left running cost Rs703

- **Milestone 19 item 3, two of three jobs.** The box's `.env` was rewritten
  onto `SEXTANT_*` **before** anything was built on it (backup kept as
  `.env.pre-0.8.1`), then the working tree was shipped and the stack rebuilt.
  The deployed UI is now the React 19 + TypeScript + Tailwind v4 + shadcn one,
  and the deployed code is 0.8.1 with no `AGENTICRAG_` fallback.
- **The rename is proven, not assumed.** `/health` reports
  `budget.budget_usd: 0.6` -- the cap is being read under its new name. Had
  the order been reversed, that field would read `0` and the box would have
  been uncapped. The api logs contain no `AGENTICRAG_*` line, which is
  `settings.legacy_warning()` saying the environment is clean.
- **Verified from inside the box, no DNS needed**: containers healthy; the
  served `assets/` carries `lab-*.js` (419 kB) and `command-palette-*.js`
  (19.6 kB) as separate chunks, which is the code-splitting the port
  introduced and proof the new bundle is live; `index-*.js` is 580,198 bytes,
  byte-identical in size to the local build; `PUBLIC_URL` baked correctly;
  Caddy's Let's Encrypt cert still in the `caddy_data` volume; the gate
  answers 401 without credentials.
- **Two live queries.** An unanswerable one (`per-document candidate cap`, a
  sextant concept the tracker corpus does not hold) correctly said so instead
  of inventing an answer. An answerable one (ByteTrack's two-pass association)
  came back with `bytetrack#summary` at **0.9994**, three valid citations and
  2 turns. $0.0086 total.
- **The key rotation did not happen.** The owner reports the exposed key is
  now wired into several places, so revoking it is not a one-line job; it
  waits on that work. The key exposed on 2026-09-23 is therefore still live.
- **Cost: Rs703, and almost none of it was the work.** The trip itself was
  ~20 minutes (~Rs2). The VM was then left RUNNING from 2026-09-28 00:06 to
  2026-10-03 12:37 -- **125.5 hours** -- because the session ended waiting on
  the key rotation and nothing parked the box. The daily cap is Rs50-100; this
  was ~Rs134/day for five days. Parked and the IP released on 2026-10-03.
  **The rule this earns: the box is parked in the same turn it is started.
  A trip that ends waiting on a human parks first and restarts later --
  restarting costs Rs2, waiting cost Rs700.**
- One pre-existing oddity, confirmed harmless: `docker compose` prints
  `The "ubyP" variable is not set` four times. That is compose's YAML
  interpolation pass reading `$ubyP` out of the bcrypt `BASIC_AUTH_HASH`. The
  container gets the raw value through `env_file: format: raw` -- checked, 60
  chars, `$2a$` prefix, and the gate returns 401 -- so the warning is noise,
  not damage.

## 2026-09-28 — every setting has one name again

- **The `AGENTICRAG_` environment fallback is gone** (0.8.1). It was kept
  through the 0.7 rename and the 0.8 CLI cut for one reason: the deployed
  box's `.env` used the old spelling, and removing the fallback would have
  dropped its budget cap, its CORS allowlist and its store path to defaults
  without saying a word.
- **What replaces it is louder than what it replaced.** `settings.getenv`
  reads `SEXTANT_*` and nothing else; `settings.legacy_warning()` scans the
  environment for pre-rename names and the agent server and the ingest CLI
  print it at startup — `AGENTICRAG_ANN_INDEX -> SEXTANT_ANN_INDEX`, with a
  count and the sentence that those settings are on their defaults. The
  failure mode the fallback guarded against is now a line on stderr instead
  of a silent default, which is the outcome the fallback was a proxy for.
- `mcp_host._FORWARDED_ENV` halves: it forwarded both spellings of seven
  knobs and now forwards seven names. `settings.env_names()` is deleted with
  its only caller.
- Three tests pin it: the old spelling is not read, a leftover is reported
  with the name to move it to, and a clean environment says nothing.
- **This is the local half of milestone 19 item 2**, done ahead of the VM
  trip so the trip is shorter. The order on the box matters and is fixed:
  rewrite `.env` onto `SEXTANT_*` *first*, then ship this tree and rebuild.
  Gate green — 431 tests, mypy 57 files, ruff, frontend build.

## 2026-09-27 — the redesigned UI is the UI

- **Milestone 19.** `ui-redesign/sextant` had been finished and unmerged since
  2026-09-13 under one instruction: *port only after review*. This was the
  review and the port. `frontend/` is now React 19 + TypeScript + Tailwind v4 +
  shadcn, replacing 747 lines of `App.jsx` and 1,952 lines of hand-written
  `App.css`.
- **The review was the work, not the copy.** The redesign was pinned to the
  2026-09-13 contract and four things had shipped after it: GFM tables in the
  answer renderer, Markdown export of a conversation, the `sextant.*` storage
  keys with their one-time migration, and the composer that grows one line to
  six. All four were closed before the port landed; porting without them would
  have been a silent feature regression, which is the one way a redesign that
  looks better is worse.
- **Three more found by running it, not reading it**: the onboarding card still
  named `agenticrag-ingest`, deleted in 0.8; the new tracked `.env.development`
  outranked the developer's gitignored `.env.local` and pointed the UI at the
  wrong port; and the mock never rendered a table, so the construct would have
  gone unseen in design work.
- **Bundle: 61.5 kB → 186.8 kB gzip, 3.0×.** Lazy-loading the Index Lab moved
  Recharts into its own 123.4 kB chunk (315.3 → 192.7) and the ⌘K palette took
  another 6. The pre-registered budget was 120 kB and was missed; the rule said
  record it and land the port, so that is what happened. What is left is React,
  Radix, Motion and the shadcn primitives — the design system that was chosen.
- Not deployed. That needs a VM trip, which should carry the `.env` rewrite,
  the `AGENTICRAG_` fallback removal and the key rotation with it.

## 2026-09-27 — the deployed store is on the current pipeline

- **Milestone 18 item 1 shipped.** The VM's store was written 2026-09-15,
  three milestones behind: before table chunking, before the PyMuPDF
  extractor, before the per-document cap, and with no overviews at all. The
  box was also still running the pre-2026-09-25 `_store`, so the re-ingest
  was shipped and rebuilt first — running it on the old image is the exact
  upsert case that leaves stale chunks searchable.
- **61 chunks / 22 documents → 79 chunks / 21 documents, 21 overviews.**
  Every document was re-chunked (`config-reference` 3 → 10 on the table
  chunker, `kalman-filter` 4 → 5) and every one got an overview, the first
  time the deployed store has had them. Chunk ids verified contiguous per
  document: no stale leftovers, which is the fix doing its job.
- **The résumé is out.** `sextant-forget -y upload:Rushikesh_Hulage_Resume_Rubrik`
  removed its nine chunks; the store is now the 21-document corpus only.
- One live query verified against the rebuilt store through the API, and the
  overview chunk (`bytetrack#summary`) took rank 1 — the thing the deployed
  store could not do before today.
- `/data/chroma-backup-2026-09-27.tgz` (334K) holds the pre-ingest store.
- **₹8 total**: ~20 minutes of VM (≈₹2) plus 21 overviews and one query
  (~$0.07, ≈₹6). VM stopped, access config deleted, static IP released
  again; no DNS record was created, so there is none to remove.

## 2026-09-25 — a re-ingest was not a replacement

- **Found while preparing the deployed re-ingest, and it would have
  corrupted it.** Chunk ids are `<document>#<n>` and `_store` upserted them,
  so a document whose chunk count fell left the surplus behind. Measured on
  a real store: a document went from eleven chunks to one, and the ten
  chunks of deleted text stayed embedded and took the top three hits for
  their own subject. The VM re-ingest re-chunks every document with a
  different chunker, which is exactly the trigger. `_store` now clears each
  document's existing chunks before writing its new ones, and only the
  documents being written are touched.
- **`sextant-forget`** — removes a document and all its chunks, overview
  included. `--list` to find ids, a confirmation by default, `-y` for
  `docker compose exec -T`. A command, never an MCP tool: the model is
  offered read tools only, and mounting "search my notes" must not also
  grant "delete my notes". This is how the résumé leaves the deployed store.
- 12 tests, including the eleven-chunks-to-one regression.

## 2026-09-24 — milestone 18 opens, 0.8

- **Milestone 17 closed, 18 planned.** The plan turned up the thing that
  was never on a list: the deployed store was written 2026-09-15, before
  table chunking, the PyMuPDF extractor and the per-document cap. The
  re-ingest is item 1 and waits on a go-ahead — it needs the VM up.
  `planning/README.md` was two milestones stale and is now true.
- **Summaries are the default when a key resolves.** They were opt-in for
  exactly one reason — 21 overview chunks crowded the graded slots and cost
  dense recall@5 0.970 → 0.900 — and the cap took that back in full
  (0.900 → 0.973). `sextant-ingest` summarises when `GEMINI_API_KEY` is
  there, `--no-summaries` says don't, `--summaries` says do and fails loudly
  if it cannot, and no key prints a line and stores text. A model failure
  under the default degrades to text for the rest of the run instead of
  aborting it. No new measurement: the numbers were already taken, and both
  baselines are untouched.
- **0.8.** The four `agenticrag-*` command aliases are gone, one release
  after the rename as promised. The `AGENTICRAG_` *environment* prefix
  stays — the deployed `.env` still uses it, and dropping the fallback
  would silently reset the box's daily budget cap.

## 2026-09-23

- **Composer fix deployed — and with it the whole of M17** (≈₹4 of VM
  time) — the VM had been parked since 2026-09-17 and was still serving a
  pre-`kb_list` image, so shipping the compact composer carried `kb_list`,
  sub-floor ordering, the floor-fallback knob, cached-token reporting and
  the table/export work with it. A fresh static IP was reserved and
  attached, DNS repointed, the working tree shipped and both images
  rebuilt on the box; the key and the daily cap were replaced in the VM's
  `.env` by hand. Verified: TLS valid on the new address, Basic-auth gate
  returns 401, `/health` reports `budget_usd: 0.6` and offers
  `kb_search, kb_stats, kb_list`, and one live query answered from the
  corpus with a citation in two turns ($0.002). Store on `/data` untouched
  (22 documents) and still ingested under the pre-table-chunking pipeline —
  a re-ingest is ₹0 and not yet run.

- **Floor fallback as a cost feature measured, candidate closed** ($0.25)
  — all 55 answerable handbook questions, both arms, judged on
  flash-lite. The fallback is safe (false abstention 1 → 0, faithfulness
  0.936 → 0.960, citations valid throughout) and it fired on **one**
  question: the pre-registered exposure clause failed, and every
  set-level number that moved is one-run nondeterminism (40 of 55
  questions asked a different query between arms). `SEXTANT_FLOOR_FALLBACK`
  stays `none` and the candidate leaves the queue. The agent harness now
  records `below_floor` on every search and counts it in the grade, so
  the exposure number comes out of the record instead of a replay script.
  `learning/floor-fallback-cost.md`.

## 2026-09-20

- **Prompt caching measured, no knob** ($0.027) — implicit caching never
  fires on the agent's 1,410-token prefix; an explicit cache is accepted
  and saves 40% gross per question, 28% net of storage at 5 queries/hour
  (rule: 30%). `usage.cached_tokens` and the cached rate in `pricing.py`
  ship. `learning/prompt-caching.md`.
- **Floor fallback measured, not shipped** ($0.12) — returning the dense
  order when nothing clears 0.01, marked `below_floor`, does not help the
  answerable questions it was built for (q48 is phrasing luck at the floor
  either way; the dense order picks the wrong config chunk), so by the
  pre-registered rule the knob stays `none`. What it did: 15/15
  unanswerable still declined and the loop stopped flailing on them —
  searches 2.9 → 1.2, cost halved — queued as its own claim. The agent
  harness gained `--unanswerable` and `--judge` (answers graded in the
  same run), `SEXTANT_JUDGE_MODEL`, and the trace shows a below-floor
  result. `learning/floor-fallback.md`.
- **Sub-floor ordering by dense cosine shipped** (₹0) — chunks the
  cross-encoder scores under the 0.01 floor are ordered by dense
  similarity instead of fusion noise; handbook rerank recall@5 0.964 →
  0.982, hit@1 0.909 → 0.927 (q47, q48, g03), survey unchanged, nothing
  above the floor moves. Baselines regenerated. The agent still filters
  at 0.01, so its answers are unchanged. `learning/subfloor-order.md`.
- **HyDE measured, decided against** ($0.010) — hypothetical-answer
  embedding hurts dense on both sets, is erased by the 25-deep rerank
  pool, and breaks the abstention floor when it replaces the question
  (unanswerable max 0.00 → 0.70 on the survey). `learning/hyde.md`.
- **`kb_list` measured and its prompt bullet shipped** ($0.034, two agent
  runs) — the model lists first on 4/5 global questions and 3/3 starters
  and names every expected document; the "which of my documents cover X"
  phrasing needed one added sentence. Agent harness records the tool
  sequence and grades listings by `named`. `learning/kb-list.md`.
- Repo public; new Gemini key under a ₹500/month prepaid cap.

## 2026-09-19

- **IVF_HNSW at 1M** (learning §9 item 6, ₹0, ~50 min CPU) — HNSW over
  65k centroids returns 99% of brute force's cells at a quarter of the
  coarse cost; whole query 1.6–1.8× faster, not the 2× claimed, because
  the coarse step was 45% of the query, not most of it. 65k cells at 1M
  costs 0.05 recall against 4,096. Nothing ships. `learning/ivf-hnsw-1m.md`.
- **IVF-PQ at 100k** (learning §9 item 5, ₹0, ~45 min CPU) — latency
  parity with flat at ≈100k but recall stalls at 0.73 under `nprobe`;
  `oversample` 32–64 lifts it to 0.91–0.99, so that is the dial at scale.
  HNSW beats flat from ≈25k at recall 1.0. Nothing ships.
  `learning/ivfpq-100k.md`.
- **`kb_list` tool** — every document with title, size, overview (when
  summarised) and opening lines; offered to the agent for "what do my
  documents cover?" questions, which no search answers. Built and
  verified over stdio; agent-level measurement waits on a key.

## 2026-09-17

- **Per-document candidate cap** shipped as default 2 — dense recall@5
  +0.018 (CI store) to +0.073 (stores with summaries), rerank unchanged,
  both baselines regenerated. Three rounds: hard cap lost a survey page,
  score guard fixed it, restricted to modes whose score is a relevance.
  `learning/candidate-cap.md`. Milestone 17 opened.
- **Markdown tables render** in answers (`Answer.jsx`, one block added);
  **Export as Markdown** in the palette (`frontend/src/export.js`).
- **Static IP released** — ₹22 day on a stopped VM traced to it. Parked
  cost now disks only (~₹270/mo). `deploy.sh start` refuses without an
  address and prints the reattach commands.
- Gemini key deleted by the owner; model-backed paths off until a new one.

## 2026-09-16 — Milestone 16, five experiments, $0.21

- **Exp 5, summary chunks** — opt-in `sextant-ingest --summaries`; global
  hit@1 0.6 → 1.0 under rerank, cost dense recall (fixed 09-17).
- **Exp 2, agent-level eval** — `sextant-eval-agent`; the loop did not
  decompose multi-hop questions (0.722); one prompt bullet → 0.778;
  last-turn note replaces the tool-mode cap that did not work.
- **Exp 3, chunk size** — 200 stays; `SEXTANT_CHUNK_TOKENS` knob.
- **PDF extraction** moved to PyMuPDF (lines rebuilt from span baselines).
- **Exp 4, embedder swap** — bge-small measured, opt-in
  `SEXTANT_EMBEDDER`.
- **Exp 1, table-aware chunking** — shipped; survey rerank hit@1
  0.818 → 0.909.

## 2026-09-15 — Milestone 15, live

- Milestone 16 planned. Compact composer. Go-live proof written.
- Park/unpark from the laptop; non-root container; uptime runbook.
- README made true through M15; `CLAUDE.md` added.
- Reranker question settled on a 1,602-chunk store — it stays.
- Package, CLIs and settings renamed to `sextant`.
- **Live** at `agenticrag.hulage.in` behind the Basic-auth gate; VM run on
  demand.

## 2026-09-13 / 14 — the rebuild

- Rebuilt as an MCP-native agentic RAG with measured retrieval (one
  commit, phases 0–14). `learning/` and `planning/` split out.

## Phases 0–14, in one table

| Phase | What |
| --- | --- |
| 0–8 | Foundation → MCP server → agent loop → hybrid retrieval → eval harness → hardening → interface → Gemini port |
| 9–12 | Index Lab: flat / HNSW / IVF-PQ from scratch, FAISS reference, two-stage rerank, live `ANN_INDEX` switch |
| 13 | Production deploy: prod compose, Caddy edge, preflight, GCP provisioned |
| 14 | Product-grade UI: ⌘K palette, shortcuts, empty states, onboarding, skeletons, toasts |
