# Changelog

## 2.7.0 — 2026-12-07 — loop economy playbook

Three moves for making review loops converge faster and cheaper, written
into the skills as **recommendations the editor makes to you, never rules
that apply themselves**. Each one reaches you through a decision point that
already exists. There are no runner changes, no new card types and no
schema bump. Plan: `docs/archive/loop-economy-playbook-2026-12-04.md`.

- **Lens skip (both skills), guidance only.** Once a lens has approved on
  two consecutive passes, the editor may suggest leaving it out for a pass
  or two using the existing `--lenses` flag: ask first and get a clear yes,
  check before every narrowed pass that nothing in the lens's area has
  changed (when unsure, use normal selection), and run a normal-selection
  pass before recommending Converge. Each checkpoint also checks
  **coverage first**: after a pass that left out a normally selected lens,
  the recommendation is "Continue with normal selection", naming the lens.
- **Accepted risk with a follow-up (iterate-review).** Deferring a finding
  to a follow-up ticket *is* an ordinary accepted risk,
  `accepted-risk (AR-<n>, follow-up <ref>)`, under the same lifecycle,
  confirmation card and Converge gate. The disposition carries a drafted
  ticket (title, repro, scope `XS`/`S`) and a reference, and the existing
  card shows them. The skill never files tickets; the project's own
  instructions or skills do.
- **Size note (iterate-review).** The first time a pass reviews more than
  3,000 lines, the checkpoint hand-back opens with a note recommending a
  split into phases (Abort, then `/create-plan`). It's given once per
  review, and loop mode hands back so the human sees it. Evidence: across
  357 review logs, loops whose pass-1 diff was 1–3k lines ran 6+ passes 14%
  of the time; at 3–5k it was 28%, and at 5k+ 24%.

Also: Continue now recaptures the scoped diff before every pass. Checks: a
few parity rules (one scoped to each skill's checkpoint step),
`tools/check-loop-economy.py` for the iterate-review-only commitments, and
worked examples `examples/merge/07-…` and `08-…`.

**Review, and a trim.** Phase 0's iterate-review ran 19 passes and was
converged by the owner's override over a REVISE. The review found real
problems early (notably that a checkpoint could recommend Converge right
after a narrowed pass). After that, the editor folded nearly every finding
and added rules for crash windows and rare coincidences, until the playbook
was about four times the length of its ideas. Before merge it was cut back
to guidance: options and the experience behind them, for an agent trusted
to handle the cases nobody listed. The four accepted risks confirmed during
the review (AR-1 to AR-4) concerned rules the trim removed or behavior that
predates this release. One further review pass on the trimmed text, told
that edge-case rules were out of scope, returned nine small fixes
(contradictions and stale leftovers from the trim), all folded. Log:
`docs/archive/code-review-branch-kyle-loop-economy-impl.md`.

## 2.6.2 — 2026-12-03 — reviewer model moved to gpt-6.2-sol

Both runners now pass `-m gpt-6.2-sol` (`CODEX_MODEL` in
`bin/runner_shared.py`). Verified on **Codex 0.173.0**, which lists the
model; older releases were not checked. Reasoning effort still comes from
`~/.codex/config.toml`.

**Why: the 2.6.1 known-answer A/B, rerun.** The same 5,497-line diff, intent,
three forced lenses (senior-dev, security, qa) and effort `high` as 2.6.1, on
the same Team account, Codex 0.173.0, both arms run back to back on
2026-12-03 with no other Codex work in either window. The incumbent was
rerun too, so the two arms differ only in the model:

| | gpt-6.1-sol | gpt-6.2-sol |
|---|---|---|
| Known real findings caught | 5 of 7 | 5 of 7 (a different five) |
| Known false positive raised | no | no |
| Further real defect (copy reads after commit) | yes | yes |
| Wall time | 157 s | 90 s |
| 5-hour window used | 11 points | about 1 point |
| Weekly window used | 1 point | 1 point |
| Tokens (three lenses) | ~0.81 M | ~0.33 M |

Each `gpt-6.2-sol` lens made one model call (about 108 k tokens: the diff and
prompt) and opened no repository files; two `gpt-6.1-sol` lenses used the
file tools and re-sent context across turns. 6.2 alone caught the tour step
whose target is missing; 6.1 alone caught the no-block banner persisting
through a reload. Both missed the "Matched" vs "Updated" label.

**Noise.** The 6.1 arm scored 4 of 7 and used 7 points on 2026-11-10, and
5 of 7 and 11 points today, so treat one run per model as indicative.
`used_percent` is whole points; the token counts are the steadier signal.
Watch the next real passes for misses that need context outside the diff,
since 6.2 did not read beyond it here.

**Correction (2026-12-04): large diffs cost more.** "About 1 point" above
held for that one 5,497-line pass. Across the sessions of 2026-12-03, on
large diffs (first call 120–250k tokens) a `gpt-6.2-sol` lens spent a median
1.47 M tokens over 7 tool calls, against 591 k tokens over 3 calls on
`gpt-6.1-sol`: about 2.5× the tokens per large-diff lens. Window cost per
token is about equal, so cost scales with how much each pass explores and
how many passes and lenses run. Don't read "~1 point per pass" as general.

## 2.6.1 — 2026-11-10 — reviewer model moved to gpt-6.1-sol

Both runners now pass `-m gpt-6.1-sol` (`CODEX_MODEL` in
`bin/runner_shared.py`); every trinity review from 2.5.1 until now ran on
`gpt-5.6-sol`. **Requires Codex 0.167.0 or later**: 0.157.0 does not list
`gpt-6.1-sol`. Reasoning effort still comes from `~/.codex/config.toml`.

**Why: a same-diff A/B, not a release note.** One pass of each model over
the same 5,497-line diff (a real branch's first review pass, whose findings
were later fixed or disputed, so the right answers were known), the same
intent, three lenses forced, effort `high`, same ChatGPT account, run
2 minutes apart:

| | gpt-5.6-sol | gpt-6.1-sol |
|---|---|---|
| Known real findings caught | 4 of 7 | the same 4 of 7 |
| Known false positive raised | no | no |
| Further real defect found | none | 1 (fixed in that branch's pass 2) |
| Wall time | 155 s | 176 s |
| 5-hour window used | 18% | 7% |
| Weekly window used | 3% | 1% |
| Tokens (three lenses) | ~1.94 M | ~0.58 M |

Per token `gpt-6.1-sol` cost about 30% more of the window; it was cheaper
per pass because it read far less (one `gpt-5.6-sol` lens alone took
1.72 M tokens). That makes the saving a property of how much each model
explores, so it will vary by diff: one run per model, and `used_percent`
is reported in whole points. Re-check the cost on the next real passes
(`rate_limits` in `~/.codex/sessions`) before treating it as settled.

## 2.6.0 — 2026-09-30 — review-diff exclusions

Plan: `docs/archive/review-diff-exclusions-2026-09-29.md` (design converged after 2
`iterate-plan` passes, 5 → 0 HIGH+MEDIUM, 5 findings, none fold-caused;
code review converged at pass 3 for Phase 0 and pass 8 for Phase 1, log
`docs/archive/code-review-branch-kyle-review-diff-exclusions.md`).
**Closes [issue #10](https://github.com/kaileconsulting/trinity-skills/issues/10).**

**The problem.** Every lens got the whole diff, "unchanged", and on long
branches that diff carried content the reviewer didn't need: the review's
own pass log (which it already receives as `=== PRIOR PASSES ===`), a
converged governing plan, and lockfiles no line-by-line reviewer can read.
Review practice was already excluding these by hand and noting it in the
pass header, with nothing written about what was safe to drop and nothing
stopping a production file from going with them. Excluding code from review
is a way of suppressing findings, so the point of this release is less the
savings than making every exclusion mechanical, bounded and visible.

**On the savings, honestly.** The cost figures that motivated issue #10
(25–50% of a 5-hour window per three-lens pass) were measured on
`gpt-6-astra`, before 2.5.1 pinned the reviewer to `gpt-5.6-sol`; most of
that cost was the model. What this release removes is the duplicated and
settled content, roughly 10–20% of per-lens input on plan-driven branches
(this branch's own passes excluded ~550 lines by hand out of 2,000–2,400).
`diff_lines` in each pass summary shows the removed volume; Codex's per-call
`used_percent` is the check on what it saved.

### Added (Phase 0 — the runner drops the pass log)

- **A strict `git diff` sectioner** in `iterate-review/bin/review_runner.py`
  (plan §0). Sections are split on `\n` only and kept or removed as raw
  text. Every source of a section's identity (the `diff --git` line,
  rename/copy lines, `---`/`+++`, `Binary files` markers) must agree, hunk
  line counts must match their headers, binary patches and no-newline
  markers are grammar-checked, and C-quoted paths decode strictly. If any
  section can't be identified exactly, nothing is excluded. It round-trips
  every non-merge commit in this repo's history byte for byte (465 diffs:
  plain, with rename/copy detection, and with binary patches).
- **Pass-log self-exclusion** on every `run-pass` / `run-lens`: a section is
  dropped only when every endpoint that exists is the log, and only the
  literal default slot `docs/reviews/code-review-<scope-tag>.md` is
  trusted (a `--log-path` override or a symlinked slot excludes nothing).
  A rename or copy crossing the log's boundary stays reviewed, whole.
- **Original vs reviewed diff** (§3): lens selection reads the original, so
  an exclusion never trims a lens; only composition reads the reviewed one.
- **Disclosure** (§4): `pass-N.summary.json` gains `excluded` and
  `diff_lines {original, reviewed}`, merged before the atomic write through
  a new optional `extra` argument to the shared `publish_summary()`
  (byte-identical in both skills; iterate-plan never passes it, and its
  summary is pinned to the core fields). A diff that exclusions empty
  creates no pass and lists what was removed on stderr. SKILL.md step 9's
  "unchanged" rule now reads "unchanged except for runner-applied
  exclusions", step 12's `Scope:` line carries them, and a Hard rule says
  no path leaves the reviewed diff except through the runner.

### Hardened (Phase 0's 3-pass review — APPROVE×3 at pass 3)

HIGH+MEDIUM 4 → 1 → 0, five HIGH findings, all incorporated, none
fold-caused; no card fired. The first review on the 2.5.1 pin: ~30% of one
5-hour window and ~5% weekly for all three passes.
- **The parser trusted what it should have checked**: a `Binary files`
  line naming other paths, a rename mixed with a new-file mode, content
  hidden in a binary patch or a stray `\` line, a blank line before the
  first section. Each now fails closed.
- **`--log-path` was an exclusion primitive** (pass 1), and then **a
  symlinked default slot** was one too (pass 2): identity is now the
  lexical slot, used only when it resolves to itself.

### Added (Phase 1 — classed exclusions, by the editor)

- **`--exclude <class>:<path-or-glob>`** (repeatable) on `run-pass` and
  `run-lens`, applied by `apply_exclusions()`. Two classes:
  `governing-plan` (exactly the path on the intent's single
  `Governing-plan:` line, and a regular non-executable `.md` file, git mode
  100644) and `generated` (production allowed, but every path needs a
  non-empty plain-text `- <path>: <audited property>` entry in the intent's
  single `=== EXCLUDED SUMMARY ===` block, copied into `excluded[].audit`
  and the pass header). The checks are presence checks: whether the audit
  happened is the editor's responsibility, made visible.
- **Refusal is fail-closed and happens before any Codex call**: an unknown
  class, a spec matching nothing, a failed class rule, or a diff that can't
  be sectioned exactly exits non-zero and creates no pass. The first
  matching spec decides a section; a rename/copy with only one endpoint in
  a class is kept with a warning, never refused.
- **Plain paths and plain audit text only**: printable ASCII without
  backtick (paths also without backslash, double quote or `: `); anything
  else stays in review.
- **`review_runner.disclosure()`** renders each exclusion one way for the
  pass header and stderr: path and audit as code spans (so nothing renders
  as markdown or HTML), renames as `` `old` → `new` ``, and each
  `generated` endpoint's own audit.
- **The parser records git object modes** per endpoint (from `index`,
  `new file mode`, `old mode`/`new mode` lines), so a symlink, gitlink or
  executable file can't pass as a governing plan.
- **`tools/check-scope-classification.py` now pins SKILL.md step 3's
  prose** (segments and root doc names) to `tools/scope_classifier.py` in
  both directions, and the heuristic splits on git's `/` only.
- **Worked example** `examples/merge/06-lockfile-exclusion/`, from a real
  ResearchLogix Dependabot review, run and byte-compared by
  `tools/check-runners.py`. It also pins the §3 rule concretely: selecting
  on the reviewed diff would drop the `security` lens.

### Hardened (Phase 1's 5-pass review — APPROVE×3 at pass 8)

HIGH+MEDIUM 6 → 3 → 6 → 5 → 0 (passes 4–8 of one branch review; passes 1–3
were Phase 0). 21 findings, all incorporated, 3 of them by simplification;
6 fold-caused. The gate fired twice, and the review ended smaller than it
started: the fold after pass 6 removed more lines than it added.
- **Filename tricks kept coming** (passes 4–5): a backslash read as a
  separator, non-UTF-8 bytes collapsing two files into one, `: ` letting
  one audit entry cover two paths, control and bidi characters forging the
  disclosure. At the pass-5 checkpoint, with three components one pass
  short of a simplification card, Kyle chose to **narrow**: classed
  exclusion takes plain paths only. Path decoding is strict regardless.
- **The simplification card fired twice at pass 6.** A `docs` class had
  drawn HIGH findings on passes 4, 5 and 6, as "is this file
  documentation?" admitted tests, then `SECURITY.py`, then executable
  `.mdx` and symlinks (2 of 4 caused by earlier folds). Kyle chose
  **remove**: the class is gone, the governing plan is the one
  documentation file that can leave by name, and the path heuristic moved
  back to `tools/` since the runner no longer needs it. Audit text in the
  header had drawn HIGHs on the same three passes, most recently markdown
  forging a fake verdict; Kyle chose **narrow**: plain-text audits shown as
  code spans.
- Smaller folds: renames disclose both endpoints and both audits; a
  non-plain *unmatched* rename endpoint keeps the section instead of
  aborting; scope tags and paths end at `\Z`, not `$`; a governing plan
  named with `[brackets]` is exact, not a glob.
- Pass 7, on the simplified surface: the governing plan's mode is checked
  on each side of an in-place change (executable → 100644 no longer
  passes), and every mode source must agree; only git's canonical C
  escapes are accepted (`\544` would have aliased `d`); a path component
  padded with spaces is not plain; a two-endpoint `generated` change with
  a missing audit is refused rather than kept as a "crossing".
- Pass 8: APPROVE ×3 with one LOW (a crossing warning printed the rename
  endpoints in sorted order), folded without a confirming pass: it changes
  warning text only.

## 2.5.1 — 2026-09-30 — reviewer model pinned

Both runners now pass `-m gpt-5.6-sol` to every Codex call (`CODEX_MODEL`
in the shared `bin/runner_shared.py`). Until now the model was whatever
Codex defaulted to. Codex 0.157.0 (installed 2026-09-25) moved that default
to `gpt-6-astra`, which drew on the shared ChatGPT Plus usage window at
roughly 9× `gpt-5.6-sol`'s rate per input token (measured from
`~/.codex/sessions`; noisy, since the window is shared). That, not trinity
itself, is what made late-September reviews exhaust the window. Every
trinity review before that date ran on `gpt-5.6-sol`. Changing the model is
now a one-line, reviewable diff. Reasoning effort still comes from
`~/.codex/config.toml`.

## 2.5.0 — 2026-09-30 — the simplification gate

Plan: `docs/archive/simplification-gate-2026-09-28.md` (design converged after 5
`iterate-plan` passes, 5 → 3 → 3 → 2 → 0 HIGH+MEDIUM, 13 findings, 7 of
them fold-caused). **Closes
[issue #6](https://github.com/kaileconsulting/trinity-skills/issues/6)**,
whose data-gated revisit condition was met: 71 instrumented reviews in a
downstream repo, 408 findings annotated with `introduced_by_pass`, 37%
fold-caused.

**The failure mode.** When a loop keeps finding fault with the *same
component* pass after pass, each fold patching one more edge case, the
design is wrong, not the wording. The HIGH+MEDIUM stall guardrail can't see
it: every fold produces a new, distinct finding, so the count keeps moving.
In six September loops (8, 11, 12 and 16 passes among them) every escape
came from the human saying "stop refining and simplify" from outside the
loop. The two loops that ran under a written clustering rule (a repo
playbook paragraph adopted 2026-09-25) converged in 4 and 5 passes. This
release moves that rule into the skills.

**What was deliberately not built:** issue #6's original framing, a stop
condition on fold-provenance itself. Fold-caused findings are sometimes
load-bearing (v2.4.0's own review showed it), so provenance is shown on the
card as evidence and never used as a trigger.

### Added (Phase 0 — component tags + streak tracking, the data half)

- **Every merged finding carries `[component: <label>]`** beside
  `[introduced_by_pass: N]`, in both loop skills, under written labeling
  rules: same mechanism, same label, whatever the wording or lens; a
  replacement mechanism gets a new label; a label names a mechanism, never
  a location (file, hunk, D-number); retirement is explicit and persisted
  (`retired: <label> (<why>)`), while absence only resets.
- **A component streak**: consecutive completed passes on which a label
  draws at least one HIGH/MEDIUM merged finding. One observation per pass;
  LOW never counts; a `FAILED`-lens pass is skipped. The threshold (**3**)
  is a literal in each SKILL.md, because a copied install has no `tools/`.
- **`tools/cluster_tracker.py` + `tools/check-cluster-streak.py`**: a
  reference implementation of the counting semantics, in the pattern of
  `freeze_tracker.py`, fixture-tested down to the impersonation-c1b review
  end to end (cards at passes 5, 6, 7 and 10). The checker also asserts
  both SKILL.md threshold literals equal `CLUSTER_N`, with teeth tests.
- **State summaries move to `summary_schema: 2`**, additively: per pass
  `observation`, `components` (counts, not booleans), `streaks`, `retired`,
  `cards`. Schema-1 files still read. `tools/provenance-recipe.jq` reads
  both and adds `cluster_hits`, the card outcome mix, the `premature`
  false-positive rate and the pass counts of card-bearing runs, taking the
  threshold as `--arg n` rather than assuming it.

### Hardened (Phase 0's 2-pass review — APPROVE×3 at pass 2)

HIGH+MEDIUM 1 → 0. The one finding: the tracker accepted streak resets
only as card answers while the prose applied them to any fold. The fix
split outcomes into **mechanism events** (retire, replace: facts about the
code, recordable on any pass) and **card answers** (remove, narrow,
accept-risk, fold-once-more, split-plan). It also closed a gap the prose
had opened: an editor's own `accepted-risk` *proposal* would have reset a
streak and deferred the card with no human decision. Only a human's answer
on the card resets it now.

### Added (Phase 1 — the simplification card)

- **The simplification card, the sixth named human-judgment moment in both
  skills.** It fires at fold time, before the first fold on a label whose
  candidate streak (committed record + this pass) reaches 3, and pauses
  that label's fold and the loop until answered. It fires again on every
  further pass after *fold once more*. Checkpoint lifecycle events never
  count as observations.
- **Required content, or the card is malformed and not presented**: the
  streak's findings with pass, lens, severity and fold-provenance; and,
  for **every** simplification option offered, the guarantee lost, the
  layer that still covers it (or "none"), and a per-finding accounting of
  what *that* operation resolves.
- **Mandatory options**: *remove the mechanism* on every card (recommended
  or first alternative) and *fold once more* on every card, **never
  recommended**. The escape-hatch slot is *accept the risk* in
  `iterate-review` (omitted on trust-boundary code) and *split the plan* in
  `iterate-plan`.
- **Dispositions follow the chosen operation's persisted accounting, never
  as a batch**: resolved findings become `incorporated (by
  simplification)`; the rest keep their ordinary path and are never
  incorporated by association. *Split the plan* is a **scope transfer**:
  the resolution is recorded first, then findings are carried verbatim to
  the new plan's `## Carried findings`, then recorded `incorporated (moved
  to <stub>)` here.
- **A cluster section on the max-pass cap and stall hand-backs**: recent
  HIGH/MEDIUM findings grouped by component, labels side by side so drift
  is visible, and status lines for labels one pass from a card and for
  cards already answered.
- **The v2.4 reservation is lifted, in every copy**: component-based
  triggering is the only trigger, and provenance is card evidence and
  measurement only. `tools/check-parity.py` gains a **FORBIDDEN** check
  (phrases that must be absent) that pins the old wording's removal and
  the one deliberate asymmetry: split-the-plan exists only in
  `iterate-plan`.
- **iterate-plan abandons and reruns an interrupted pass.** Pass blocks
  carry `[IN PROGRESS]` until their last write (ported from
  `iterate-review`); Setup retags such a block `[ABORTED]` and starts a
  fresh pass, which is skipped for streak and stall accounting like a
  `FAILED`-lens pass. The plan is the reviewed artifact, so the rerun
  reviews whatever the interrupted folds left, and a pending card fires
  again from re-reported findings. Before this, a restart could silently
  bypass a pending card; every card type had quietly relied on a resume
  path that did not exist.
- Worked examples from two real reviews: the CSRF code review's sign-in
  bootstrap race, where the card fires at pass 3 recommending the removal
  the human actually chose (this release's dry read-through), and the CSRF
  plan review's SQL classifier, where the card fires at pass 6 against the
  real pass-10 removal, with a *split the plan* variant.

### Hardened (Phase 1's 4-pass review — APPROVE×3 at pass 6)

HIGH+MEDIUM 3 → 2 → 1 → 0 (passes 3–6 of one branch review; passes 1–2
were Phase 0). Of the 6 findings, 3 were fold-caused, all by this phase's
own earlier folds. Passes 5–6 ran with the plan doc, the review log and the
Phase 2 docs excluded from the diff by hand (the practice
[issue #10](https://github.com/kaileconsulting/trinity-skills/issues/10)
will build in), after two passes were lost to the reviewer's usage limit.
- **The split-the-plan outcome had no disposition** that let the loop
  resume, and then, once given one, **mutated both plans before recording
  the human's choice**. Now it is a scope transfer with the resolution
  written first. Both came from folds (passes 3 and 4) and landed on the
  same label; `split-plan-outcome` reached a streak of 2, the gate
  measuring its own review.
- **The gate fired on its own review.** Plan-side resume drew HIGHs on
  passes 3, 4 and 5, each fold closing one hole and opening a smaller one:
  no resume path at all, then detection by pending slots (which miss a
  pass whose slots are full but whose checkpoint isn't), then the `[IN
  PROGRESS]` tag (which detects but can't recover corrections never
  written as pending). At pass 5 the simplification card fired on
  `plan-resume-entry` at streak 3, recommending **replace: abandon and
  rerun**. Kyle chose it, and the mechanism went away instead of taking a
  fourth patch.

## 2.4.0 — 2026-08-21 — fold-chaining fixes + proportionality parity

Plan: `docs/archive/trinity-v2-4-2026-08-21.md` (design converged after 3
`iterate-plan` passes; code converged after 7 `iterate-review` passes,
reviewed as one branch spanning both phases). **This is the revisit v2.3.0
deferred and never took up** — that plan scoped proportionality to
`iterate-review` only, reasoning "plan review hasn't shown the same churn —
revisit after Phase 3 evidence"; that reasoning was falsified within 48
hours by a 12-pass `iterate-plan` review where the architect lens returned
HIGH on 12 of 12 passes, every one structurally mandatory to fold. This
release is that revisit.

The other half comes from a 2026-08-21 doc-bot retrospective mining every
converged trinity loop in that repo (3 `iterate-plan` convergences / 23
passes; 19 `iterate-review` convergences / 108 passes): **fold-chaining, not
reviewer thoroughness, drove pass counts** — 29% of real application-code
defects (~48 of ~166) existed only because a previous fold created them, and
reviews with ≥6 fold-caused findings averaged 10.8 passes against 3.3 for
reviews with ≤1.

Two phases: five small, individually-evidenced fold-chaining fixes plus
fold-provenance instrumentation, with **no stop machinery** (Phase 0); and
the `iterate-plan` proportionality port (Phase 1).

### Added (Phase 0 — fold-chaining fixes + provenance instrumentation)

- **`create-plan`'s accepted-risk seeding prompt is now unconditional** on
  every scaffold, both plan types — previously conditional on the author
  volunteering a risk. Late seeding is unrecoverable (the provenance gate
  honors only register entries that predate the diff under review), so
  plan time is the last cheap moment and the prompt no longer depends on
  the author thinking to bring it up.
- **A two-item fold-time hygiene checklist in both loop skills**: a
  claims-vs-behavior sweep (shared) targeting the ~25–30 findings the retro
  attributed to a fix that left its own description — test name, docstring,
  log line, comment — lying; `iterate-plan` additionally carries a
  plan-only invariant walk across sections that restate the same rule
  (self-diagnosed 4× in one plan).
- **`iterate-review` classifies each diff production/non-production at
  setup** and defaults loop-mode's `--max-passes` to 3 for non-production
  (vs. 6 for production) — shipped as an explicit experiment with a
  recorded rollback condition, never presented as validated; an explicit
  `--max-passes=N` always wins, and budget exhaustion is a checkpoint, not
  a silent termination.
- **`iterate-plan` freezes an open question after N=3 identical consecutive
  passes** (matching the precedent that justified dropping the PM lens
  after APPROVE×3) — a frozen question stays visible, reopens on any edit
  touching it or on genuinely new lens evidence, and is human-overridable
  in both directions at any checkpoint. `tools/freeze_tracker.py` is a
  fixture-tested reference implementation of the counting state machine.
- **Both skills record `introduced_by_pass` per finding** and a per-pass
  summary (`summary_schema: 1`: pass, verdict, H+M count, fold-caused
  count, disposition mix) in their existing state files, at Converge and
  Abort alike — the data half of
  [issue #6](https://github.com/kaileconsulting/trinity-skills/issues/6).
  **No stop machinery ships**: grep-verifiable that nothing consults the
  field for control flow. A shared `tools/provenance-recipe.jq` reproduces
  the retro's tallies across both skills' state files in one query.
- `tools/scope_classifier.py` + checker, `tools/freeze_tracker.py` +
  checker — reference-implementation-plus-fixture pairs for the two new
  editor-side control-flow rules, the same discipline `check-selection.py`
  established for lens routing.

### Hardened (Phase 0's 5-pass review — APPROVE×3 at pass 5)

HIGH+MEDIUM trajectory 4, 2, 2, 2, 0. Passes 2–5 (4 of 5) were **fully
fold-induced**, and every fold-caused finding was a real, load-bearing
defect — including one (a directory-depth bug in the scope classifier)
three independent lenses converged on in the same pass. Consistent with
the retro's own caveat and this release's non-goal: fold-induced findings
are sometimes load-bearing, not automatically noise, which is exactly why
no stop condition ships on the signal yet.

- A directory-depth bug in the root-document classification exception
  (`src/README.py` classified non-production, contradicting the
  "root-level only" design) that three lenses — senior-dev, security, and
  qa — independently caught in the same pass.
- The freeze streak's counting semantics needed three rounds of
  tightening: the first-answered-pass-becomes-baseline rule, the
  merged-per-pass-answer (not per-lens) comparison unit, and a disagreement
  resetting to *no* baseline (distinct from a `FAILED` lens's neutral
  skip, and distinct from an ordinary differing answer's immediate
  rebaseline).
- The non-convergence stall guardrail fired once, correctly flagged as a
  checkpoint rather than pushed through silently; Kyle confirmed Continue.

### Added (Phase 1 — proportionality machinery ported into `iterate-plan`)

- **`accepted-risk` disposition + full lifecycle**, ported near-verbatim
  from `iterate-review`: `AR-<n>` ids allocated in the plan's own
  HISTORICAL blocks (the plan is `iterate-plan`'s pass log, so it's the
  sole id allocator), `proposed` → `confirmed`/`rejected` → `reopened`,
  material-change-mints-new-id vs. posture-change-keeps-id
  disambiguation, the posture-dependency descriptor + sha256 digest
  (single- and multi-field, netstring-framed), and the three-consumer
  accounting table wired to `iterate-plan`'s own step-10 guardrails.
  Pushback criteria/anti-criteria transfer as-is, including the
  `PF-shipbar` trust-boundary exclusion.
- **Register-aware lens inputs, sourced from HEAD, never the working
  tree.** `bin/plan_runner.py` gains `resolve_register()`: reads
  `## Accepted risks` from `git show HEAD:docs/risk-posture.md` at the
  plan's repo root, resolving to one of four states — `loaded`,
  `confirmed_absent` (no register at HEAD, or none at all — a normal,
  valid state), `malformed` (duplicate `RR-` ids), `operational_failure`
  (no `HEAD` yet, unresolvable repo root, any other git failure) — never
  a silent fallback between them. `compose_input()` gains an additive
  `=== ACCEPTED RISKS ===` block, byte-identical-when-absent (golden-pinned
  both ways). `malformed`/`operational_failure` halt `run-pass`/`run-lens`
  before any lens ever runs; a new `--ignore-register` flag on both is the
  one human-directed way past that halt (never automatic — only after the
  human selects "proceed with no register" at the card), since register
  resolution is runner-side, unlike `iterate-review`'s editor-composed
  posture. `iterate-plan/reviewer-output.schema.json` gains an *optional*
  per-finding `register_ref` (optional, not required-nullable like
  `iterate-review`'s — the one schema-shape adaptation point).
- **Plan-shaping-fold escalation** — `iterate-plan`'s analog of
  `iterate-review`'s design-shaped-fold escalation: a fold that would
  materially alter approved scope (add/remove a phase, change
  Goals/Non-goals, move acceptance coverage between phases) halts at that
  finding with a decision card; ordinary clarifications fold normally.
  Classification happens before the fold; the pending card persists before
  any structural mutation.
- **Decision-card contract**, five total moments (accepted-risk
  confirmation, `needs_human` question, non-convergence stall, malformed
  or unavailable register source, plan-shaping-fold escalation) under the
  same two-phase pending/resolved persistence discipline `iterate-review`
  already uses, scoped to `iterate-plan`'s one-block-per-pass model — one
  new exception: the malformed/unavailable-register card is the one case
  where a HISTORICAL block opens before any lens has run.
- `tools/check-parity.py` extended with 18 new shared-rule checks for the
  lifecycle, accounting table, and card contract (60/60).

### Hardened (Phase 1's 7-pass review — APPROVE×3 at pass 7)

HIGH+MEDIUM trajectory 4, 1 (passes 6–7; the branch diff now spans both
phases per this skill's whole-branch v1 scope, so earlier passes reviewed
Phase 0 alone). Pass 7 was **fully fold-induced** — every finding traced
to pass 6's own fold not walking a rename through every restating section,
or a new mechanism arriving with coverage for one call site but not its
mirror — consistent with the retro's own caveat that fold-induced findings
are sometimes load-bearing, not automatically noise: one of pass 7's was a
genuine test-coverage gap, not vocabulary hygiene.

- **A documented card outcome ("proceed with no register") had no
  mechanism to realize it** — register resolution is runner-side, so a
  card alone can't skip it; added `--ignore-register`, human-directed only.
- **`resolve_register()` misclassified the exact case the whole
  dirty-worktree design exists for**: an untracked, never-committed
  `docs/risk-posture.md` — the freshly-seeded `create-plan` case — because
  git phrases that boundary differently from "never existed at any
  revision" (`exists on disk, but not in 'HEAD'` vs. `does not exist in
  'HEAD'`). Caught by the qa lens with an empirical repro against real git
  output; the existing dirty-worktree fixture only ever edited an
  already-committed register, so it never exercised this boundary.
- `--ignore-register`'s own two call sites (`run-pass`, `run-lens`) turned
  out to need independent test coverage — a regression isolated to
  `run-lens`'s copy could have stayed invisible behind every `run-pass`
  assertion.
- `tools/check-plan-runners.py` grew from 78 to 91 fixtures across the two
  passes, all register-resolution and `--ignore-register` boundary cases
  exercised against real scratch git repos, not mocked.

### Known gaps

Acceptance criteria at ship: **4 of 5 fully met, 1 met for what's
built-and-fixture-pinned but not yet exercised live** — same shape as
v2.3.0's own gap for this identical mechanism, annotated in the archived
plan:

- **Neither skill's proportionality machinery fired on a live finding in
  this release.** Across Phase 1's own 7-pass code review, no
  `accepted-risk` proposal, register-match, or plan-shaping-fold
  escalation ever arose — every finding folded as a straightforward
  `incorporated`. The lifecycle, accounting table, and card contract are
  all fixture-pinned and specified by worked example, not exercised in
  anger.
- **No live plan review has run with a populated register yet.** This
  repo carries no `docs/risk-posture.md`; the no-register composition path
  is golden-pinned and dogfooded by this very release's own design and
  code reviews (both `Posture: absent`), but the with-register path is
  fixture-pinned only.
- **The freeze, non-production budget, and hygiene-checklist effects on
  real pass counts remain unmeasured.** Phase 0 shipped the mechanisms and
  the instrumentation to measure them, but this release's own reviews
  don't touch open questions or non-production diffs in the way that
  would exercise the freeze or the reduced budget.
- **Phase 1's plan-loop pass-count metric is unmeasured** — the
  measurement contract (first three post-2.4 `iterate-plan` loops,
  compared against the retro's 23-pass baseline) starts with whatever
  plan gets iterated next, not this release itself.

Treat the fixtures as evidence the port is coherent, not as evidence it
changes real pass counts yet.

## 2.3.0 — 2026-08-14 — risk posture & proportionality

Plan: `docs/archive/risk-posture-proportionality-2026-08-12.md` (converged after 9
iterate-plan passes). **Kyle initiated this one**, after a week of heavy use
raised a specific complaint: review cost was running 2–3× build cost and
phases were taking 5–10 passes, because the loop had no way to know that a
finding — while real — was disproportionate to what the thing being built
actually needed. Every prior release made the reviewer *find more*; this one
gives the editor a principled, recorded way to **not fix something**, and
gives the reviewer the project's own risk posture so it stops re-litigating
decisions already made.

Four phases: posture capture at plan time (0), posture flowing to the lenses
plus a single-home accepted-risks register (1), the `accepted-risk` lifecycle
and the decision-card contract (2), and a read-only retrospective validating
the premise against a week of real doc-bot review logs (3).

### Changed — **breaking** (reviewer output schema)

- Findings carry a new `register_ref` field: `["string", "null"]`, matching
  `^RR-\d{4}-\d{2}-\d{2}-[a-z0-9-]+$`, set only when a finding's behavior
  falls inside a specific register entry's recorded bound. **It is in
  `required` and nullable, not optional** — a constraint neither of us knew
  going in and worth writing down: under `additionalProperties: false`,
  `codex exec --output-schema` requires *every* property to appear in
  `required`, so an "optional" field must be nullable-and-required or the
  call fails outright. Found by invoking the real API, not by schema
  validation — `tools/check-all.sh` was 58/58 green while this was broken,
  because it never invokes Codex.
- Migration: reviewers must emit `register_ref` on every finding; `null` is
  the correct and common value. The editor validates every non-null ref and
  treats unknown, malformed, or non-matching refs as untagged.

### Added (Phase 2 — `accepted-risk` lifecycle + editor pushback)

- **New disposition `accepted-risk`** — "real finding, disproportionate to
  this product's posture; not fixing" — with a full lifecycle: `proposed`
  (editor, at fold time) → `confirmed`/`rejected` (human only, at a
  checkpoint), `rejected` → `reopened` (blocks Converge exactly as `proposed`
  does, and re-enters the open ledgers immediately). Ids are `AR-<n>`,
  allocated by the pass log, matched by id and never by prose.
- **Posture-dependency descriptor** — every confirmation persists the posture
  *field ids* its rationale relies on plus a sha256 digest of exactly those
  fields' content. A later pass re-selects by id and recomputes: a mismatch
  invalidates the confirmation and returns the item to `proposed` under the
  same id. Edits *outside* the named fields never invalidate. Multi-field
  descriptors use length-prefixed (netstring) framing so no byte of field
  content can ever be misread as a delimiter.
- **Design-shaped-fold escalation** — before folding any finding, the editor
  checks whether incorporating it requires a *new mechanism* (schema change or
  migration, new persisted or protocol field, invariant outliving the request,
  background process, external dependency). If so it pauses at that finding
  and asks. The halt is mid-fold and finding-scoped — deliberately a finer
  granularity than step 14's between-pass guardrails.
- **One decision-card contract across all five human-judgment moments**
  (design-shaped fold, accepted-risk confirmation, `needs_human` question,
  non-convergence stall, malformed posture source): recommendation + up to 3
  alternatives + an always-available `discuss`. Cardinality is bound by the
  harness's real 4-option cap, with `discuss` realized as free-form response
  so it never competes for a slot. **A card is never skipped and never
  auto-proceeded past**, including the degenerate zero-alternative case.
- **Accounting stated once, as a table** — three consumers (per-pass HIGH
  guardrail, non-convergence counter, Converge predicate) × every lifecycle
  state, so accepting a risk can't read as a stall while remaining impossible
  to converge past unconfirmed.
- **Pushback criteria and anti-criteria.** The editor is expected to spend
  `disputed` and `accepted-risk` when warranted. Never on code named as a
  trust boundary by `PF-shipbar`, and never to avoid a small honest fix.
- Fixture `examples/merge/04-accepted-risk-lifecycle/` with real computed
  sha256 digests, two-sided invalidation, single- and multi-field descriptors,
  a demonstrated session boundary, and mechanism/non-mechanism boundary cases
  including a deliberately ambiguous one.

### Hardened (Phase 2's 14-pass review — APPROVE×3 at pass 14, 0 disputed)

HIGH+MEDIUM trajectory 5,3,3,3,3,3,3,3,2,2,3,1,1,0. The flat-at-3 stretch ran
seven passes and tripped the stall guardrail twice; continuing was right both
times, since the two most valuable findings arrived after it. Most of what
follows is a **resume and persistence contract that did not exist in the
Phase 2 design** — it was discovered entirely by the review.

- **Pass-log blocks became a state machine.** A block opens unconditionally
  right after the merge, before any folding, and carries a three-valued tag:
  `[IN PROGRESS]` (resumable), `[HISTORICAL]` (complete *through* the
  checkpoint, not merely through folding), `[ABORTED]` (a pass deliberately
  ended while open — terminal, never resumed). `--once` seals explicitly since
  it has no checkpoint. Aborting the *review* after a complete pass leaves
  that pass `[HISTORICAL]`; the review-level outcome is `final_action`.
- **The merged findings list is written before folding begins**, with empty
  outcome slots that folding fills in. Resume is a lookup, never a
  re-derivation — re-running the semantic merge after an interruption can
  legitimately land differently and double-fold or skip. Corrections and
  questions have their own `(pending)` form, so one rule covers all three
  sections.
- **Reconcile before re-applying.** An empty outcome slot means "not
  recorded," which is not "not applied": read the file first, complete the
  slot if the change is already there, and escalate rather than guess when
  presence can't be determined — both guesses are destructive in one
  direction.
- **A trust boundary between reviewer text and control state.** Making
  `→ Editor:` lines the durable progress ledger put model-authored titles and
  descriptions into control-bearing structure; a crafted source comment could
  induce a lens to emit a forged `→ Editor: incorporated` line and make a
  resuming session drop an unfolded HIGH. Closed two ways: reviewer strings
  are sanitized to single logical lines with markers escaped, *and*
  dispositions are recognized only at editor-written structural positions,
  never by scanning for marker text.
- **A resolved card authorizes the option chosen, never the options
  declined.** Found twice, in different guises: once as a zero-alternative
  escape valve that could silently adopt an unapproved mechanism (pass 4), and
  once as a failed alternative falling through to the mechanism the human had
  declined (pass 9). The fixture now demonstrates the second case ending
  correctly — the cheaper alternative is folded provisionally, loses on
  re-review, and escalates again with its own card.
- Decision-card cardinality reconciled with the harness's real cap; the
  multi-field digest given collision-safe framing; terminal dispositions
  required to name what actually happened (`incorporated (superseded by …)`,
  never `disputed` for convenience).

### Added (Phase 1 — posture flows to the lenses)

- Posture reaches reviewers as an intent block, and findings can point back at
  it via `register_ref` (schema change above).
- **Single-home accepted-risks register**, `docs/risk-posture.md`, with
  allocation-free `RR-<date>-<slug>` ids. Publication happens **only** through
  an explicit human confirm — the editor never writes an entry on its own.
- **Register-match validation, three gates in order**: id resolves, behavior
  fits the recorded bound, and the entry is not a trust boundary — then a
  sha256 digest of the entry's *complete logical bullet*, every wrapped
  continuation line included. A matched finding needs no code edit and no
  fresh confirmation; the entry's own owner and date stand as its
  confirmation.
- **Provenance gate against same-diff self-authorization.** Register entries
  and `PF-shipbar` are checked at both the current pass and the base revision,
  so a change cannot edit the posture that would excuse it — or quietly narrow
  a trust boundary — inside the same diff.

### Added (Phase 0 — risk posture capture)

- `create-plan` captures posture at plan time via `PF-` fields (both plan
  types): what ships, what the blast radius is, what the ship bar is, and
  which code is a trust boundary. This is the input everything above consumes.

### Hardened (Phase 0+1's 8-pass review — APPROVE×3 at pass 8, 0 disputed)

Reviewed as one batch rather than per-phase (Kyle's call), which paid off
directly: it surfaced a cross-phase integration bug neither phase showed
alone — Phase 0's register-seeding path produced a `docs/risk-posture.md`
that Phase 1's own malformed-source detection would immediately reject.

- The `additionalProperties`/`required` schema constraint described above.
- A register-match digest that hashed only an entry's first physical line,
  silently missing amendments to wrapped text — the template's own canonical
  example wraps, so this would have bitten on the first realistic entry.
- Two distinct same-diff self-authorization attacks (security lens): editing
  the register entry itself, and separately narrowing `PF-shipbar` to remove a
  trust boundary. Both closed by the base-revision provenance check.
- SHA-1 → **SHA-256** for the register digest: it is an adversarial integrity
  boundary, unlike the state-file scope hash elsewhere, which has no
  adversarial model and stays sha1.

### Known gaps

Acceptance criteria at ship: **2 of 6 met, 3 built-and-fixture-pinned but never
exercised live, 1 deliberately not met** — annotated individually in the
archived plan. Stated plainly here because this release's whole subject is not
overstating what a review has established:

- **No live review has run against a real posture file.** Both reviews that
  validated this work were of *this* repo, which has no `docs/risk-posture.md`.
  The no-posture path is evidenced 22 times over (every pass block records
  `Posture: absent`); the with-posture path is pinned by fixture only.
- **`accepted-risk` has never fired on a live finding.** Across 22 passes, no
  finding was disproportionate enough to decline. The lifecycle is pinned
  state-by-state by `04-accepted-risk-lifecycle`, but the mechanism this
  release exists for has not yet been used in anger.
- **One of five decision-card moments has been exercised live** (design-shaped
  fold, at Phase 2 review pass 8 — the escalation, the pending persistence, and
  the resume signal all behaved as specified). The other four are specified and
  fixture-pinned only.
- **The pass-count claim is unmeasured.** Phase 3 became a read-only
  retrospective, so whether posture-awareness actually reduces review passes
  remains an open question, answerable only by a future real phase reviewed
  against an applied posture file.

Treat the fixtures as evidence the design is coherent, not as evidence it works
in the field.

### Validated (Phase 3 — retrospective, read-only)

Scope changed mid-plan from live validation to mining existing evidence: the
doc-bot write-path week (62 commits; Phase 0 alone took 10 review passes; 57
folds vs 7 disputes) was read without touching that repo.

- **Convergent invention.** At write-path Phase 3 pass 10 — a day before this
  release's Phase 2 shipped the mechanism — Kyle hand-wrote a proportionality
  doctrine in prose: dispute when a scenario needs scale the deployment won't
  reach and the failure is inconvenience rather than dishonesty; fold anything
  where the app would lie or that's in the merge path. That is essentially
  `accepted-risk`'s pushback criteria and `PF-shipbar`'s exemption, arrived at
  independently.
- **The register's case, concretely.** The "no app-level auth" dispute (an
  accepted posture: Tailscale perimeter, bounded blast radius) recurred
  **three times** across write-path Phases 0, 1, and 3, re-argued from scratch
  each time because no cross-phase memory existed.
- Classified as a **premise check**, not success/inconclusive/regression — no
  live posture-aware review has run yet. It validates strongly on premise; the
  pass-count question stays open until a real future phase is reviewed against
  an applied posture file.

## 2.2.0 — 2026-08-11 — runner scripts + artifact hygiene

Plan: `docs/archive/runner-scripts-artifact-hygiene-2026-08-06.md` (converged
after 9 iterate-plan passes; all acceptance criteria met, each annotated with
its evidence). Replaces per-pass improvised shell with stdlib-only Python
runners under each skill's `bin/` so one documented allowlist rule per skill
covers an entire review; moves the iterate-review pass-log default to
`docs/reviews/`; adds state pruning. Phase 3 completed the pattern's port to
`iterate-plan`. Real-world validation: the iterate-review dogfood (doc-bot
write-path Phase 1, 5 passes) and the iterate-plan dogfood (Axis 1 plan
review, 6 passes / 12 codex calls) each ran end to end with **zero Bash
permission prompts**; platform matrix verified on macOS (both install
layouts, rule matching demonstrated) and a `python:3.9-slim` Linux container
(full check suite green on the actual 3.9 floor interpreter).

### Changed (model-agnostic editor role)

- The editor role is no longer named after a model: "Opus" → **"the editor"**
  (Claude, whichever model drives the session) across both SKILL.mds, both
  reviewer prompts, lens READMEs, README, and the create-plan template; the
  loop is now described as **Claude⇄Codex**. HISTORICAL fold tags are
  `→ Editor:` going forward. Historical records (existing pass logs, archived
  plans, frozen `v1/`) deliberately keep their original wording.

### Added (Phase 3 — iterate-plan port + parity fixtures)

- `iterate-plan/bin/` with the same runner shape: `run-pass` (always-all lens
  selection + concurrent fan-out + `pass-N.summary.json` contract), `run-lens`
  (standalone/debug, isolated `debug/` namespace), `prune-state`, all under
  the same lock/atomic-publication lifecycle. The plan file is the scope:
  `--plan` must resolve inside the invoking repo root and be `.md`; an
  optional `--note` (the human-edits-since-last-pass block) is read only from
  the enforced per-repo handoff dir `<git-dir>/iterate-plan/`. Codex runs
  with `-C <plan-dir>` per the skill's original invocation shape.
- Adapted composition in `bin/plan_runner.py`, byte-deterministic and
  golden-pinned (`examples/composition/`): reviewer prompt + lens body +
  `=== MATCHED CONTEXT ===` (framing line + the H2 sections named in the
  lens's `requires_sections`; an absent section contributes its NOTE line —
  never skipped, never silent) + optional staged note + `=== PLAN ===`.
  Prior passes need no separate block — the plan's HISTORICAL sections
  arrive with the plan.
- **Shared-vs-adapted boundary made mechanical**: `runner_shared.py` and
  `prune-state` are designated shared files, duplicated byte-identically and
  content-hash-checked by `tools/check-parity.py` (a single divergent byte
  fails). To make the same bytes valid in both homes, the shared module
  derives its skill identity from its own location (`SKILL_NAME` from
  `bin/..`) — handoff dir, error text, and prune targets all follow the
  hosting skill; `invoke_codex` gained an optional `cwd` (`-C`) that
  iterate-review simply doesn't pass.
- `tools/check-plan-runners.py`: 50 behavioral fixtures for the adapted half
  (extraction semantics, selection + loud rule-data-drift failures,
  boundaries, exit contracts, patch-marker rejection at both command
  boundaries, debug isolation, concurrency fail-fast, prune wiring smoke) —
  wired into `tools/check-all.sh`. Deep shared-machinery behavior is
  deliberately not re-pinned: byte-identity plus iterate-review's 120
  fixtures already pin it once.
- `iterate-plan/SKILL.md` steps 5–7 rewired to the runners (selection +
  composition moved into `run-pass`, summary-driven response handling,
  one-retry via standalone `run-lens`); Converge now prunes the scope's
  state dir (`--keep-state` opts out, new invocation flag); the runner
  contract sentence added and enforced as a new `check-parity.py` prose rule
  (37 rules total). README documents the second allowlist line (tilde form).

### Hardened (Phase 3's 3-pass review — loop mode, APPROVE×3 at pass 3, 0 disputed)

Six findings, all incorporated (fold commits `5abb4b1`, `9baf676`); trail in
`docs/reviews/code-review-commit-6286fdd.md`:

- **Reads are identity-anchored, not just validated**: new shared
  `read_trusted_text` closes the validate-then-read symlink-swap window —
  content always comes from an opened descriptor whose inode is re-verified
  in-boundary AFTER the open; FIFOs/devices refuse without hanging; all four
  CLIs and the pass-log read route through it. The read-side twin of Phase
  2's fd-anchored deletion, pinned by a deterministic swap-injection fixture.
- **Duplicate H2 headings can't merge into one oversized slice** — any next
  H2 terminates extraction, a repeated identical title included. (The bug
  was a faithful port of the original awk helper's behavior; it became
  visible — and fixable — only once composition moved into code.)
- **Standalone CLI contracts aligned across both skills**: run-lens refuses
  empty inputs like run-pass, and orchestration failures (codex missing,
  publication errors) exit 1 with a diagnostic instead of a traceback.
- **The `-C <plan-dir>` invocation contract is asserted, not assumed** — the
  fake codex records argv; fixtures pin the flag's presence, value, and
  position at both command boundaries.

### Added (Phase 2 — prune-state + auto-prune on convergence)

- `bin/prune-state` implemented: `--scope` targeted cleanup (invoked by the
  model at the Converge checkpoint — the pruner never infers convergence),
  `--older-than` age-based cleanup for abandoned runs, `--force-unlock` as
  the explicit recovery path for ambiguous locks, and a read-only overview
  with no arguments. Every mode is a dry run unless `--yes`. Deletion holds
  the scope's own `run.lock` (role=prune) for the entire operation; a
  `run-pass` starting mid-cleanup fails fast on it. Never touched: pass
  logs, `state/<hash>.json` records, anything outside `state/`, live-locked
  scopes, and (by any automatic path) reclaim-marker-bearing scopes.
  Force-unlock removals are flock+inode-fenced and conditional on
  byte-identity with the inspected content — removal under that fence *is*
  the token revocation, so a displaced live run aborts without committing a
  summary and a successor's fresh lock is never touched.
- `iterate-review/SKILL.md` step 16 wired: Converge prunes the scope
  (`--keep-state` opts out, new invocation flag); Abort leaves state for the
  age-based sweep.
- Phase 2 fixture set in `tools/check-runners.py`: converged-scope removal,
  dry-run exactness, pass-log + model-state-file safety, scope-name/symlink
  refusals, live-lock refusal and age-sweep skip (marker-bearing scopes
  included), run-start vs. prune fail-fast, dead-pid reclaim through a
  targeted prune, concurrent force-unlock self-serialization, and
  force-unlock of a genuinely live run (displaced run detects revocation,
  successor's summary is the only one).

### Hardened (Phase 2's 6-pass review — run entirely on the new runners, loop mode's first real outing)

Behavior-visible outcomes, all fixture-pinned (suite grew from 90 to 120);
full trail in `docs/reviews/code-review-commit-13c9e0c.md`:

- **Deletion never re-traverses a validated pathname**: contents, locks, and
  force-unlock all operate through `O_NOFOLLOW` directory descriptors
  (`ScopeLock` gained a `dir_fd` mode); a symlink swapped in anywhere is
  unlinked as a link or refused, never followed.
- **Dry runs disclose exactly what `--yes` removes** — files, empty dirs,
  and directory symlinks — and targeted prune refuses if undisclosed
  entries appear before the lock is taken; the age sweep re-checks
  freshness *under* the lock (blind to its own mtime bumps).
- **Recovery tooling survives hostile state**: non-regular files (FIFO,
  directory) at lock names classify as malformed without hanging or
  crashing; malformed pids are never coerced on destructive paths (shared
  `_lock_pid`); concurrent sweeps treat disappearance as benign (APFS
  quirks included: EINVAL from unlinked-dir openat, `st_nlink=2` after
  rmdir).
- **Diagnostics are unforgeable**: every untrusted byte reaching the
  terminal — lock contents, parsed fields, scope/entry names, refusal
  text — is control-character-escaped into single-line records.
- **Honest outcomes**: genuine removal failures exit 1 naming the entry
  (never misreported as a benign handoff); mid-deletion displacement
  reports PARTIAL, never "skipped".
- One reviewer HIGH was **disputed and human-arbitrated** (final-rmdir
  TOCTOU: the window exists, but POSIX `ENOTEMPTY` means only an *empty*
  replacement could ever be removed — no state can be lost; verified live,
  argument recorded in code). Loop mode drove all 6 passes and halted on
  the max-pass + disputed-HIGH guardrails, as designed.

### Added (Phase 1 — iterate-review runners + SKILL.md rewire)

- `bin/run-pass` and `bin/run-lens` implemented: deterministic lens-input
  composition (byte-identical, golden-pinned in `examples/composition/`),
  concurrent per-lens Codex fan-out with the exact read-only sandbox flags,
  patch-marker rejection + structural validation **in code**, and the
  `pass-N.summary.json` result contract (exit 0 ⇔ summary published; a pass
  exists iff its summary exists).
- Lens selection **promoted to runtime**: the engine moved to
  `bin/selection_engine.py`; `run-pass` calls it and
  `examples/selection/check-selection.py` is now a thin goldens CLI over the
  same module — exactly one implementation, all 14 routing fixtures repointed.
- Run lifecycle: exclusive per-scope `run.lock` with ownership tokens,
  race-safe stale reclaim (`run.lock.reclaim` + byte-identity), atomic
  tmp+`os.replace` publication, conditional release, and an isolated `debug/`
  namespace for standalone `run-lens`.
- `tools/check-runners.py` — the runner fixture suite: composition goldens,
  both exit-contract boundaries, pass-log resolution (docs/reviews default
  from a subdirectory, override, non-git warning, existing logs untouched),
  the adversarial lifecycle cases, and the trusted-boundary refusals; wired
  into `check-all.sh`, teeth-tested in `test-checkers.py`. (Counts live in
  the suite output, deliberately not restated here — they grew with every
  self-hosted review pass.)
- `iterate-review/SKILL.md` steps 9–11 rewired to one `run-pass` invocation
  per pass; pass-log default moved to `docs/reviews/`; HISTORICAL appends via
  the Edit/Write tools; runner contract added to Hard rules. `--once`,
  `--loop`, `--max-passes`, `--log-path`, the state-file format, and the
  pass-log HISTORICAL format are unchanged. Parity: 36/36.

### Hardened (Phase 1's 11-pass self-hosted review — the runners reviewed their own branch)

Behavior-visible outcomes a user will encounter, all fixture-pinned; full
trail in `docs/reviews/code-review-branch-docs-runner-scripts-brief.md`:

- **Inputs must live in the per-repo handoff dir** `<git-dir>/iterate-review/`
  (non-git fallback `<cwd>/.iterate-review/`): the standing allowlist rule
  can't be used to read arbitrary host files — or even unrelated in-repo
  files (an untracked `.env`, `.git/config`) — into a codex prompt.
- **The pass-log header is the read capability**: an existing `--log-path`
  file is read as prior-pass context only when its first line is exactly
  `# Code Review — <scope-tag>` for this invocation.
- **Published pass state is immutable**: an explicit `--pass-num` colliding
  with any existing `pass-N.*` artifact is refused; codex responses stage at
  run-unique paths and publish atomically under a verified ownership token;
  lock mutations are flock+inode-fenced so force-unlock can't race a
  successor.
- **exit 0 ⇔ summary published** holds through pruned scopes, post-commit
  I/O errors, and broken stdout pipes, at both command boundaries.
- One reviewer HIGH was **disputed and human-arbitrated** (PEP 604
  annotations on the 3.9 floor — disproven on the floor interpreter, with a
  Gemini cross-vendor second opinion concurring); the review also included
  loop mode's first live guardrail halts.

### Added (Phase 0 — foundations)

- `iterate-review/bin/{run-lens,run-pass,prune-state}` — inert stubs pinning the
  argument surface, exit contracts, skill-root resolution, and the Python ≥ 3.9
  fail-fast check. Implementations land in Phases 1–2; SKILL.md steps are not yet
  rewired, so current review behavior is unchanged.
- README: the one-rule permission model (allowlist snippet for both install
  layouts), `python3 ≥ 3.9` prerequisite, and the upcoming `docs/reviews/`
  pass-log default with its existing-logs-untouched migration note.
- `iterate-review/SKILL.md` Pointers: the extended state-dir layout the runners
  will use (composed inputs, `pass-N.summary.json` as the pass's commit point,
  `run.lock` ownership, `debug/` namespace).

## 2.1.1 — 2026-07-28 — bound the content-regex match span

Fixes [#5](https://github.com/kaileconsulting/trinity-skills/issues/5), found while
dogfooding `iterate-review` on this repo.

### Fixed

- **A content regex could bridge an entire minified file.** Lens `content_regexes` are
  matched against changed content lines — but minified or single-line JSON makes a whole
  file *one* line, so a pattern like
  `(SELECT|UPDATE|…)\s+.*\b(FROM|TABLE)\b` spanned **959 characters** of unrelated
  prose and selected the `security` lens for a fixture containing no SQL.
  A regex is now evaluated against at most **400 characters** of a changed line, chunked
  with a **200-character overlap** so any genuine match up to 200 chars is still found
  in full. Bound and overlap are parsed from `lenses/README.md` like the other rule
  data, and an overlap ≥ span is a hard error rather than a non-terminating loop.

### Why this was worth fixing before a measurement period

Over-inclusion is the deliberate selection bias, so a spurious lens costs one Codex
call rather than correctness. But real repos contain minified JSON, and the next few
weeks are for measuring **whether the added lenses earn their keep**. A `security` lens
that fires on bundled artifacts and returns empty APPROVEs would make itself look
low-value — contaminating exactly the signal being collected.

### Added

- `selection/14-minified-json-span.diff` — a true regression fixture: it selects
  `security` spuriously *without* the bound and `senior-dev` alone with it. 13 → 14
  routing fixtures.
- 9 checker self-tests (44 → 53) covering chunking, the bound stopping a bridge, a
  genuine match surviving chunking at four offsets including chunk boundaries, and
  overlap ≥ span raising.

### Not changed

The same run also selected `qa` because `\bresponse\b` matched the word "response" in
prose mentioning a filename. That is **pattern breadth in the qa lens, not a mechanism
bug** — narrowing it would change routing behaviour and is a judgment call about the
lens rather than a fix. Left alone deliberately; issue #5 was corrected to say so.

## 2.1.0 — 2026-07-28 — classified open questions

A reviewer raising a question now says **who can settle it**, and that label decides
whether an unattended loop stops. Found by dogfooding: during the first multi-lens
`iterate-plan` run, neither lens could resolve a question that needed an external
lookup — the lenses run sandboxed with no network — while two other questions were
genuinely the author's call. The loop guardrail treated all three identically.

### Changed — **breaking** (reviewer output schema)

- **`new_questions` is now an array of objects**, not strings:
  `{question, settled_by, why}`. `settled_by` ∈
  `resolvable_in_fold | needs_lookup | needs_human`. Both skills.
  - Taken as a break rather than a `oneOf string|object` on purpose: an optional
    label is one that quietly stops being filled in.
  - `why` is **required** — a one-line justification, so the label can be audited
    instead of trusted. A bare enum is easy to rubber-stamp.
  - The contract states that **`needs_human` is the correct choice when unsure.**
    An unnecessary escalation costs one question; mislabeling the author's decision
    as machine-resolvable invites a fabricated answer.
- **The loop-mode human-judgment guardrail now halts only on `needs_human`.**
  `resolvable_in_fold` and `needs_lookup` are resolved by Opus and the loop
  continues; a *failed* lookup reclassifies to `needs_human` and then halts.
  Previously the guardrail read "a question Opus can't answer from the plan + repo
  context," which stopped unattended loops for questions a single file read would
  have answered.
- Both fold paths route by class, dedupe questions across lenses, take the **most
  escalating** label on a class conflict, and **sanity-check the label rather than
  trusting it** — a `resolvable_in_fold` that plainly needs the author's preference
  is treated as `needs_human`.
- Pass-log templates record each question's class, resolution, and any override.

### Migration

Seven tracked fixtures reshaped; question text preserved **verbatim**, container
only. Two notes:

- `iterate-plan/examples/pass-4-response.json` is the repo's only *real* Codex
  capture and is now lightly reshaped rather than byte-exact. The frozen copy at
  `v1/iterate-plan-v1/examples/pass-4-response.json` keeps the original shape.
- `v1/` is untouched — it carries its own schema copy and `tools/` does not scan it.

Runtime state files under `*/state/` are gitignored and were not migrated; they are
historical artifacts, and nothing reads them back against the schema.

### Added

- 4 parity rules (32 → 36) covering class routing, most-escalating conflict
  resolution, lookup-failure reclassification, and label auditing. The existing
  `guard-human-judgment` rule was tightened to require naming *which* class halts.
- 8 checker self-tests (36 → 44) asserting both schemas reject unclassified
  `new_questions`, reject an unknown `settled_by`, and require `why`.
- Merge goldens now demonstrate all three classes, including the case that
  **changed behavior**: in `iterate-review/examples/merge/01`, the "is the router
  behind auth middleware" question is `resolvable_in_fold` and no longer halts the
  loop, while the product-intent question still does. Scenario 02's single question
  is `needs_human`, so its halt is unchanged — both cases are pinned so the label
  isn't mistaken for a way to suppress halts.

### Known gaps

- **A lens can mislabel.** The mitigations are the unsure-default, the required
  `why`, and Opus's override — none of which is a guarantee. A `needs_human`
  question mislabeled `resolvable_in_fold` and not caught on review would get a
  fabricated answer. This is plan risk R2 surfacing in a new place.
- The value concentrates in loop mode. Attended, Opus already made this distinction
  by hand; the label makes it explicit and machine-actionable.
- **Routing behaviour is not mechanically tested — only schema shape is.** The 8 new
  self-tests assert the schemas reject unclassified questions, unknown classes, and a
  missing `why`. Nothing asserts that `needs_human` halts the loop and the other two
  continue, because there is no executable fold path to call: routing is prose Opus
  follows at runtime. The goldens state the expected continue-vs-halt outcome per
  class, which is the same coverage model merge correctness uses. Raised as a MEDIUM
  in review and recorded rather than resolved.

## 2.0.0 — 2026-07-28 — Axis 2: persona lenses

Each review pass now runs **several reviewer personas concurrently** and merges their
findings into one list. Same reviewer model, more question categories — this is a
*breadth* change, not a reliability one (model diversity is a separate, later axis).

Plan: [`docs/archive/trinity-axis-2-persona-lenses-2026-07-27.md`](docs/archive/trinity-axis-2-persona-lenses-2026-07-27.md).
Review trail: `docs/archive/code-review-phase{0,1,4}-*.md`.

### Added

- **Persona lenses.** `iterate-plan` runs `architect` + `product-manager` every pass.
  `iterate-review` runs `senior-dev` always, plus `security` and `qa` when the diff's
  shape selects them. Lenses are data-shaped records in `<skill>/lenses/<id>.md`.
- **Deterministic lens selection** — a rules table over changed paths and changed diff
  lines, explicitly *not* an LLM router. `senior-dev` is a floor that always runs, and
  borderline matches include the lens: a wasted Codex call is cheaper than a missed
  category.
- **Fan-out + merge.** N concurrent `codex exec` calls per pass; Opus merges by
  semantic judgment (same location **and** same asserted defect), aggregates verdicts
  **worst-of**, and records every finding's originating lens.
- **`FAILED` lens handling.** A lens that fails is retried once, then recorded as
  `FAILED` — orchestration metadata, not a verdict. It forces at-least-REVISE,
  preserves a `BLOCK` from any completed lens, and **blocks Converge** with a retry
  option, so the loop never converges having silently skipped a selected lens.
- **Loop mode** — `--loop` / `--until-approve` and an `(L)oop from here` checkpoint
  option. Automates `Continue` only, **never `Converge`**, and halts on five
  guardrails: APPROVE reached, max-pass cap (default 6, `--max-passes`, fresh per
  activation), BLOCK, non-convergence (merged HIGH+MEDIUM count not strictly
  decreasing over two transitions), or a fold needing human judgment.
- **Matched context per lens.** `iterate-plan` slices the plan H2 sections each lens
  declares in `requires_sections`; a lens whose section is missing runs anyway and is
  required to flag the gap rather than invent content.
- **Dev checks in `tools/`** — `check-parity.py` (32 shared-machinery rules present in
  both skills), `check-examples.py` (schema validity + fixture-name-claim checks),
  `test-checkers.py` (36 tests that the checkers fail when they should),
  `check-all.sh`. Requires `jsonschema`; see `requirements-dev.txt`.
- **A runnable reference implementation of lens selection** —
  `iterate-review/examples/selection/check-selection.py` plus 13 golden diff fixtures.
  The selection rules claim any two implementations agree on a diff; until this
  existed there was one implementation, and it was a language model reading prose.
  It parses its rule data from the lens frontmatter and `lenses/README.md` rather than
  restating it, so only the evaluation algorithm is duplicated. Test-only — never
  invoked during a real run.
- **Merge goldens** for both skills, covering co-report dedupe, two distinct concerns
  at one location, worst-of with an approving lens, `FAILED` preserving `BLOCK`,
  degraded context, and conflicting `open_question_answers`.
- **`v1/`** — the pre-lens skills, frozen and installable side-by-side via
  `./install.sh --with-v1`. Also tagged `v1.0`.

### Changed

- `reviewer-prompt.md` in both skills is now a **shared contract** that defers only
  ROLE and FOCUS to a lens fragment. Every lens runs under identical restrictions and
  returns the same schema.
- Merge rules gained two cases found while writing the goldens: two lenses answering
  the same `question_id` must be recorded **with the disagreement surfaced**, not
  silently reconciled (`iterate-plan`); and corrections must be deduped, since they
  apply *mechanically* and a duplicate can double-apply an edit (both skills).
- `install.sh` takes `--with-v1` and `--help`, and installs by repo-relative path so a
  skill's directory name need not match its location.
- Reviewer output schemas are **unchanged** — the split altered prompt *assembly*, not
  the contract.

### Fixed

- `iterate-review/examples/pass-malformed.response.json` had been **fake coverage
  since the initial release**. A `$comment` key made it schema-invalid
  (`additionalProperties: false`), so it would have been rejected by schema validation
  a step *before* reaching the patch-marker scan it existed to exercise. `$comment`
  removed from both pre-existing fixtures, and the file renamed to
  `pass-1-patch-marker-violation.response.json` — the old name implied malformed JSON,
  which it never was.
- `check-selection.py` returned wrong answers *silently* in three cases, all found by
  its own code review: renames across the `source_exts` boundary (removed lines
  attributed to the new path), git C-quoted paths, and tab-separated timestamps in
  plain unified diff headers. Each yielded zero changed source lines and quietly
  failed to select `qa`.

### Known gaps

- The plan's "single-lens path is a behavioral non-regression" criterion is
  **explicitly unmet**. It asserts *same findings* versus pre-Axis-2, which no fixture
  establishes and a nondeterministic reviewer arguably cannot.
- `check-parity.py` verifies a rule is *stated* in both skills, not that it is stated
  *correctly*. A rule wrong in both passes.
- Merge correctness is not mechanically tested anywhere. Semantic dedupe is Opus's
  judgment by design, so it ships goldens to compare against, not assertions.
- Matched context on diffs is prompt framing plus already-available inputs, not real
  extraction (no computed trust boundaries).

## 1.0.0 — 2026-05-19 — initial release

`create-plan`, `iterate-plan`, `iterate-review`. One reviewer persona per pass: a
single `codex exec` in a `-s read-only -a never` sandbox with `--output-schema`
enforcement, Opus as sole editor, patch-marker rejection, HISTORICAL audit trail, and
a human checkpoint after every pass.

Tagged `v1.0`. Frozen copies live in [`v1/`](v1/README.md) from 2.0.0 onward.
