# Loop Economy Playbook — Plan

## TL;DR

Six months of running the trinity loops have produced three moves intended to make reviews converge faster and cheaper. The evidence supports each at a different level: fewer lens calls in eligible reviews (lens skip), a clear association between diff size and loop length (size), and an observed stall resolved by carding fixes to a follow-up (deferral). Kyle has been applying them by hand: **drop a lens that has approved twice in a row**, **card off an edge-case finding as a follow-up fix instead of folding it into an already-large loop**, and **split a diff that is too big to review well into phased work**. Agents that don't know about these moves don't use them, and on 2026-12-03 four large RLv2 loops (5.5k–9.3k-line diffs, 7–8 passes, all three lenses every pass) used 43% of the Team weekly allowance and 30% of the Plus one in about a day.

This plan writes the three moves into the loop skills as a **playbook of recommendations, not rules**. iterate-review's playbook covers all three moves, and iterate-plan's covers lens skip only, since deferral and the size advisory are code-review moves. At the right moment the editor *suggests* the move with its reasoning, including reasons not to, and the human decides: on the existing accepted-risk card for deferral, with the existing checkpoint choice for size, or in conversation for lens skip. Nothing auto-applies, and **no new card types or runner changes** are added. Deferral becomes **accepted-risk with a follow-up** (the existing accepted-risk disposition, unchanged, plus a follow-up card reference, so "fix it later" uses rules the skill already has), and size becomes a **note in the checkpoint recommendation**. The third, lens skip, is **guidance only**: a playbook paragraph telling the agent it may suggest running a subset of lenses with the existing `--lenses` flag, ask first, and run normal selection before recommending Converge. There's no new runner flag and nothing enforced. (A mechanism was designed and reviewed over ten passes and dropped; see pass 10.)

Outcome: 2.7.0. Agents know they may suggest sitting a settled lens out, large loops get an explicit "split this or card that" prompt before they grow, and the 2.6.2 CHANGELOG's misleading "~1 point per pass" figure is corrected.

## Why / Context

**Evidence (from `~/.codex/sessions` and the pass logs, 2026-12-04):**

- **Loop size predicts loop length.** Across 357 review logs, loops whose pass-1 diff was 1–3k lines ran 6+ passes 14% of the time. At 3–5k lines that doubled to 28%, and at 5k+ it was 24%. The step is at ~3k lines, and a higher threshold catches little more.
- **Large loops are where the spend goes.** On large diffs (first call 120–250k tokens), a `gpt-6.2-sol` lens spends a median 1.47M tokens with 7 tool calls, against 591k and 3 calls on `gpt-6.1-sol`. Window cost per token is about equal, so cost scales with how much each pass explores and how many passes and lenses run.
- **Dropping a lens after two consecutive approvals has been safe.** In 11 loops where a lens approved twice in a row, that lens never raised an incorporated HIGH/MEDIUM afterwards. The savings are modest, though: in the 12-03 large loops no lens ever approved twice, so this move helps ordinary loops finish, not the giant ones. That's why it ships as guidance, not a mechanism.
- **The giant loops stalled on fold-introduced findings.** In `feat-ccsg-official-block-members` the HIGH+MEDIUM count went 11, 8, 8, 7, 8, 5, 5, 5. Pass 8's findings were `introduced_by_pass: 7`, and the owner resolved the stall by carding three MEDIUMs to a follow-up. That move had to be improvised at the stall card. Accepted-risk existed, but nothing in it records "and we'll fix it in a follow-up", and the playbook never suggested it for edge cases on large loops.
- **Quality is not the problem.** About 90% of findings in those loops were incorporated and about 9 of 90 disputed. The reviewer is finding real things; the loops are too big to close.

## Who / Use cases

1. **Ordinary loop, one lens settled (guidance only).** In a security-adjacent review, `security` approves at passes 1 and 2 while `qa` keeps finding things, and everything changed since security's pass-2 approval is UI-only. Following the playbook, the editor asks at the pass-2 checkpoint: "security has approved twice and nothing since then touches its area. Want me to leave just security out (`--lenses` with the rest of normal selection, here senior-dev and qa) for the next pass or two, and bring it back for the final pass?" The human agrees. Before each narrowed pass the editor re-checks what changed since security's approval, and it would run normal selection if anything touched security's area. Before recommending Converge, it runs a pass with normal selection. Success: the playbook gives the agent this option and its conditions, the agent asks rather than acting on its own, and nothing in the skill enforces or tracks it.
2. **Edge-case HIGH on a big loop.** At pass 5 of a 7k-line loop, qa raises a HIGH about a race in a non-core export path, introduced by pass 4's fold. The editor proposes `accepted-risk (AR-<n>, follow-up <ref>)` with a drafted follow-up card ("XS: export context check after serialization"), kept in the pass record. The human has the agent file it, following the project's own instructions or skills for follow-ups (an Asana skill, a CLAUDE.md note, …), then confirms with the resulting reference at the checkpoint, and the loop continues without growing the diff. Success: the HIGH is recorded with its `AR-<n>` id, a follow-up reference, and a drafted card body with a small scope (XS/S), and Converge is blocked until it is confirmed, exactly as for any accepted risk. Whether the follow-up then converges in 1–2 passes is an outcome to observe after release, not an acceptance condition.
3. **Too big from the start.** A branch's pass-1 diff is 6,700 lines. At the pass-1 checkpoint, the editor's recommendation carries a size note: "This review is 6,700 reviewed lines. Loops over 3,000 lines run 6+ passes far more often (24% at 5k+, 28% at 3–5k, vs 14% at 1–3k). I recommend splitting into phases: choose Abort and start a phasing plan with `/create-plan`, or Continue to proceed." Success: the human makes the choice consciously before passes 2+, and the note plus the ordinary checkpoint choice are logged. (Pass 1's spend has already happened; the scope summary showed the captured size before it started.)

## Risk posture

### Full variant (initiatives)

#### PF-audience — Audience & reach

Kyle, as the single operator, plus every Claude/Codex session running the trinity loops across his repos (ResearchLogix_v2 is the heaviest consumer). The installed skills are symlinks to this repo's checked-out branch, so a change reaches every project at once. The repo is public; external readers are passive consumers — nothing in these skills executes for them.

#### PF-blast — Blast radius & recoverability

A defective change degrades the review process itself, and the worst failure mode is *silent*: a lens dropped while later folds touch its territory, or a finding carded off that should have been fixed in the loop, lets un-reviewed defects reach downstream builds before anyone notices. The skill files revert trivially via git; the real cost is what ships in the meantime.

#### PF-shipbar — Ship bar

Any change that drops a lens, defers a finding, or ends a loop **without a human decision point** blocks ship — the convergence gate and the decision-card contract are the trust boundary, and full rigor applies there regardless of posture. Every move in this plan is only ever *recommended* to the human: on the existing accepted-risk card for deferral, as a checkpoint recommendation for size, or by asking in conversation for lens skip. None auto-applies. The thresholds (3k diff lines, two consecutive approvals), playbook wording, and card copy can ship with logged accepted risks.

## Goals (MVP)

- **G1 — Playbook section.** One "Loop economy" section in each loop skill, referenced from the checkpoint step. It names the moves, when each tends to help, and when not to use them. Lens skip lives here as guidance only (§1).
- **G2 — Lens skip, as guidance.** The playbook gives the agent four principles (§1) for suggesting that a settled lens sit out a pass or two using the existing `--lenses` flag: two consecutive approvals, ask and get a clear yes, check the actual input before every narrowed pass, and a normal-selection pass before recommending Converge. No new flag, card, gate, or tracking. Both skills.
- **G3 — Accepted-risk with a follow-up (iterate-review).** A deferral is an accepted risk whose fix is carded for later: `accepted-risk (AR-<n>, follow-up <ref>)`. It uses accepted-risk's existing lifecycle, confirmation card, accounting, and Converge gates **unchanged**. The only additions are a drafted card body and a follow-up reference, recorded as given in any system and **shown on the existing confirmation card**, where the human judges it. If it still says `TBD`, the human decides; the skill doesn't block it.
- **G4 — Size advisory, as a checkpoint note.** At the first checkpoint whose pass reviewed more than 3,000 lines (after exclusions, from the pass summary) and whose log has no earlier size note, the checkpoint recommendation says so and recommends splitting into phases via the existing Abort plus `/create-plan`. The human answers with the ordinary checkpoint choice. No separate card. iterate-review only.
- **G5 — Corrections.** The 2.6.2 CHANGELOG gets a big-diff note. The README describes the playbook.

## Non-goals (MVP)

- **No automatic lens skipping, deferral, or splitting.** Each move is recommended to the human; see PF-shipbar.
- **No lens-skip mechanism.** No runner flag, skip card, selection-mode tracking, or Converge gate for skipped lenses. The guidance relies on the existing `--lenses` flag and the human's agreement.
- **No change to convergence.** The existing rules stand unchanged: the Converge *recommendation* needs aggregate APPROVE, the human can still choose Converge against a Continue recommendation, and the existing hard gate blocks every Converge path while any `AR-<n>` (follow-up or not) is `proposed` or `reopened`. This plan adds no new Converge gate.
- **No ticketing integration, no required tracker, no verification.** The editor drafts the follow-up card text. The skill never files anything: filing follows the project's own instructions or skills for follow-ups (an Asana skill, a CLAUDE.md note, a `TODO.md` convention), outside any card step. The skill records the reference given, any tracker's id or URL or a repo file path, and doesn't check or enforce it.
- **No auto-splitting of diffs.** The size note points to a phasing plan via `/create-plan`; it does not cut the branch.

## Approach

### Proposed design

**1. Lens skip (both skills): guidance only.** A short playbook paragraph stating **four principles**, roughly:

> *You may suggest letting a settled lens sit out a pass or two (the existing `--lenses` flag), under four principles:*
> 1. *Only after that lens has approved on two consecutive passes in which it ran.*
> 2. *Ask the human first and get a clear yes. Never skip on your own, and silence isn't a yes.*
> 3. *Before **every** narrowed pass, look at what has **changed since that lens last approved** (folds, human edits, new trust-boundary work); in a branch review the diff is cumulative, so content the lens already approved doesn't count. If any change touches that lens's area, or you can't tell what changed or what normal selection would pick, run normal selection instead. Otherwise `--lenses` is normal selection for the upcoming pass minus only the agreed lens; if that leaves nothing, run normal selection.*
> 4. *Run a normal-selection pass before you recommend Converge. The human's checkpoint choices are unchanged.*

It cites the evidence (11 loops, no later incorporated HIGH/MEDIUM from a twice-approved lens) and the limit (it rarely applies to giant loops). It's **unenforced and untracked**: no runner changes, no card, no gate. If an agent ignores it, behavior is exactly today's, since `--lenses` is already available. *Why guidance, not a mechanism:* a mechanism was designed and reviewed across passes 1–10, and lens skip drew HIGH findings on every pass, all on enforcing the final full pass across crashes, cleanup, forced passes, and resumes. The move always involves a human ("ask first"), so prose suffices.

**2. Accepted-risk with a follow-up (iterate-review).** A deferral is an accepted risk whose fix is carded for later, not a new disposition.
- *Form:* `accepted-risk (AR-<n>, follow-up <ref>)`. Everything about accepted-risk applies **unchanged**: `AR-<n>` ids, the posture-referencing rationale and dependency descriptor, proposed → confirmed/rejected → reopened, the accepted-risk confirmation card, the accounting table rows, the HIGH guardrail (a proposed one doesn't halt loop mode), the Converge hard gate, the trust-boundary exclusion, `--once` handling, and the state file's `accepted-risk` disposition count. No new ledger state, schema version, or reviewer-prompt line.
- *The only additions:* the drafted follow-up card body (title, repro, suggested scope XS/S) and the follow-up reference are written **in the disposition itself, in one edit**, and the existing accepted-risk confirmation card **shows** them. The human judges them there: confirm, reject, or defer, exactly as for any accepted risk. A reference that still says `TBD` is visible on the card and is the human's call. The skill adds no reference rule, option gating, or resume step, so every crash window is the existing accepted-risk contract's. **The skill never files anything.** Filing is done by the agent outside any card step, following the project's own instructions or skills for follow-ups (an Asana skill, a CLAUDE.md note, a `TODO.md` convention), typically when the human asks; the playbook points there. If the human supplies or updates the reference later, the editor records it in the **current open pass's** `### Decision cards` entry for that `AR-<n>` (`follow-up reference: <ref>`), never by editing a sealed block, and the card shows the most recent recorded value. Confirming with `TBD` stays the human's choice.
- *When the playbook recommends it:* edge-case findings that don't break core function, especially on loops already over ~3k lines or past pass 3, and especially fold-introduced ones (`introduced_by_pass` set). *When it doesn't:* the ship bar's trust boundaries (already excluded by accepted-risk's own rule); data loss or corruption; anything a short, correct fix resolves now (the existing anti-criterion against avoiding a small, honest fix applies unchanged).

**3. Size advisory (iterate-review): a note in the checkpoint recommendation.**
- *Count:* the **reviewed** line count from the pass summary's existing `diff_lines.reviewed` (after pass-log self-exclusion and any `--exclude`), because that's what the lenses read, with `diff_lines.original` shown alongside it. Before pass 1, the scope summary iterate-review already prints shows the captured line count for information.
- *When:* at the **first checkpoint whose pass reviewed more than 3,000 lines** and whose log has no earlier size note. That's pass 1 when the review starts large, or the first later checkpoint whose **own** pass is over the threshold. An oversized `--once` pass (no checkpoint) leaves the advisory available; it doesn't carry its count forward. At most once per review. The pass block records `Size advisory: <reviewed> reviewed lines (<original> captured) > 3,000`. The note is the **first line of the checkpoint hand-back**, shown before any card or question is asked (the non-convergence stall card included); loop auto-Continue checks it first. Only a note on an **earlier** pass suppresses a new one. A note on the current open pass (e.g. after an interruption before the checkpoint was shown) is reused when the resumed checkpoint is rendered, and still halts loop mode.
- *What it says:* the checkpoint recommendation cites the 14% → 24–28% evidence (observed by *pass-1* diff size, which the note says when it appears later) and recommends splitting into phases. **No new card or options:** *split* is the existing **Abort** (the ordinary choice, or the stall card's abort); whenever the human says they're stopping to split, the log gets a one-line note naming the phasing plan to start via `/create-plan` (an Abort for any other reason records no such note), and *proceed* is Continue (or Converge, if otherwise allowed). The human's ordinary checkpoint choice is the logged decision. Narrowing stays available through the existing per-pass `--exclude`, which the editor may recommend. Interruption, empty diffs, and state files behave exactly as for any checkpoint today.
- *Loop mode:* a pass whose checkpoint carries the size note halts the loop and hands back, so the human sees the recommendation.

**4. Playbook section.** One section per skill, "Loop economy — moves the editor may recommend," with each move's evidence, triggers, anti-triggers, and how the human is asked (accepted-risk card, checkpoint note, or conversation). iterate-review's covers all three moves, and iterate-plan's covers lens skip only (the guidance paragraph). The checkpoint step (14 in iterate-review; its iterate-plan sibling) points to it. No new shared machinery, so no parity rule. Accepted-risk with a follow-up and the size advisory are iterate-review-specific and listed as such.

## Phasing

### Phase 0 — Loop economy playbook, follow-up accepted risks, size advisory (~3h)
**Deliverables:**
- iterate-review SKILL.md: playbook section (lens-skip guidance, follow-up deferral, size advisory); the accepted-risk follow-up form (draft and reference in the disposition, shown on the existing confirmation card) in the dispositions and confirmation-card text; the size note as the first line of the step 14 checkpoint hand-back and its loop-mode halt, with the loop-guardrail parity statement scoped to the shared guardrails and this halt listed as iterate-review-only; checkpoint pointer.
- iterate-plan SKILL.md: playbook section (lens-skip guidance only) and checkpoint pointer.
- Checks: a fixture showing a follow-up accepted risk behaves exactly like any accepted risk (doesn't halt loop mode, blocks Converge until confirmed), that its disposition carries the drafted title, repro, scope (XS or S), and reference in one edit, and that the confirmation card shows them, including a reference supplied after the proposal's pass sealed (recorded in the current pass, shown on the card, with the sealed block untouched); a size-note fixture per the acceptance below. If a follow-up can't honestly be scoped XS/S, the playbook says not to recommend deferral.

**Acceptance:**
- `tools/check-all.sh` passes, including the new checks.
- No path defers a finding or splits a review without a recorded human choice, and the lens-skip guidance says to ask first.
- The size note appears at the first checkpoint whose own pass is over 3,000 reviewed lines with no earlier note, never twice in one review (a resumed open checkpoint reuses its own note); it is the first line of the checkpoint hand-back, shown before any card or question (the stall card included), and it halts loop mode. An Abort the human says is to split (through the ordinary choice or the stall card) records the phasing-plan note, and any other Abort doesn't (both fixtures). No new card type is added.
- Each skill's checkpoint step links to its playbook section, and each playbook covers exactly its skill's moves (iterate-review: all three; iterate-plan: lens-skip guidance), with when-to-recommend and when-not-to guidance for each. The lens-skip paragraph states exactly the four principles of §1 (two consecutive APPROVEs; ask and get a clear yes; check the actual input before every narrowed pass and fall back to normal selection if anything touches the lens's area or selection is unclear; a normal-selection pass before the editor recommends Converge, with the human's choices unchanged).
- No runner file changes in this release.

**Iterate-review:** YES (rationale: the follow-up form of accepted-risk and the size advisory change iterate-review's dispositions and checkpoint, next to the convergence trust boundary)
**Status:** reviewed — iterate-review converged by human override at pass 19 (2026-12-06; AR-1–4 confirmed; log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md`). **Trimmed 2026-12-07 before merge**, at the owner's direction: the review had grown the playbook to about four times its ideas with edge-case and crash-recovery rules, so it was cut back to short guidance. The trim removed the split-intent line, the late-reference record forms, the plain-text/code-span field rules, the size note's stall-card wording and the Converge freshness clause, and restored the original Converge conditions with one coverage-first line added. Acceptance bullets below that name those details describe the pre-trim text.

### Phase 1 — Closeout: CHANGELOG (incl. 2.6.2 correction), README, doc sweep (~1h)
**Deliverables:**
- CHANGELOG 2.7.0, plus a dated note under 2.6.2 giving the big-diff numbers (1.47M vs 591k tokens per lens, about 2.5× tokens per large-diff lens, stated from the measured medians alone) so "~1 point per pass" isn't read as general.
- README: a playbook paragraph.
- Pre-merge doc sweep across README, both SKILL.md files, `lenses/README.md`, and memory.

**Acceptance:**
- No doc states or implies that these moves auto-apply.
- The 2.6.2 cost claim is qualified.

**Iterate-review:** NO (rationale: docs-only)
**Status:** done (2026-12-06) — CHANGELOG 2.7.0 + 2.6.2 correction, README playbook section and guardrail count, doc sweep (both SKILL.md `--lenses` wording, lens READMEs, examples index, tools README)

## Acceptance criteria

- [x] Deferral appears only as a recommendation on the existing accepted-risk card, and the size advisory only as a checkpoint-recommendation note answered with the ordinary checkpoint choice; lens skip appears only as playbook guidance that says to ask first and to run normal selection before the editor recommends Converge, leaving the human's checkpoint choices unchanged.
- [x] A follow-up deferral is an `accepted-risk (AR-<n>, follow-up <ref>)` governed by accepted-risk's existing rules unchanged; its disposition carries the drafted title, repro, scope, and reference, and the confirmation card shows them.
- [x] The size note uses the summary's reviewed count, appears at most once per review (the first checkpoint over 3k with no prior note), and halts loop mode.
- [x] Each skill's checkpoint links to its playbook section.
- [x] `tools/check-all.sh` green; no runner changes.
- [x] CHANGELOG 2.7.0 + 2.6.2 correction; README updated.

## Risks

### R1 — A skipped lens misses a fold-introduced defect in its territory
The 12-03 pass-8 security HIGH was introduced by a pass-7 fold. A security lens sitting out from pass 5 would not have seen it.
**Mitigation:** the guidance's principle 3 checks what changed since the lens last approved, before every narrowed pass, and falls back to normal selection if any change touches the lens's area or it can't tell, and principle 4 requires a normal-selection pass before recommending Converge. It is **unenforced**: an agent that ignores it behaves exactly as today with `--lenses`, which is the accepted residual. The human agrees to every skip, which is the decision point PF-shipbar requires.

### R2 — Deferral becomes a way to avoid work
"Card it" is easier than "fix it."
**Mitigation:** a deferral is an accepted risk, so it inherits every existing guard: a posture-referencing rationale, human confirmation, the pushback anti-criteria, the trust-boundary exclusion, and the Converge hard gate. It also needs a drafted card body, and the confirmation card shows the draft and the most recently recorded follow-up reference (including `TBD`), unverified, for the human to judge.

### R3 — More prompts add friction
Extra prompts could slow loops in the opposite direction.
**Mitigation:** no new card types. The size note appears at most once per review, inside the existing checkpoint recommendation, and the follow-up form reuses the existing accepted-risk card. Lens skip adds no card; it's a conversational suggestion.

### R4 — The thresholds are folk wisdom
**Mitigation:** both are stated as tunable, and their evidence is cited in the playbook (PF-shipbar allows them as logged accepted risks).

## Open questions

- **Q1.** Should a skip card be re-offered after a "keep" answer? **Moot (pass 10):** lens skip became guidance, with no card. (Answered at pass 1 by Kyle: yes, on each new streak-extending APPROVE.)
- **Q2.** Should deferral (now: accepted-risk with a follow-up) be available in iterate-plan, where deferring a plan finding means moving it to Out of scope or a follow-up plan? **Answered (pass 1, both lenses agree):** no for MVP. Moving an item to Out of scope changes what the plan commits to, while a follow-up accepted risk records a known defect that remains in the reviewed change.
- **Q3.** Should the size advisory measure the reviewed diff (after `--exclude`) or the captured one? **Answered (pass 1, both lenses agree):** reviewed, with the captured count shown for disclosure. (Pass 3: moved to the checkpoint, so the count comes from the pass summary and `--preflight` was dropped. Pass 11: it's a note in the checkpoint recommendation, not a card.)
- **Q4.** In loop mode, should a skip card halt the loop or queue for the next human checkpoint? **Lens-skip part moot (pass 10):** there's no skip card; the guidance applies at human checkpoints. **Size note:** a pass whose checkpoint carries it halts loop mode and hands back.

## Out of scope

- Model choice (handled in 2.6.x).
- Changing lens selection rules in `lenses/README.md`.
- Creating follow-up cards in Asana or GitHub automatically.
- Changing the max-pass cap or non-convergence guardrail thresholds.
- A lens-skip mechanism (runner flag, skip card, final-pass gate). Designed and reviewed in passes 1–10 here and dropped in favor of guidance. The pass records hold the design history if it's revisited.

## Closeout

- [x] CHANGELOG 2.7.0 dated; README updated.
- [x] Update memory (`reviewer-model-ab`, `codex-quota`, `trinity-expansion`): 2.7.0 shipped, playbook location.
- [x] Move plan to archive: `git mv docs/loop-economy-playbook-2026-12-04.md docs/archive/` (with its handoff and the review log, 2026-12-07).
- [x] Final commit with a "shipped" message referencing this plan.

## References

- Memory: `reviewer-model-ab` (post-pin reality check, 2026-12-04), `codex-quota` (two accounts, weekly levels).
- Evidence logs: `rlv2-wt-trainee-profile-access/docs/reviews/code-review-branch-feat-ccsg-official-block-members-2026-12-03.md` (pass 8 stall card), `rlv2-wt-official-block-members/docs/reviews/code-review-branch-feat-nci-editor-and-pub-badges-2026-12-03.md`.
- iterate-review SKILL.md: step 9 (selection, `--lenses`, which the lens-skip guidance uses), step 12 (accounting table, dispositions, decision cards), step 14 (checkpoint, loop guardrails).
- Prior plans: `docs/archive/simplification-gate-2026-09-28.md` (card-only gate pattern), `docs/archive/review-diff-exclusions-2026-09-29.md` (`--exclude`).
- CHANGELOG 2.6.2 (the cost figure to correct).

<!--
=========================================================================
TOOLING-RESERVED SECTIONS BELOW THIS LINE.
Do NOT author content here at plan-creation time. iterate-plan and
iterate-review append/maintain these sections automatically.

The stubs below show the expected format. Leave them in place;
the tooling will populate them.
=========================================================================
-->

## Review checkpoints

<!-- TOOLING-MAINTAINED by iterate-review for multi-phase plans.
Updated automatically on each iterate-review pass. Single-page view of
where each phase stands in the review lifecycle.

-->

| Phase | Iterate-review | Status | Last pass | Pass log |
|-------|----------------|--------|-----------|----------|
| Phase 0 | YES | reviewed (converged by human override over REVISE at pass 19; AR-1–4 confirmed) | 19 (2026-12-06) | [`code-review-branch-kyle-loop-economy-impl.md`](code-review-branch-kyle-loop-economy-impl.md) (archived beside this plan) |
| Phase 1 | NO | not started | — | — |

## Pre-flight review pass (the editor, YYYY-MM-DD) [HISTORICAL]

<!-- OPTIONAL self-review by the editor before execution. Useful as a final
"smell test" pass after iterate-plan converges but before any code
lands. Captures any nits that don't warrant another Codex pass but
are worth noting on the record. Delete this section if you skip the
self-review.

### Context
What state the plan was in when this pass ran.

### Findings
- ...

### What didn't change
- ...

### Verdict
APPROVE / NEEDS REVISION
-->

## Codex review pass N — answers (YYYY-MM-DD) [HISTORICAL]

<!-- TOOLING-MAINTAINED by iterate-plan. Each pass appends a new
"## Codex review pass N — answers (DATE) [HISTORICAL]" section.
Do NOT author this section manually; iterate-plan handles it.

The format below is what iterate-plan produces — kept here as
reference so the template makes the convention visible.

### Verdict
APPROVE / REVISE / BLOCK

### Findings
- **HIGH** — Title — Description — Suggested action
- **MEDIUM** — ...
- **LOW** — ...

### Plan corrections applied
- Location — Issue — Fix

### Open-question answers
- **Q1** — answer

### New questions Codex raised
- ...

### Convergence reasoning (only on APPROVE passes)
Why this pass converged.
-->

## Codex review pass 1 — answers (2026-12-04) [HISTORICAL]

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **Reinstatement signal can't detect changes since the skip** — HIGH · lens: both: In iterate-review, selection runs on the cumulative diff, so the match that selected a lens before the skip keeps `would_have_matched` true even when nothing relevant changed. In iterate-plan both lenses are `always: true`, so the flag is always true. G2/R1 ("any match → reinstate") also conflict with §1 ("content added since it was skipped"), and acceptance only checks that matches are surfaced.
   → Editor: incorporated — G2, Non-goals, §1, use case 2, R1, and acceptance now use `changed_since_skip`, computed against the lens's last approved input (diff sections in iterate-review, `requires_sections` hashes in iterate-plan; unknown counts as changed). `would_have_matched` is kept as a description only (plan-shaping card: adopt). [introduced_by_pass: null] [component: skip-reinstatement-signal]
2. **Reinstatement can arrive after Converge is already on offer** — HIGH · lens: architect: The reinstate recommendation is produced at the checkpoint after fan-out. If the remaining lenses APPROVE on the same pass that detects a relevant change, Converge can be offered before the skipped lens sees the change.
   → Editor: incorporated — a reinstate card is presented before Continue/Converge and blocks the Converge offer while unanswered. Reinstating requires a completed pass with the lens on the current input, and "keep skipped" is recorded and moves the baseline. The convergence Non-goal was amended to name this one gate (same card). [introduced_by_pass: null] [component: skip-reinstatement-signal]
3. **`--skip-lenses` lacks admission rules** — HIGH · lens: architect: Nothing checks that a skip was human-approved, the flag's composition with `--lenses` is undefined, and an empty effective lens set can publish a summary with zero lens results, leaving worst-of with no verdict.
   → Editor: incorporated — §1 Admission: known ids only, mutually exclusive with `--lenses`, the baseline summary must exist and show APPROVE, the effective set must be non-empty, and all are refused before fan-out with no summary. Human authorization is editor-side, following the `--ignore-register` precedent, and auditable via the card and pass header. Runner tests were added to Phase 0. [introduced_by_pass: null] [component: skip-admission]
4. **Size advisory needs a count that exists only after fan-out** — HIGH · lens: architect: `diff_lines.reviewed` is published in the summary after all lenses finish, and the editor's captured count can't substitute because the runner owns exclusions. The card's persistence and interrupted/abort handling are also unspecified.
   → Editor: incorporated — new `run-pass --preflight` reuses the real pass's validation and exclusion code and prints the reviewed and original counts with no Codex call and no pass consumed. The card uses the pre-fan-out block-opening exception, resumes when interrupted, and is retagged `[ABORTED]` on abort. Narrowing re-runs preflight. [introduced_by_pass: null] [component: size-advisory]
5. **Size advisory repeat rule conflicts** — HIGH · lens: both: G4 and Acceptance say pass 1 or the *first* mid-loop crossing; §3 says "once per crossing", implying a re-fire after a drop below 3,000 and a re-crossing.
   → Editor: incorporated — aligned §3 to the decided rule (G4/acceptance): at most once per review, at pass 1 or the first mid-loop crossing, and never re-fired after a drop and re-crossing. This corrects §3 to match the approved mapping, so it isn't plan-shaping. [introduced_by_pass: null] [component: size-advisory]
6. **A `TBD` card reference can clear the convergence gate** — HIGH · lens: both: G3 requires a named follow-up, but Non-goals permits `TBD`, and the Converge predicate only checks proposed/reopened. A HIGH confirmed with `TBD` lets the review close with no traceable follow-up.
   → Editor: incorporated — placeholders are allowed only while `proposed`. Confirmation needs a findable reference: a free-form tracker reference, unvalidated, or a committed markdown file the editor checks contains the card title. Folded into G3, Non-goals, §2, R2, and acceptance (plan-shaping card: discuss → adopted). [introduced_by_pass: null] [component: dc-follow-up-reference]
7. **Deferral revalidation is undefined** — HIGH · lens: architect: "Identical to accepted-risk" doesn't say which AR checks carry over (posture digest, current-and-base trust-boundary dual check), what happens when the finding or the promised fix changes, how a confirmed-but-unfixed defect is presented so lenses don't hold the aggregate at REVISE forever, or how `--once` treats proposals.
   → Editor: incorporated — §2 now has a confirmation contract: no posture digest; the trust-boundary dual check is rechecked every pass and on resume (failure → `reopened`); a materially changed finding gets a new DC id, while a changed ref or scope keeps the id and returns to `proposed`; `reviewer-prompt.md` gains a confirmed-deferral line, and unchanged re-reports are dispositioned against the existing DC; under `--once` DCs stay `proposed`. [introduced_by_pass: null] [component: dc-confirmation-contract]
8. **Provenance has no representation for deferred findings** — MEDIUM · lens: architect: The state file's fixed disposition key set (shared across both skills, read by `tools/provenance-recipe.jq`) has no `deferred-to-card` key, so reports would omit DCs or count them as accepted risks.
   → Editor: incorporated — a `deferred-to-card` disposition key in both skills (always 0 in iterate-plan), `summary_schema: 3` (adds a key only; schema 2 reads with the key as 0), and `provenance-recipe.jq` reports DCs separately. Added to Phase 0 deliverables. [introduced_by_pass: null] [component: dc-provenance]
9. **Acceptance misses skip eligibility, the recorded decision, the pass header, and playbook links** — MEDIUM · lens: product-manager: Runner tests could pass while the editor offers a skip early or omits it from the header, and nothing checks that each checkpoint links to its playbook (G1).
   → Editor: incorporated — Phase 0 and the overall acceptance now cover skip eligibility (two qualifying APPROVEs), the skip in the next pass header, the reinstate gate, and the checkpoint-to-playbook link in both skills. [introduced_by_pass: null] [component: acceptance-coverage]

### Plan corrections applied
- Phase 0, Iterate-review rationale (architect): it said the disposition and checkpoint changes were shared by both skills. It now separates the shared lens skip from the iterate-review-only deferral and size advisory.
- Who / Use cases, use case 4 (product-manager): "twice as often" was the 3–5k rate applied to a 6.7k diff. It now cites 24% at 5k+, 28% at 3–5k, vs 14% at 1–3k.
- §2 lead (editor, invariant walk): "Lifecycle and accounting are identical" became "lifecycle states and accounting rows are identical; the confirmation contract differs", to match the new contract.

### Open-question answers
- **Q1** — the lenses disagreed. product-manager: honor "keep" for the current streak and re-offer on a fresh streak. architect: re-offer on each new APPROVE, keyed by (lens, streak length). Escalated; Kyle chose architect's. Folded into §1, R3.
- **Q2** — both: keep deferral iterate-review-only for MVP. Moving a plan item to Out of scope changes commitments, while a DC tracks a defect still in the change. Recorded as answered.
- **Q3** — both: use the reviewed count after exclusions, obtained before fan-out by the same code as the real pass, with the captured count disclosed. Folded into §3 (`--preflight`).
- **Q4** — both: queue the skip card, and the lens runs until approved. A reinstate decision is resolved before Converge, and the size card halts before fan-out. Folded into §1, §3.

### New questions Codex raised
- None.

### Decision cards
- **plan-shaping fold** (findings 1+2, reinstatement design; amends G2 and the convergence Non-goal): recommendation — changed-since-approval signal in both skills, unresolved reinstatement blocks the Converge offer; alternatives — editor-judged expiry with no runner diffing / signal in iterate-review only, drop lens skip from iterate-plan; chosen: adopt — changed-since signal (folded into G2, Non-goals, §1, use case 2, R1)
- **plan-shaping fold** (finding 6, follow-up reference; amends the ticketing Non-goal): recommendation — `TBD` allowed only while proposed, confirmation needs a tracker reference or a committed `docs/followups/` record; alternatives — tracker reference only / keep `TBD`, list it at Converge; chosen: discuss → re-presented as "findable, any system" (placeholder allowed only while proposed; confirmation needs a free-form reference in any tracker, unvalidated, or a committed markdown file the editor checks contains the follow-up's title; Kyle: "rigid here, but not overly so" and no required tracker) → adopted (folded into G3, Non-goals, §2)
- **needs_human — cross-lane disagreement** (Q1, re-offer after "keep"): recommendation — product-manager's: honor keep for the rest of the streak, re-offer only on a fresh streak or human request; alternatives — architect's: re-offer on each new approval, keyed by lens + streak length / re-offer once at ×4; chosen: architect's — re-offer on each new approval, keyed by lens + streak length (folded into §1, Q1, R3)

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 2 — answers (2026-12-04) [HISTORICAL]

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **Runner summaries can't attest the baseline APPROVE** — HIGH · lens: architect: The runner summary records execution status, not the verdict; a successful `run-lens` retry changes the final verdict in the record without touching the summary, and the summary precedes the checkpoint, so it can't attest a completed pass.
   → Editor: incorporated (via alternative) — under the final-confirmation design the runner no longer attests eligibility. The streak is read from the pass record's Lens run summary lines, the durable final verdicts including retries. The baseline-APPROVE admission check was removed. [introduced_by_pass: 1] [component: skip-admission]
2. **Keep-skipped moves the baseline to a pass the lens didn't approve** — HIGH · lens: both: The next pass then fails the APPROVE admission check (and iterate-plan has no `pass-N.<lens>.input.txt` for it); keeping the old baseline instead re-presents the same acknowledged change.
   → Editor: incorporated (via alternative) — superseded: with no baselines there is no keep-skipped baseline to move. Any skipped lens must approve the final input in a confirmation run. [introduced_by_pass: 1] [component: skip-reinstatement-signal]
3. **The review-side delta misses removals and full-diff selection facts** — HIGH · lens: both: A relevant section that leaves the cumulative diff has no current section to match, and `qa`'s `non_trivial_without_tests` depends on whole-diff facts (total source lines, whether any test changed), so a disappearing test section can newly select `qa` while the partial delta says false.
   → Editor: incorporated (via alternative) — superseded: the runner delta (and its removal and whole-diff blind spots) was removed. The confirmation run reviews the full final input with ordinary context. [introduced_by_pass: 1] [component: skip-reinstatement-signal]
4. **The plan-side delta ignores input outside `requires_sections`** — HIGH · lens: architect: Each plan lens receives the whole plan plus the register; a change to `PF-shipbar` or a Non-goal can invalidate an approved design while both section hashes stay identical.
   → Editor: incorporated (via alternative) — superseded: there is no section hashing. The confirmation lens receives the whole plan and register, like any pass. [introduced_by_pass: 1] [component: skip-reinstatement-signal]
5. **Reinstatement doesn't guarantee a fresh lens result** — HIGH · lens: both (product-manager MEDIUM): Dropping the id only restores ordinary selection, so a conditional review lens may still not run; `--lenses` can't coexist with other skips; the rerun obligation isn't persisted across interruption or later input changes; acceptance doesn't check that Converge waits for the lens to complete.
   → Editor: incorporated (via alternative) — the confirmation pass uses `--lenses <ids>`, which forces the lens regardless of shifted selection, and runs with no other skips active. The obligation is derivable from the record (no APPROVE on the current input), so an interrupted confirmation is rerun. Phase 0 acceptance and the overall acceptance now check that Converge waits for it. [introduced_by_pass: 1] [component: skip-reinstatement-signal]
6. **A queued skip offer can outlive its streak** — HIGH · lens: both: A lens can qualify at P2, REVISE at P3, and the unanswered P2 card still authorizes the skip; a later fresh streak reuses the same `(lens, streak length)` key.
   → Editor: incorporated — offers are keyed by the approval event `(lens, pass number)`, revalidated when presented and when applied, and resolved `expired` after an intervening REVISE/BLOCK. Fresh streaks get fresh keys. Q1 and acceptance were updated. [introduced_by_pass: 1] [component: skip-offer-lifecycle]
7. **A confirmed file-backed deferral can lose its follow-up** — HIGH · lens: architect: The file/title check runs only at confirmation; a later fold can delete or replace the entry, and an optional anchor isn't checked at all.
   → Editor: incorporated — file references (and the anchor's section, when recorded) are rechecked at confirmation, at every later checkpoint, before dispositioning a re-report, and before Converge. A failure after confirmation returns the DC to `proposed` under the same id. A fixture was added. [introduced_by_pass: 1] [component: dc-follow-up-reference]
8. **Size-card recovery has no path past an interrupted fan-out** — HIGH · lens: architect: If the card is answered and fan-out is interrupted before the summary, the open block has neither a pending card nor results, and `run-pass` refuses to reuse a pass number once any `pass-N` artifact exists. The recorded decision also isn't bound to the inputs it was made on.
   → Editor: incorporated — the answer is recorded with the preflight fingerprint. If interrupted after the answer and before the summary, the block is retagged `[ABORTED]`, the next pass number is used, and the recorded answer carries forward if the fingerprint matches; otherwise the same firing's card is re-presented with the new count. [introduced_by_pass: 1] [component: size-advisory]
9. **Schema 3 needs reader and parity migration** — MEDIUM · lens: architect: `provenance-recipe.jq` filters for schemas 1–2 and `check-parity.py` pins schema-2 wording, so schema-3 runs would silently drop out of tallies, including non-production rollback.
   → Editor: incorporated — the migration covers the `provenance-recipe.jq` schema allowlist (1–3, key defaults to 0), `check-parity.py` schema assertions, both skills' state examples, and a mixed-version fixture. [introduced_by_pass: 1] [component: dc-provenance]
10. **An unchanged confirmed deferral can still hold the verdict at REVISE** — MEDIUM · lens: product-manager: If a lens re-reports a confirmed DC as its sole reason for REVISE, the ledger is clear but aggregate APPROVE never arrives, and use case 3 has no defined recovery.
   → Editor: incorporated — the predicate is unchanged. When a confirmed-DC re-report is the sole non-APPROVE cause, the checkpoint says so explicitly, so the human can choose Converge knowingly. New evidence or a `reopened` DC never gets the note. [introduced_by_pass: 1] [component: dc-confirmation-contract]
11. **Use case 3's follow-up pass count isn't verifiable at release** — MEDIUM · lens: product-manager: The follow-up runs later; acceptance should rest on the drafted scope and recorded reference.
   → Editor: incorporated — use case 3's success is now the recorded DC id, findable reference, small drafted scope, and Converge block. The follow-up's pass count is an outcome to observe after release. [introduced_by_pass: null] [component: acceptance-coverage]

retired: skip-reinstatement-signal (replaced by the final confirmation run — new label `skip-final-confirmation`, streak 0)

### Plan corrections applied
- Non-goals, convergence bullet (architect): the bullet now lists the added conditions per skill (confirmation run in both; no `DC-<n>` proposed/reopened in iterate-review) alongside the unchanged aggregate-APPROVE requirement.
- Phase 0 checks (architect): missing baseline was listed as both an admission refusal and an `unknown` signal. It is moot now that baselines are removed, and the checks were rewritten.
- TL;DR and §4 (product-manager): each now states that iterate-review's playbook covers all three moves and iterate-plan's covers lens skip only.
- R3 (product-manager): it omitted `unknown`-triggered reinstate cards. Rewritten for the new design: no reinstate card, and the confirmation run's cost is stated.
- TL;DR Outcome (editor, invariant walk): "finish a pass or two sooner" became "spend fewer lens calls on settled lenses", since the confirmation run trades calls, not passes.

### Open-question answers
- **Q1** — architect: re-offer on each new streak-extending APPROVE, identified by approval event, expiring when the streak ends. Consistent with Kyle's pass-1 answer; the key refinement was folded (finding 6). product-manager: no answer this pass.
- **Q2** — architect: iterate-review-only for MVP (same as pass 1; counted-pass #2).
- **Q3** — architect: reviewed count, with the same inputs carried through preflight and fan-out or revalidated on resume (same resolution plus the fingerprint condition, folded as finding 8; treated as not identical, so the streak resets to #1 here).
- **Q4** — architect: queue skip offers and run the lens until a still-eligible offer is approved; Converge waits for any required run (folded; the wording changed with the design, so the streak resets).

### New questions Codex raised
- None.

### Decision cards
- **plan-shaping fold** (findings 1–5, lens-skip reinstatement; amends G2 and the convergence Non-goal): recommendation — replace the changed-since signal with a final confirmation run (a skipped lens must run and APPROVE on the final input before Converge is offered; mid-loop reinstatement is the editor's judgment); alternatives — drop lens skip from this release (Out of scope, later plan) / keep the changed-since signal and fold all four findings (separate approval and acknowledged baselines, removed-section and whole-diff rules, whole-plan-minus-history hashing, persisted rerun obligation); chosen: adopt — final confirmation run (findings 1–5 incorporated via alternative; G2, Non-goals, §1, use case 2, R1, R3, acceptance and Phase 0 rewritten; label `skip-reinstatement-signal` retired)

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 3 — answers (2026-12-04) [HISTORICAL]

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **Confirmation has no durable join with the ordinary pass's approvals** — HIGH · lens: architect: Nothing ties the confirmation pass to the ordinary pass whose input it confirms, or records the ordinary selection, so the aggregate either drops the ordinary lenses or carries their verdicts forward without checking input identity (after a fold from a failed confirmation, or an interruption).
   → Editor: incorporated — the confirmation block records `Confirms: pass <N>`, the ordinary selected set, and the input identity (iterate-plan: post-fold plan hash; iterate-review: new summary field `reviewed_sha256`). Converge needs APPROVEs on the same identity with no fold between; verdicts are final ones from the Lens run summaries, retries included. [introduced_by_pass: 2] [component: skip-final-confirmation]
2. **No route through empty lens sets or the pass cap** — HIGH · lens: both (product-manager MEDIUM on the cap): The plan doesn't say what the editor does when subtraction would leave zero running lenses, or when confirmation has zero eligible lenses. §1 ("no Converge while any lens is skipped") contradicts the Non-goal (only still-selected skipped lenses need confirmation). Nothing covers the last capped pass approving with confirmation still outstanding.
   → Editor: incorporated — edge routes: an all-skipped selection goes straight to the confirmation pass (never an empty `run-pass`); zero confirmations needed → ordinary Converge; the confirmation pass counts against the cap, and cap-with-confirmation-outstanding hands back with Converge unavailable. §1's "while any lens is skipped" became "while a skipped, still-selected lens lacks an APPROVE", matching the Non-goal. [introduced_by_pass: 2] [component: skip-final-confirmation]
3. **Phase 0 acceptance forbids the confirmation run** — HIGH · lens: both (architect as a correction): "A skipped lens never runs while skipped" contradicts G2's required confirmation run, and acceptance doesn't check that Converge opens once confirmations approve, or that a no-longer-selected lens creates no obligation.
   → Editor: incorporated — Phase 0 acceptance: a skipped lens never runs on an *ordinary* pass, and runs in its confirmation pass; it also checks that Converge opens once confirmations approve the same identity, that a no-longer-selected lens creates no obligation, and the cap case. [introduced_by_pass: 2] [component: skip-final-confirmation]
4. **A later APPROVE can revive an expired skip offer** — HIGH · lens: both: The expiry check reads only the latest verdict, so P1/P2 APPROVE → P3 REVISE → P4 APPROVE lets the P2 offer pass even though its streak ended.
   → Editor: incorporated — an offer is valid only while its originating streak is unbroken (every completed pass after the qualifying pass where the lens ran was APPROVE). A later REVISE/BLOCK expires it permanently, even after a new APPROVE. Acceptance was updated. [introduced_by_pass: 2] [component: skip-offer-lifecycle]
5. **The size decision isn't bound to the diff actually fanned out** — HIGH · lens: architect: Preflight emits no fingerprint, and the real pass doesn't check that its prepared input matches what the human approved, so a repo change while the card is open sends a different diff under the recorded decision.
   → Editor: incorporated (by simplification) — size card replaced by a checkpoint advisory using the summary's reviewed count; nothing is bound before fan-out, so there's no binding to enforce. [introduced_by_pass: 2] [component: size-advisory]
6. **The confirmed-deferral Converge note conflicts with the convergence rule** — HIGH · lens: both: The Non-goals say Converge requires aggregate APPROVE and remove no condition, yet §2 lets the human choose Converge when a confirmed-DC re-report is the sole REVISE cause.
   → Editor: incorporated (by simplification) — deferral is now accepted-risk with a follow-up; the DC-specific Converge note is gone. The Non-goal states the existing rules (recommendation needs APPROVE, human may still choose Converge, AR hard gate) plus the one new confirmation-run hard gate. [introduced_by_pass: 2] [component: dc-confirmation-contract]
7. **A replacement DC leaves its predecessor in the ledger** — MEDIUM · lens: architect: When a material change mints a new `DC-<n>`, the predecessor's state is unspecified, so an obsolete id can keep blocking Converge or stay in reviewer context.
   → Editor: incorporated (by simplification) — no separate DC ids remain; accepted-risk's existing material-change rule (new `AR-<n>`, terminal disposition of the predecessor via its own lifecycle) applies. [introduced_by_pass: 1] [component: dc-confirmation-contract]
8. **A file title alone can clear the deferral gate** — HIGH · lens: product-manager: A fold can delete the actionable card body and leave its heading, and the title check still passes.
   → Editor: incorporated (by simplification) — the file-content check was removed; references are recorded as given (Kyle: take my word; the agent files the card). [introduced_by_pass: 2] [component: dc-follow-up-reference]

retired: size-advisory (replaced by the checkpoint advisory — new label `size-checkpoint-advisory`, streak 0)
retired: dc-follow-up-reference (removed — references recorded as given)
retired: dc-confirmation-contract (replaced by accepted-risk with a follow-up — new label `ar-follow-up`, streak 0)
retired: dc-provenance (removed — no schema change; follow-ups count as `accepted-risk`)
retired: acceptance-coverage (mislabeled: named a plan section, not a mechanism; see the labeling note under Decision cards)

### Plan corrections applied
- R1 mitigation (both): "at worst one pass later" → detection can wait through several intermediate passes, and early reinstatement shortens it.
- Phase 0 acceptance (architect; merged with finding 3): "never runs while skipped" → never on an ordinary pass.
- Use case 1 (product-manager): the example now says the confirmation run spends the saved call back if pass 3 is final, and states observable success instead of net savings.
- G4 (product-manager): "appears at most once" → at most one advisory event per review, and an interrupted checkpoint re-presents that event's card.
- Why / Context (editor, invariant walk): "For HIGHs the skill currently offers only incorporate or dispute" was inaccurate (accepted-risk exists) and is replaced with what was actually missing: a follow-up record and a playbook suggestion.
- Everywhere (editor, invariant walk after the card answers): TL;DR, use cases 3–4, G3, G4, Non-goals, §2–§4, Phase 0, acceptance, R2, R3, and Q2–Q4 were rewritten for the two replacements and the one removal.

### Open-question answers
- None this pass.

### New questions Codex raised
- None.

### Decision cards

Streaks entering this pass (committed record): `size-advisory` 2 (P1, P2), `dc-follow-up-reference` 2 (P1, P2), `dc-confirmation-contract` 2 (P1, P2), `skip-offer-lifecycle` 1 (P2), `skip-final-confirmation` 0, `skip-admission` 2, `dc-provenance` 2. Candidate streaks this pass: `size-advisory` **3**, `dc-follow-up-reference` **3**, `dc-confirmation-contract` **3**, `skip-offer-lifecycle` 2, `skip-final-confirmation` 1. Labeling note: `acceptance-coverage` (P1 F9, P2 F11) named a plan *section*, not a mechanism, which the labeling rules forbid; its findings concerned three different mechanisms. This pass's acceptance finding (3) targets the confirmation run and is labeled `skip-final-confirmation`. Finding 2's empty-set sub-case is resolved by the confirmation route, so it is labeled there, not `skip-admission`.

- **simplification card** (`size-advisory`, streak 3). Streak findings: P1-F4 pre-fan-out count (architect, HIGH, provenance null); P1-F5 repeat-rule conflict (both, HIGH, null); P2-F8 interrupted fan-out recovery (architect, HIGH, introduced_by_pass 1); P3-F5 fingerprint binding (architect, HIGH, introduced_by_pass 2). 2 of this streak's 4 findings are fold-caused.
  - Recommendation — **simplify (replace)**: the pre-fan-out card becomes a **checkpoint advisory**. At the pass-1 checkpoint, if the summary's `diff_lines.reviewed` is > 3,000, or at the first later checkpoint where it first crosses 3,000, the size card is presented with the other checkpoint cards. The scope summary iterate-review already prints before pass 1 shows the captured line count (informational, no card). No `--preflight`, fingerprint, or pre-fan-out block. *Guarantee lost:* a warning before pass 1's lens spend. *Remaining layer:* the pre-pass-1 scope summary shows the size, and the split/narrow decision still comes before passes 2+, where long loops spend most of their cost (pass 1 ≈ 1/7 of a 7-pass loop). *Accounting:* P1-F4 resolved (the summary's reviewed count is used, no pre-fan-out count needed); P1-F5 resolved (once-per-review rule kept); P2-F8 resolved (no pre-fan-out block to recover); P3-F5 resolved (the decision is made on the count the lenses actually reviewed, governing later passes; no binding needed).
  - Alternative — **simplify (remove)**: drop the card; the playbook tells the editor to mention size and recommend phasing at the pass-1 checkpoint in prose. *Guarantee lost:* a recorded, structured human decision on size. *Remaining layer:* editor prose at the checkpoint (not a card, so not logged as a decision). *Accounting:* P1-F4, P1-F5, P2-F8, P3-F5 all resolved by removal; G4's "card" wording changes.
  - Alternative — fold once more (bind preflight output to a fingerprint enforced by `run-pass`).
  - Alternative — split the plan (size advisory into its own plan).
  - chosen: simplify (replace) — Kyle: "After round 1". Size card moves to the checkpoint (pass-1 checkpoint, or first later crossing), using the summary's `diff_lines.reviewed`; `--preflight`, the fingerprint, and the pre-fan-out block are removed. Label `size-advisory` retires; the replacement is `size-checkpoint-advisory`, streak 0.
- **simplification card** (`dc-follow-up-reference`, streak 3). Streak findings: P1-F6 `TBD` clears the gate (both, HIGH, null); P2-F7 file entry lost after confirmation (architect, HIGH, introduced_by_pass 1); P3-F8 title alone passes (product-manager, HIGH, introduced_by_pass 2). 2 of 3 fold-caused.
  - Recommendation — **simplify (narrow)**: for a file reference, *the editor writes the entry*. At confirmation it appends the drafted card body under a heading carrying the `DC-<n>` id to the named file and commits it. The check, run at confirmation and once more before Converge, is that the heading exists at HEAD with its card body (title, repro, scope lines) intact. There are no per-checkpoint rechecks and no free anchors. Tracker references are unchanged (free-form, as given). *Guarantee lost:* continuous mid-loop detection of an edited entry. *Remaining layer:* the pre-Converge check catches it before the review can close. *Accounting:* P1-F6 resolved (the placeholder rule is unchanged); P2-F7 resolved (deletion is caught before Converge, which is the gate the finding protects); P3-F8 resolved (the check requires the body lines, not just a title).
  - Alternative — **simplify (remove)**: drop the file-content check; a file reference is recorded as given, like a tracker reference (the human attests). *Guarantee lost:* any verification that the follow-up exists. *Remaining layer:* human attestation at confirmation, and the Converge summary lists each DC's reference. *Accounting:* P1-F6 resolved (placeholder rule kept); P2-F7 and P3-F8 resolved by no longer claiming verification (G3's "contains the follow-up" wording becomes "names the follow-up").
  - Alternative — fold once more (define required body fields and recheck them at every checkpoint).
  - Alternative — split the plan.
  - chosen: simplify (remove) — discuss → Kyle: "This feels like a take your word for it. The agent running the skills should be able to handle this… This seems overkill to force this into the skill." File references are recorded as given, like tracker references; creating the follow-up is the agent's job with whatever tools it has (e.g. an Asana MCP). Kept from the pass-1 answer: a placeholder can't confirm. Label `dc-follow-up-reference` retires.
- **simplification card** (`dc-confirmation-contract`, streak 3). Streak findings: P1-F7 revalidation undefined (architect, HIGH, null); P2-F10 confirmed-DC re-report holds REVISE (product-manager, MEDIUM, introduced_by_pass 1); P3-F6 Converge-note vs convergence rule (both, HIGH, introduced_by_pass 2); P3-F7 predecessor DC in the ledger (architect, MEDIUM, introduced_by_pass 1). 3 of 4 fold-caused.
  - Recommendation — **simplify (narrow)**: remove the DC-specific special cases and mirror accepted-risk wherever possible. (a) Drop the sole-cause Converge note. Instead, the Non-goals distinguish **hard gates** (no `AR`/`DC` proposed or reopened, required confirmation runs done), which block every Converge path, from the **recommendation condition** (aggregate APPROVE). The human's existing ability to choose Converge at a checkpoint, against a Continue recommendation, is stated rather than added. (b) A material change marks the predecessor `superseded by DC-<m>` (terminal; it clears every ledger and drops out of reviewer context). (c) Keep the trust-boundary recheck and `--once` handling as written. *Guarantee lost:* the checkpoint's explicit sole-cause explanation (the human reads the findings instead). *Remaining layer:* the reviewer-prompt line that discourages re-reports, and the hard gates. *Accounting:* P1-F7 resolved (the contract stays, minus special cases); P2-F10 resolved (the existing human Converge choice is the recovery, now stated consistently); P3-F6 resolved (one rule, with hard gates separated from the recommendation); P3-F7 resolved (`superseded`).
  - Alternative — **simplify (remove)**: drop `deferred-to-card` from 2.7.0. The playbook recommends carding via existing paths (an `accepted-risk` with the follow-up named in its rationale). *Guarantee lost:* a distinct "will be fixed" record and the findable-reference gate. *Remaining layer:* accepted-risk's full lifecycle. *Accounting:* all four resolved by removal; G3, use case 3, and Phase 0 shrink; the `dc-follow-up-reference` and `dc-provenance` labels retire too.
  - Alternative — fold once more (add an explicit "converge with confirmed-DC override" option to the checkpoint and a predecessor rule).
  - Alternative — split the plan (deferral into its own plan).
  - chosen: simplify (replace) — discuss → Kyle: "This feels like it falls into the same camp as accepted risks that we already have rules for in this skill. We're just accepting the risk into a follow-up card." `deferred-to-card` is replaced by accepted-risk with a follow-up reference: the same `AR-<n>` ids, lifecycle, confirmation, accounting, and Converge gates, unchanged; the only addition is the reference and drafted card body. The separate DC contract, `summary_schema: 3`, the reviewer-prompt DC line, and supersession rules are all dropped. Labels `dc-confirmation-contract` and `dc-provenance` retire; the replacement is `ar-follow-up`, streak 0.

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 4 — answers (2026-12-04) [HISTORICAL]

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **Confirmation identity isn't bound to what each lens reviewed** — HIGH · lens: architect: iterate-plan's post-fold hash changes when the block is sealed (bookkeeping alone); in iterate-review the same diff bytes can come with a different intent or posture; `run-lens` retries reread inputs, so a retry's APPROVE can be joined under an identity it didn't review.
   → Editor: incorporated (by simplification) — no confirmation pass or identity join; the gate reads "latest completed pass ran with no skips", an ordinary pass under existing rules. [introduced_by_pass: 3] [component: skip-final-confirmation]
2. **The all-skipped route has no authoritative selection or join record** — HIGH · lens: both: Admission refuses the empty ordinary pass, so the editor has no current `would_have_matched` to build the forced set from and no ordinary pass for `Confirms:` to reference; nothing says when Converge opens afterward.
   → Editor: incorporated (by simplification) — if every selected lens is skipped, the editor lifts the skips and that pass is the full final pass; there's no empty `run-pass` and no special route. [introduced_by_pass: 3] [component: skip-final-confirmation]
3. **Confirmation routing removes the human's existing Converge choice** — HIGH · lens: both: Confirmation starts only after the ordinary lenses APPROVE, so if one returns REVISE and the human resolves its findings without a fold, the skipped lens can never confirm and the human can't use the override the Non-goal promises; use case 2 also overstates the gate to every selected lens.
   → Editor: incorporated (by simplification) — the gate only requires a full pass; after one completes, every existing rule including the human override applies unchanged. Use case 2 restated to scope the requirement to the latest pass running every selected lens. [introduced_by_pass: 3] [component: skip-final-confirmation]
4. **Reinstating a lens can erase a pending confirmation obligation** — HIGH · lens: architect: The gate is phrased over *currently skipped* lenses, so dropping the id at the checkpoint clears it before the lens has approved the candidate; the reinstatement itself isn't durably recorded.
   → Editor: incorporated (by simplification) — the gate reads the last completed pass, not the current skip list, so lifting a skip at a checkpoint can't clear it. Lifts are recorded at the checkpoint. [introduced_by_pass: 3] [component: skip-final-confirmation]
5. **Skip-offer eligibility is checked before its source record seals** — HIGH · lens: architect: Eligibility reads sealed blocks, but the current pass seals only after its checkpoint, so the qualifying APPROVE isn't sealed when the offer is made and a current REVISE isn't sealed when a queued offer is checked; FAILED handling also differs between the trigger and expiry rules.
   → Editor: incorporated (by simplification) — offers are live only; the current pass's merged verdict in its open block is authoritative and prior passes come from sealed blocks; *skip* takes effect next pass and is abandoned with the pass on interruption; one FAILED/aborted rule everywhere. No queue or expiry. [introduced_by_pass: 3] [component: skip-offer-lifecycle]
6. **Follow-up acceptance omits the drafted card body** — MEDIUM · lens: product-manager: The Phase 0 fixture can pass with the id and reference alone.
   → Editor: incorporated — the Phase 0 fixture and acceptance now require the drafted title, repro, and scope in the pass record. [introduced_by_pass: 3] [component: ar-follow-up]
7. **Size-advisory acceptance omits the hold-before-next-pass and resume cases** — MEDIUM · lens: product-manager: Nothing checks that an unanswered card holds the next pass or that an interrupted checkpoint re-presents the same event.
   → Editor: incorporated — Phase 0 and the overall acceptance now check that an unanswered size card holds the next pass (loop mode included) and that an interrupted checkpoint re-presents the same event. [introduced_by_pass: 3] [component: size-checkpoint-advisory]

retired: skip-final-confirmation (replaced by the full-final-pass gate — new label `skip-full-final-pass`, streak 0)

### Plan corrections applied
- Use case 1 (product-manager): no longer called a "3-pass review", so a cap can't be inferred; savings are stated in lens calls per intermediate pass skipped.
- Phase 0 rationale, Q1, Q4, R1, R3, TL;DR, G2, Non-goals, §4 (editor, invariant walk after the card): restated for the full-final-pass design; references to the confirmation run, identity, `reviewed_sha256`, queues, and expiry were removed.

### Open-question answers
- None this pass.

### New questions Codex raised
- None.

### Decision cards

Streaks entering this pass: `skip-offer-lifecycle` 2 (P2, P3), `skip-final-confirmation` 1 (P3), `ar-follow-up` 0, `size-checkpoint-advisory` 0, `skip-admission` 0. Candidate streaks: `skip-offer-lifecycle` **3**, `skip-final-confirmation` 2, `ar-follow-up` 1, `size-checkpoint-advisory` 1. **Label-drift note (cluster view):** `skip-offer-lifecycle`, `skip-final-confirmation`, `skip-admission`, and the retired `skip-reinstatement-signal` are all facets of one feature, lens skip, which has drawn HIGH findings on every pass: P1 3, P2 6, P3 4, P4 5 (all five of this pass's HIGHs). The card below is triggered by `skip-offer-lifecycle`, but its operations are framed over lens skip as a whole, because that is where the streak really is.

- **simplification card** (`skip-offer-lifecycle`, streak 3). Streak findings: P2-F6 a queued offer outlives its streak (both, HIGH, introduced_by_pass 1); P3-F4 a later APPROVE revives an expired offer (both, HIGH, introduced_by_pass 2); P4-F5 eligibility read before its source record seals, and FAILED handling inconsistent (architect, HIGH, introduced_by_pass 3). 3 of 3 fold-caused.
  - Recommendation — **simplify (narrow)**, "skip until the last pass": (a) skip offers appear only at live human checkpoints, for the pass just completed, using that pass's merged verdict plus prior sealed blocks. There's no queue, no expiry, and no offers in loop mode, and FAILED/aborted passes neither count nor reset, in one rule. (b) The confirmation run is replaced by **one hard gate: Converge requires that the latest completed pass ran with no skips** (an ordinary full-selection pass under existing rules). The editor lifts all skips at the checkpoint where it expects the next pass to be the last, and the human can lift them anytime. Join, identity, forced `--lenses`, and edge routes are all removed. *Guarantee lost:* none on safety (every selected lens reviews the final input in an ordinary pass); cost rises by one extra call per *running* lens when the editor lifts skips too late. *Remaining layer:* existing Converge rules on an ordinary pass. *Accounting:* P2-F6 resolved (no queue); P3-F4 resolved (no expiry); P4-F5 resolved (live merged verdict is authoritative, one FAILED rule). Beyond the label, the same change resolves this pass's findings 1–4 (no identity join, no all-skipped special route, the override works after any full pass, and reinstating doesn't clear the gate because the gate reads the last pass).
  - Alternative — **simplify (remove)**: drop lens skip from 2.7.0 (Out of scope). 2.7.0 ships accepted-risk follow-ups + the size advisory, which target the giant loops where the cost was. *Guarantee lost:* n/a. *Accounting:* all streak findings and findings 1–4 resolved by removal.
  - Alternative — fold once more (patch offer authority and the confirmation join again).
  - Alternative — split the plan (lens skip into its own plan stub, carrying findings 1–5).
  - chosen: simplify (narrow) — discuss → Kyle: "After a lens has … come back approved twice in a row, we … make a recommendation … if we'd like to drop that lens. And at that time, we state … this lens will be dropped until the final pass." Re-presented as his version and adopted: live-checkpoint offers only, the card states "sits out until the final pass", and Converge requires that the latest pass ran every lens. The confirmation run, identity join, and offer queue/expiry are removed. Label `skip-offer-lifecycle` retained (narrowed, streak 0); `skip-final-confirmation` retired (replaced by `skip-full-final-pass`, streak 0).

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 5 — answers (2026-12-04) [HISTORICAL]

<!-- Loop mode: activated at the pass-4 checkpoint by Kyle (max-passes 6, fresh budget); this is auto-continued pass 1 of 6. -->

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **The Converge gate can read the previous pass** — HIGH · lens: architect: The current block is still `[IN PROGRESS]` at the checkpoint, so "latest completed pass" read from sealed blocks lets a prior full pass satisfy the gate (or a just-run full pass fail it).
   → Editor: incorporated — the gate binds to the **pass under decision** (whose checkpoint is open), read from that pass's runner summary, and is applied when offering Converge, when the human chooses it (override included), and at loop-mode hand-back. [introduced_by_pass: 4] [component: skip-full-final-pass]
2. **A narrowed `--lenses` pass can look like a full pass** — HIGH · lens: product-manager: After a lift, a pass forced with `--lenses` has no skips recorded but omits lenses.
   → Editor: incorporated — a qualifying pass runs ordinary deterministic selection: neither `--skip-lenses` nor `--lenses`. Acceptance checks a narrowed pass leaves Converge unavailable. [introduced_by_pass: 4] [component: skip-full-final-pass]
3. **Skip eligibility mixes aggregate and per-lens verdicts** — HIGH · lens: architect: The current pass's *merged* verdict can be REVISE while the lens earned its second APPROVE; absent-from-selection and pre-lift approvals are undefined.
   → Editor: incorporated — eligibility uses the target lens's own final (post-retry) result: the open block's Lens run summary for the current pass, sealed summaries before. Passes where the lens didn't run (not selected, or skipped), FAILED, or aborted neither count nor reset. A lift starts a fresh streak; earlier approvals never count. [introduced_by_pass: 4] [component: skip-offer-lifecycle]
4. **Skip interruption handling conflicts with iterate-review's resume** — HIGH · lens: architect: "Abandoned with the pass" matches iterate-plan but contradicts iterate-review, which resumes the open block and keeps resolved cards.
   → Editor: incorporated — skip and lift cards follow each skill's existing pass lifecycle (iterate-plan: abandoned with the pass and re-asked at the rerun's checkpoint; iterate-review: resolved cards survive resume, pending ones are re-presented). A decision takes effect at the next fan-out only once resolved in the record. [introduced_by_pass: 4] [component: skip-offer-lifecycle]
5. **Empty-set recovery has no place to record the lift** — HIGH · lens: architect: Admission's refusal creates no block, and the last sealed record still shows the skips active.
   → Editor: incorporated — the active skip set is derived from the latest pass header plus resolved skip/lift cards at its checkpoint. On an `empty effective lens set` refusal (named in the runner's stderr), the editor retries with no `--skip-lenses`; that pass's header records `skips lifted: empty effective set`, which is the durable lift. The refused attempt has no pass number, and an interruption before the retry just reproduces the same refusal and lift. [introduced_by_pass: 4] [component: skip-full-final-pass]
6. **Size-card outcomes lack a durable transition** — MEDIUM · lens: architect: A narrowing choice's exact exclusions and a split choice's next step aren't recorded for resume.
   → Editor: incorporated — the card outcome records the exact `--exclude` specs, which the next pass's invocation reads from the record (iterate-review resume keeps resolved cards). *Split* ends the review through the abort path, with a note naming the phasing plan to start via `/create-plan`. [introduced_by_pass: 4] [component: size-checkpoint-advisory]
7. **The pass cap can hand back with no clear next choice** — MEDIUM · lens: product-manager: If the last allowed pass ran with a skip, the cap ends the run with a full pass still owed.
   → Editor: incorporated — the hand-back states "full final pass outstanding", Converge isn't offered, and the choices are Continue (one manual full pass), raise `--max-passes`, or Abort. [introduced_by_pass: 4] [component: skip-full-final-pass]
8. **Follow-up filing has no authorization point** — MEDIUM · lens: product-manager: Use case 3 has the agent file the card before the human confirms, so a rejected deferral could leave a ticket behind.
   → Editor: incorporated — proposing never files anything; the draft lives in the pass record. Filing happens only at confirmation: *confirm* completes once a reference is recorded, either one the human gives or one from the agent filing the card at that moment on the human's direction with the project's tools. Rejected or deferred proposals file nothing. Use case 3 was reworded. [introduced_by_pass: 3] [component: ar-follow-up]

### Plan corrections applied
- R1 mitigation (both): scoped to lenses selected for the final pass. The gate guarantees full ordinary selection on the input under decision; after that, existing fold and override rules apply.
- Phase 0 acceptance (architect): "returns on the pass after its skip is lifted" → "if ordinary selection picks it".
- Phase 0 runner deliverable (architect): names the `bin/run-pass` CLI entry points of both skills and leaves helper placement to implementation.

### Open-question answers
- None this pass.

### New questions Codex raised
- None.

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 6 — answers (2026-12-04) [HISTORICAL]

<!-- Loop mode: auto-continued pass 2 of 6. Halted at fold time: simplification cards on `ar-follow-up` and `size-checkpoint-advisory`. -->

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **The convergence gate still has two definitions** — HIGH · lens: both: §1 and Phase 0 bind the gate to the pass under decision with ordinary selection, but G2, the Non-goals, and the overall acceptance still say "latest completed pass ran with no skips", which a sealed earlier pass or a `--lenses` pass can satisfy.
   → Editor: incorporated — the editor's pass-5 fold missed the invariant walk. G2, the Non-goals, and both acceptance lists now use the one predicate: the pass under decision ran ordinary selection. The runner summary gains `selection_mode: ordinary | skip | forced` as the evidence (`skip` whenever `--skip-lenses` was passed, even if it removed nothing). [introduced_by_pass: 5] [component: skip-full-final-pass]
2. **G2's streak disagrees with §1's per-lens streak** — HIGH · lens: product-manager (architect as a correction): G2 says "two consecutive completed passes"; §1 counts consecutive runs of the lens and skips passes where it was unselected.
   → Editor: incorporated — pass-5 invariant-walk miss. G2 and both acceptance lists point to §1's per-lens qualifying streak, and a fixture covers an intervening pass where the lens was unselected (P1 APPROVE, P2 unselected, P3 APPROVE → card at P3). [introduced_by_pass: 5] [component: skip-offer-lifecycle]
3. **Skip state has no defined end** — HIGH · lens: architect: A skip resolved before an Abort at the same checkpoint, a later invocation on the same log, or `--once` could all replay an old skip.
   → Editor: incorporated — simplified. Skips live only within **one live invocation** of the skill: they end at Converge, Abort, or the end of the session, and any new invocation (including a resume after interruption) starts with no skips; `--once` never applies a skip. Headers still record skips for audit, but nothing replays them. This also replaces pass 5's per-skill interruption rule and the "derived from the record" rule. [introduced_by_pass: 5] [component: skip-full-final-pass]
4. **A new skip offer can conflict with a promised full pass** — HIGH · lens: architect: At a cap hand-back with a full pass outstanding, a running lens could earn a skip offer that would apply to that same next pass.
   → Editor: incorporated — no skip offer is made at a checkpoint where the next pass must be full (a full pass is outstanding, or skips are being lifted). The full pass takes precedence. [introduced_by_pass: 5] [component: skip-offer-lifecycle]
5. **Follow-up filing can repeat after a partial confirmation** — MEDIUM · lens: architect: Filing inside the confirmation transition means a lost response or a register-write failure leaves the card pending, and replaying it can file a second ticket under the same AR id.
   → Editor: incorporated (by simplification) — filing moved out of the card step entirely (§2, Non-goals, use case 3). [introduced_by_pass: 5] [component: ar-follow-up]
6. **A recorded narrowing has no recovery after an exclusion refusal** — MEDIUM · lens: architect: Replaying recorded `--exclude` specs can repeat a refusal (the matched file was removed by a fold, or an audit entry is missing) with no way to amend the resolved event.
   → Editor: incorporated (by simplification) — no recorded specs to replay; narrowing uses ordinary per-pass `--exclude` and its refusal handling. [introduced_by_pass: 5] [component: size-checkpoint-advisory]
7. **Size-advisory acceptance omits the effects of its choices** — MEDIUM · lens: product-manager: Nothing checks that recorded exclusions take effect or that *split* ends the review.
   → Editor: incorporated (by simplification) — acceptance checks that *split* ends the review with the phasing-plan note and *proceed* continues; the exclusion-carryover check no longer applies. [introduced_by_pass: 5] [component: size-checkpoint-advisory]

### Plan corrections applied
- Use case 2 (editor, invariant walk): its success line now uses the pass-under-decision predicate.
- Phase 0 runner deliverable (architect): `--skip-lenses` is scoped to both `run-pass` entry points; `run-lens` retries target only lenses the pass dispatched.

### Open-question answers
- None this pass.

### New questions Codex raised
- None.

### Decision cards

Streaks entering this pass: `ar-follow-up` 2 (P4, P5), `size-checkpoint-advisory` 2 (P4, P5), `skip-full-final-pass` 1 (P5), `skip-offer-lifecycle` 1 (P5). Candidate streaks: `ar-follow-up` **3**, `size-checkpoint-advisory` **3**, `skip-full-final-pass` 2, `skip-offer-lifecycle` 2.

- **simplification card** (`ar-follow-up`, streak 3). Streak findings: P4-F6 acceptance omits the drafted body (product-manager, MEDIUM, introduced_by_pass 3); P5-F8 filing has no authorization point (product-manager, MEDIUM, introduced_by_pass 3); P6-F5 filing can repeat after a partial confirmation (architect, MEDIUM, introduced_by_pass 5). 3 of 3 fold-caused.
  - Recommendation — **simplify (narrow)**: take filing out of the confirmation step. The skill never files anything. *Confirm* needs a reference already in hand. If the human wants the agent to file the card, they say so, the agent files it with the project's tools and reports the reference, and then the human confirms with it. No external write happens inside a card transition. *Guarantee lost:* the one-click "confirm and file" convenience. *Remaining layer:* the agent's ordinary tool use, on explicit request. *Accounting:* P4-F6 unaffected (already incorporated in pass 4; the drafted body stays in the record); P5-F8 resolved (filing only on explicit request, outside the card); P6-F5 resolved (no partial-confirmation window inside the skill).
  - Alternative — **simplify (remove)**: drop the reference requirement. A follow-up is free text in the accepted-risk rationale, and the placeholder rule goes. *Guarantee lost:* any assurance that a follow-up was actually named. *Accounting:* P4-F6 unaffected; P5-F8 and P6-F5 resolved by removal.
  - Alternative — fold once more (an idempotency rule keyed on the AR id for filing retries).
  - Alternative — split the plan.
  - chosen: simplify (narrow) — Kyle: "The agent should have instructions or other skills on how to file the follow-up tickets/cards." The skill never files; filing follows the project's own instructions or skills, outside any card step; *confirm* needs a reference already in hand. Label `ar-follow-up` retained (narrowed, streak 0).
- **simplification card** (`size-checkpoint-advisory`, streak 3). Streak findings: P4-F7 acceptance omits hold and resume (product-manager, MEDIUM, introduced_by_pass 3); P5-F6 outcomes lack a durable transition (architect, MEDIUM, introduced_by_pass 4); P6-F6 recorded narrowing can't recover from a refusal (architect, MEDIUM, introduced_by_pass 5); P6-F7 acceptance omits choice effects (product-manager, MEDIUM, introduced_by_pass 5). 4 of 4 fold-caused.
  - Recommendation — **simplify (narrow)**: the card records a *decision*, not machinery to replay. Its options become **split** (end the review via the abort path, with a note naming the phasing plan to start with `/create-plan`), **proceed**, or **abort**. Narrowing stops being a card outcome: `--exclude` already exists and the editor can recommend it on any pass under iterate-review's ordinary exclusion rules, including their refusal handling. *Guarantee lost:* a card-recorded narrowing that carries forward automatically. *Remaining layer:* iterate-review's existing per-pass `--exclude`, recorded in each pass header. *Accounting:* P4-F7 unaffected (already incorporated; the card still holds the next pass and re-presents on resume); P5-F6 resolved (no exclusions carried by the card, and split maps to abort plus a note); P6-F6 resolved (no recorded specs to replay); P6-F7 resolved (acceptance only needs to check that split ends the review and proceed continues).
  - Alternative — **simplify (remove)**: no card; the editor mentions size and phasing in prose at the pass-1 checkpoint. *Accounting:* all four resolved by removal (the checks no longer apply).
  - Alternative — fold once more (amend/withdraw rules for recorded exclusions).
  - Alternative — split the plan.
  - chosen: simplify (narrow) — Kyle: "Split / proceed / abort". The card records a decision only; narrowing is the existing per-pass `--exclude`, not a card outcome. Label `size-checkpoint-advisory` retained (narrowed, streak 0).

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 7 — answers (2026-12-04) [HISTORICAL]

<!-- Loop mode: auto-continued pass 3 of 6. Halted at fold time: simplification card on `skip-full-final-pass`. -->

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **The full-pass gate has no recovery for forced or pre-upgrade passes** — HIGH · lens: both (product-manager MEDIUM): A `--lenses` pass, even in a review that never skipped, now blocks Converge with no defined route back; a resumed pre-upgrade summary has no `selection_mode` at all.
   → Editor: incorporated (by simplification) — forced `--lenses` and pre-upgrade passes are outside skip invocations and behave as today; inside a skip invocation a forced pass takes the single route back to an ordinary pass. Acceptance includes a `--lenses`-only fixture. [introduced_by_pass: 6] [component: skip-full-final-pass]
2. **A recorded split can survive an interruption without ending the review** — HIGH · lens: architect: If the session stops after *split* or *abort* is recorded but before the abort path completes, resume finds a resolved card and an open review.
   → Editor: incorporated — *split* and *abort* are terminal. Once recorded, resume finishes the abort path (plus the phasing-plan note for split) before any fan-out or Converge, without re-presenting the card. [introduced_by_pass: 6] [component: size-checkpoint-advisory]
3. **Empty-set recovery contradicts the skip lifetime** — HIGH · lens: both (architect as a correction): Admission says an interruption before the retry reproduces the refusal, but Lifetime says a resume starts with no skips.
   → Editor: incorporated (by simplification) — immediate retry within the invocation; the contradicting sentence was removed, since a new invocation never has skips. [introduced_by_pass: 6] [component: skip-full-final-pass]
4. **The size card is ambiguous on an approving checkpoint** — MEDIUM · lens: product-manager: When the crossing pass also qualifies for Converge, it's unclear whether Converge waits and what *proceed* permits.
   → Editor: incorporated — the card is presented before the Continue/Converge/Abort choice, which waits for its answer; *proceed* returns to the normal choices (Converge included if otherwise allowed). Acceptance covers an approving crossing pass. [introduced_by_pass: 6] [component: size-checkpoint-advisory]

### Plan corrections applied
- TL;DR, use case 2, R3 (architect): "runs every lens" → "every lens ordinary selection picks".
- §3 Loop mode and Q4 (both): narrowing removed as a reason the size card halts; the halt is tied to split/abort.
- Phase 0 heading (product-manager): names the size advisory.
- G2, Non-goals, use case 2, R1, §1, and both acceptance lists (editor, invariant walk after the card): restated with the skip-session scope.

### Open-question answers
- None this pass.

### New questions Codex raised
- None.

### Decision cards

Streaks entering this pass: `skip-full-final-pass` 2 (P5, P6), `skip-offer-lifecycle` 2 (P5, P6), `size-checkpoint-advisory` 0 (narrowed at P6), `ar-follow-up` 0. Candidate streaks: `skip-full-final-pass` **3**, `size-checkpoint-advisory` 1, `skip-offer-lifecycle` 0 (no finding this pass: reset).

- **simplification card** (`skip-full-final-pass`, streak 3). Streak findings: P5-F1 gate reads the previous pass (architect, HIGH, introduced_by_pass 4); P5-F2 a narrowed `--lenses` pass looks full (product-manager, HIGH, 4); P5-F5 no place to record the empty-set lift (architect, HIGH, 4); P5-F7 the cap hand-back has no next choice (product-manager, MEDIUM, 4); P6-F1 two gate definitions (both, HIGH, 5); P6-F3 skip state has no end (architect, HIGH, 5); P7-F1 forced/pre-upgrade recovery (both, HIGH, 6); P7-F3 empty-set recovery vs lifetime (both, HIGH, 6). 8 of this streak's 8 findings are fold-caused.
  - Recommendation — **simplify (narrow)**: **the gate applies only in an invocation that actually used a skip.** In that invocation, Converge (override included) requires that the pass under decision ran `selection_mode: ordinary`. Every other review, including any that only uses `--lenses` and any resumed or pre-upgrade checkpoint (a new invocation never has skips), behaves exactly as today. Inside a skip invocation, any non-ordinary pass under decision (skipped or forced) gets the same single route: the recommendation is Continue with ordinary selection, or, at the cap, the hand-back "ordinary final pass outstanding: Continue / raise cap / Abort". The empty-set refusal is retried immediately without skips in the same invocation, and the "interruption reproduces the refusal" sentence is deleted, since a new invocation has no skips. *Guarantee lost:* none relative to today. Forced-`--lenses` passes keep their current behavior, which this plan never set out to change. *Remaining layer:* the existing Converge rules. *Accounting:* P5-F1 resolved (still the pass under decision); P5-F2 resolved (inside a skip invocation a forced pass still doesn't qualify); P5-F5 resolved (immediate retry; the pass header records the lift); P5-F7 resolved (one hand-back for any non-ordinary pass); P6-F1 resolved (one predicate, scoped); P6-F3 resolved (lifetime unchanged); P7-F1 resolved (forced/pre-upgrade passes are outside skip invocations, or use the single route inside one); P7-F3 resolved (sentence removed).
  - Alternative — **simplify (remove)**: drop lens skip from 2.7.0 (Out of scope). *Accounting:* all eight resolved by removal.
  - Alternative — fold once more (define legacy/forced recovery on the global gate).
  - Alternative — split the plan (lens skip into its own plan stub).
  - chosen: simplify (narrow) — Kyle: "Only when a skip was used". The gate is scoped to invocations that applied a skip; one route for any non-ordinary pass there; the empty-set retry is immediate, and the interruption sentence was deleted. Label `skip-full-final-pass` retained (narrowed, streak 0).

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 8 — answers (2026-12-04) [HISTORICAL]

<!-- Loop mode: auto-continued pass 4 of 6. No guardrail fired. -->

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **Resuming a skipped checkpoint bypasses the final-pass gate** — HIGH · lens: both: iterate-review resumes an interrupted checkpoint in a new invocation, which has no skips, so "only in an invocation that applied a skip" vanishes and the narrowed pass can converge.
   → Editor: incorporated — the gate now reads the **record**, not session memory: Converge is unavailable while a skip is outstanding (a `selection_mode: skip` pass since the most recent ordinary one, the pass under decision included). That survives resume; pre-upgrade and never-skip reviews are unaffected. Acceptance has a resume fixture. [introduced_by_pass: 7] [component: skip-full-final-pass]
2. **The single Continue route lifts skips at the first checkpoint** — HIGH · lens: both: Pass 7's route ("recommend Continue with ordinary selection, lifting any skips") fires on every non-ordinary pass, ending a skip after one pass and contradicting "sits out until the final pass" and use case 2.
   → Editor: incorporated — Continue keeps active skips; only when a skip is outstanding *and* Converge would otherwise be offered (or the human chooses it) does the recommendation become Continue with ordinary selection. Use case 2 and acceptance have a P2-skip → P3 REVISE keeps it → P4 lift → P5 ordinary sequence. [introduced_by_pass: 7] [component: skip-full-final-pass]
3. **A no-op skip has ambiguous gate behavior** — MEDIUM · lens: architect: `selection_mode: skip` was recorded even when the flag removed nothing.
   → Editor: incorporated — `skip` only when `--skip-lenses` removed at least one selected lens; a no-op is `ordinary` (every selected lens ran). Fixture added. [introduced_by_pass: 6] [component: skip-full-final-pass]
4. **Playbook acceptance checks links but not guidance** — MEDIUM · lens: product-manager: A checkpoint could link to a playbook that omits the moves' guidance or lists review-only moves in iterate-plan.
   → Editor: incorporated — Phase 0 acceptance checks each playbook covers exactly its skill's moves, with when-to and when-not-to guidance for each. [introduced_by_pass: null] [component: playbook-section]

### Plan corrections applied
- G2, Non-goals, §1 (Mechanism, Lifetime, Admission, Final pass), use case 2, Phase 0 acceptance, overall acceptance, R1 (editor, invariant walk): restated with the record-derived "skip outstanding" gate and Continue-keeps-skips.

### Open-question answers
- None this pass.

### New questions Codex raised
- None.

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 9 — answers (2026-12-04) [HISTORICAL]

<!-- Loop mode: auto-continued pass 5 of 6. No guardrail fired. -->

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **A later forced pass can clear the final-pass gate** — HIGH · lens: both: Skip P3 → ordinary REVISE P4 → forced `--lenses` P5 converges, because "since the most recent ordinary pass" sees no skip after P4.
   → Editor: incorporated — the gate is sticky per review: once any pass in the record is `selection_mode: skip`, every Converge requires the pass under decision to be ordinary. An earlier ordinary pass never discharges it. Never-skip and pre-upgrade reviews are unchanged. Fixture added. [introduced_by_pass: 8] [component: skip-full-final-pass]
2. **Empty-set recovery depends on the pass number staying reusable** — MEDIUM · lens: architect: A refusal that leaves any `pass-N` artifact would block the immediate retry at the same number.
   → Editor: incorporated — admission resolves before any `pass-N` artifact is written; check: refusal then ordinary pass at the same number, both runners. [introduced_by_pass: 7] [component: skip-admission]
3. **Re-offer acceptance conflicts with full-pass precedence** — HIGH · lens: product-manager: The overall acceptance requires a re-offer whenever the streak grows, but §1 forbids offers where the next pass must be ordinary.
   → Editor: incorporated — the overall criterion is conditional: no re-offer where the next pass must be ordinary. [introduced_by_pass: 6] [component: skip-offer-lifecycle]
4. **Size-advisory acceptance omits Abort** — MEDIUM · lens: product-manager: Only split's terminal resume was checked.
   → Editor: incorporated — acceptance covers abort and split alike: resume finishes the closure without re-presenting, starting a pass, or offering Converge. [introduced_by_pass: 7] [component: size-checkpoint-advisory]

### Plan corrections applied
- G2, Non-goals, §1, use case 2, R1, both acceptance lists (editor, invariant walk): "skip outstanding since the most recent ordinary pass" → "once the review has any skip-mode pass".

### Open-question answers
- None this pass.

### New questions Codex raised
- None.

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 10 — answers (2026-12-04) [HISTORICAL]

<!-- Loop mode: auto-continued pass 6 of 6 — max-pass cap reached; handed back to Kyle, who chose one manual pass next. Also halted at fold time: simplification card on `skip-full-final-pass`. -->

### Verdict
REVISE (architect REVISE · product-manager **APPROVE**; no FAILED lenses)

### Findings
1. **The sticky gate depends on prunable runner summaries** — HIGH · lens: architect: `prune-state` can delete the summaries the gate reads while the log survives; the pass header carries a skip annotation but no authoritative selection mode.
   → Editor: incorporated (by simplification) — removed with the mechanism: no gate, no runner summary dependency. [introduced_by_pass: 9] [component: skip-full-final-pass]
2. **Size-card abort recovery can miss a recorded terminal choice** — HIGH · lens: architect: A crash between sealing the block and writing `final_action: aborted` leaves a terminal card in a block resume never reopens, and Setup's empty-diff exit runs before the log is read.
   → Editor: incorporated — a Setup-time check runs first (before the empty-diff exit), reads the latest block sealed or not, and completes a resolved terminal size card's closure; the note and state writes are idempotent. [introduced_by_pass: 7] [component: size-checkpoint-advisory]
3. **A skipped REVISE checkpoint can still display Converge** — HIGH · lens: architect: Step 14 shows Converge beside a Continue recommendation, and §1 ties unavailability only to APPROVE or a Converge attempt.
   → Editor: incorporated (by simplification) — removed with the mechanism: no gate to render. [introduced_by_pass: 9] [component: skip-full-final-pass]
4. **Forced selection has no transition while skips are active** — MEDIUM · lens: architect: `--lenses` and `--skip-lenses` are exclusive, so a forced request naming a skipped lens either refuses or runs the lens while "skipped".
   → Editor: incorporated — a deliberate `--lenses` request reinstates any forced lens on the skip list (lift recorded at the checkpoint) and runs `--lenses` alone, as a forced pass under the gate; then superseded the same pass when the mechanism was removed (the card below). [introduced_by_pass: 4] [component: skip-admission]
5. **The size trigger omits the checkpoint-free `--once` path** — MEDIUM · lens: architect: An oversized `--once` pass followed by a normal invocation crosses no new threshold, so no card is shown.
   → Editor: incorporated — the event fires at the first checkpoint whose pass exceeds 3,000 with no prior event; `--once` is exempt. [introduced_by_pass: 7] [component: size-checkpoint-advisory]
6. **Skip eligibility is unclear at a loop-mode hand-back** — MEDIUM · lens: product-manager: A streak earned during unattended passes, by a lens not run on the hand-back pass, has no stated offer behavior.
   → Editor: incorporated — at hand-back, any lens with an intact qualifying streak gets an offer (subject to precedence), including one that didn't run on the hand-back pass; then superseded the same pass when the mechanism was removed (the card below). [introduced_by_pass: 4] [component: skip-offer-lifecycle]
7. **Follow-up acceptance doesn't check the promised XS/S scope** — MEDIUM · lens: product-manager: A draft scoped L would pass.
   → Editor: incorporated — the fixture checks the draft is scoped XS or S; the playbook says not to recommend deferral when it can't honestly be. [introduced_by_pass: 3] [component: ar-follow-up]

retired: skip-full-final-pass (removed — lens skip became playbook guidance)
retired: skip-offer-lifecycle (removed)
retired: skip-admission (removed)

### Plan corrections applied
- Whole plan body (editor, after the card): TL;DR, Why, use cases (old 1–2 merged into a guidance example, renumbered), PF-shipbar wording ("recommended… on a card, or by asking in conversation for lens skip"), G1, G2, Non-goals, §1, §4, Phase 0 (~4h → ~3h, no runner changes, no parity rule), Phase 1 README, acceptance, R1, R3, Q1, Q4, Out of scope, References.
- Phase 1 CHANGELOG note (product-manager): "~1.5–2× window" had no stated basis; replaced with the measured token medians alone (1.47M vs 591k, about 2.5×).

### Open-question answers
- None this pass.

### New questions Codex raised
- None.

### Decision cards

Streaks entering this pass: `skip-full-final-pass` 2 (P8, P9), `size-checkpoint-advisory` 1 (P9), `skip-admission` 1 (P9), `skip-offer-lifecycle` 1 (P9), `ar-follow-up` 0. Candidate streaks: `skip-full-final-pass` **3**, `size-checkpoint-advisory` 2, `skip-admission` 2, `skip-offer-lifecycle` 2, `ar-follow-up` 1.

- **simplification card** (`skip-full-final-pass`, streak 3). Streak findings: P8-F1 resume bypasses the gate (both, HIGH, introduced_by_pass 7); P8-F2 single route lifts skips too early (both, HIGH, 7); P8-F3 no-op skip ambiguity (architect, MEDIUM, 6); P9-F1 a later forced pass clears the gate (both, HIGH, 8); P10-F1 the gate depends on prunable summaries (architect, HIGH, 9); P10-F3 a skipped REVISE checkpoint still shows Converge (architect, HIGH, 9). 6 of 6 fold-caused.
  - Recommendation — **simplify (narrow)**: make the gate **one editor-owned line and one predicate**. Every pass header (iterate-plan block and iterate-review log) records `Selection: ordinary | skip | forced`, copied from the runner summary at fold time. Headers live in the plan or log, which is never pruned, so the summary is no longer the gate's source. The gate is: *if any header in the record says `skip`, Converge is neither shown nor accepted unless the pass under decision's header says `ordinary`.* The same predicate governs rendering and acceptance. Separately, the editor *recommends* an ordinary pass only when the pass would otherwise converge. A header missing the line is pre-upgrade, so the gate never applies to it. *Guarantee lost:* none. *Remaining layer:* the runner summary as a cross-check while it exists. *Accounting:* P8-F1 resolved (still record-derived); P8-F2 resolved (recommendation separated from the predicate); P8-F3 resolved (mode semantics unchanged); P9-F1 resolved (sticky per review); P10-F1 resolved (durable header line); P10-F3 resolved (one predicate for rendering and acceptance).
  - Alternative — **simplify (remove)**: drop lens skip from 2.7.0 (Out of scope). 2.7.0 ships follow-up accepted risks + the size advisory. *Accounting:* all six resolved by removal.
  - Alternative — fold once more (fix #1 and #3 directly in the runner-summary design).
  - Alternative — split the plan (lens skip into its own plan stub, carrying these findings).
  - chosen: simplify (remove) — discuss → Kyle: "this lens skip is way complicated… maybe the right call is that I just teach the agent… we make it available so they can skip a lens… maybe we do just drop it from this." Adopted as: drop the mechanism and keep lens skip as an unenforced playbook paragraph (suggest `--lenses`, ask first, normal selection before Converge). Labels `skip-full-final-pass`, `skip-offer-lifecycle`, and `skip-admission` retire.

### Lens run summary
- architect: REVISE · product-manager: APPROVE

## Codex review pass 11 — answers (2026-12-04) [HISTORICAL]

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **An older state file can block terminal recovery** — HIGH · lens: architect: "Write the aborted state only if absent" fails when a prior `--once` or older abort already left a state file at that path.
   → Editor: incorporated (by simplification) — no card terminal state or special state write; the ordinary Abort path. [introduced_by_pass: 10] [component: size-checkpoint-advisory]
2. **Terminal recovery must follow log identity validation** — HIGH · lens: architect: Running the recovery check first in Setup could finish another review's split/abort before step 7's default-log collision check.
   → Editor: incorporated (by simplification) — no Setup-time recovery; Setup order unchanged. [introduced_by_pass: 10] [component: size-checkpoint-advisory]
3. **An empty diff can bypass an unanswered size card** — HIGH · lens: architect: A pending card is lost if the diff empties before resume (Setup step 3 exits first); `--once` ordering is undefined.
   → Editor: incorporated (by simplification) — no pending card to lose; the note is part of an ordinary checkpoint. [introduced_by_pass: 10] [component: size-checkpoint-advisory]
4. **Terminal size choices need an order relative to other cards** — MEDIUM · lens: architect: Choosing split while an accepted-risk card is also pending leaves sealing undefined.
   → Editor: incorporated (by simplification) — no separate card to order. [introduced_by_pass: 10] [component: size-checkpoint-advisory]
5. **G4 can suppress the advisory after an oversized `--once` pass** — HIGH · lens: product-manager (architect as a correction): G4 still says "first crosses", contradicting §3's first-eligible-checkpoint rule.
   → Editor: incorporated (by simplification) — G4 rewritten to the same rule as §3 (first checkpoint over 3k with no prior note, `--once` exempt). [introduced_by_pass: 10] [component: size-checkpoint-advisory]
6. **Lens-skip acceptance omits eligibility and affirmative consent** — MEDIUM · lens: product-manager: The check could pass with guidance allowing a suggestion after one approval or treating silence as consent.
   → Editor: incorporated — the Phase 0 playbook check names two consecutive APPROVEs, the territory and trust-boundary limits, affirmative agreement (silence isn't agreement), and the normal-selection pass before Converge. [introduced_by_pass: 10] [component: playbook-section]

retired: size-checkpoint-advisory (replaced by a checkpoint-recommendation note — new label `size-checkpoint-note`, streak 0)

### Plan corrections applied
- §4/Phase 0 parity (architect): `check-parity.py`'s `card-sixth-moment` check would break on a seventh card. Moot: no new card type is added.
- TL;DR, use case 3, PF-shipbar, G4, Non-goals, §3, §4, Phase 0, acceptance, R3, Q3, Q4 (editor, invariant walk after the card): restated for the checkpoint note.

### Open-question answers
- **Q1** — architect: moot (guidance, no card). Matches the pass-10 note.
- **Q2** — architect: iterate-review only for MVP. Consistent with prior passes.
- **Q3** — architect: reviewed count, with the original disclosed and both persisted with the pending card. Folded via the card below.
- **Q4** — architect: the size card halts loop mode until answered; lens skip has no card. Consistent.

### New questions Codex raised
- None.

### Decision cards

Streaks: `size-checkpoint-advisory` entering 2 (P9, P10) → candidate **3**; `playbook-section` 0 → 1; `ar-follow-up` 1 → 0 (no finding this pass).

- **simplification card** (`size-checkpoint-advisory`, streak 3). Streak findings: P9-F4 abort acceptance (product-manager, MEDIUM, introduced_by_pass 7); P10-F2 terminal recovery after sealing (architect, HIGH, 7); P10-F5 `--once` path (architect, MEDIUM, 7); P11-F1 stale state file (architect, HIGH, 10); P11-F2 recovery before log validation (architect, HIGH, 10); P11-F3 empty diff loses a pending card (architect, HIGH, 10); P11-F4 order vs other cards (architect, MEDIUM, 10); P11-F5 G4 wording (product-manager, HIGH, 10). 8 of 8 fold-caused.
  - Recommendation — **simplify (narrow)**: the size advisory stops being a separate card and becomes a **note in the ordinary checkpoint recommendation**. At the first checkpoint whose pass reviewed more than 3,000 lines (no earlier note in the log; `--once` has no checkpoint, so it's exempt), the pass block records `Size advisory: <reviewed> reviewed lines (<original> captured) > 3,000`, and the checkpoint's recommendation says so and recommends splitting. *Split* means choosing the existing **Abort**, with a one-line note naming the phasing plan to start via `/create-plan`. *Proceed* means choosing Continue or Converge as usual. The human's existing checkpoint choice is the logged decision. There's no pending card, no terminal state, and no new recovery: interruption, empty diffs, and stale state files behave exactly as today's checkpoint does. *Guarantee lost:* a separately recorded size decision (the checkpoint choice plus the note stand in for it). *Remaining layer:* the existing checkpoint and abort path. *Accounting:* P9-F4 resolved (ordinary Abort); P10-F2 resolved (no terminal card); P10-F5 resolved (first checkpoint over 3k with no prior note); P11-F1, P11-F2, P11-F3, and P11-F4 resolved (no recovery, no Setup reordering, no pending card, no card ordering); P11-F5 resolved (G4 rewritten to the same rule). The parity correction is moot (no new named card).
  - Alternative — **simplify (remove)**: no size advisory at all in 2.7.0; the playbook says to mention size in prose. *Accounting:* all eight resolved by removal.
  - Alternative — fold once more (Setup reordering, state-identity matching, and card ordering).
  - Alternative — split the plan.
  - chosen: simplify (narrow) — Kyle: "Checkpoint note". The size advisory is a note in the ordinary checkpoint recommendation (split = existing Abort + `/create-plan` note; proceed = Continue); no card, terminal state, or recovery rules; a loop-mode halt on the noted checkpoint. Label `size-checkpoint-advisory` retires; the replacement is `size-checkpoint-note`, streak 0.

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 12 — answers (2026-12-04) [HISTORICAL]

<!-- Process note: run without the pass-11 checkpoint Kyle had asked for (his instruction was one manual pass, then check in). Editor error; disclosed to Kyle, and the checkpoint is presented after this pass. -->

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **The follow-up reference has no durable location** — HIGH · lens: architect: An unattended pass can seal the proposal with a placeholder; where the later reference lives, and whether both confirm outcomes check it, is unspecified.
   → Editor: incorporated — the authoritative reference is recorded in the AR's confirmation outcome; both affirmative outcomes require a non-placeholder reference there; sealed blocks are never edited. [introduced_by_pass: 5] [component: ar-follow-up]
2. **An interrupted checkpoint can consume the size note** — HIGH · lens: both (product-manager MEDIUM): A note logged before the checkpoint was shown would suppress itself on resume.
   → Editor: incorporated — only an earlier pass's note suppresses; the current open pass's note is reused on resume and still halts loop mode. [introduced_by_pass: 11] [component: size-checkpoint-note]
3. **A forced list can omit a second lens without agreement** — MEDIUM · lens: architect: `--lenses` is an exact list; building it from the previous pass's participants can drop a newly selected conditional lens.
   → Editor: incorporated — the guidance builds the list from the next pass's normal selection minus only the agreed lens, or runs normal selection when unsure. [introduced_by_pass: 10] [component: playbook-section]
4. **Lens-skip acceptance conflicts with the human's Converge choice** — HIGH · lens: product-manager: The overall criterion said "before Converge", which could license withholding the human's choice.
   → Editor: incorporated — "before the editor *recommends* Converge; the human's checkpoint choices unchanged", in the guidance and both acceptance lists. [introduced_by_pass: 10] [component: playbook-section]
5. **The size note can log a plan the human never chose** — MEDIUM · lens: product-manager: Every Abort at a noted checkpoint would be recorded as a split.
   → Editor: incorporated — the phasing-plan note is written only when the human says the Abort is to split. [introduced_by_pass: 11] [component: size-checkpoint-note]
6. **A two-pass skip can outlast the conditions for offering it** — MEDIUM · lens: product-manager: An intervening fold can touch the omitted lens's area.
   → Editor: incorporated — the guidance re-checks at every checkpoint and brings the lens back when a fold touches its territory or adds trust-boundary work; this is in the acceptance check. [introduced_by_pass: 10] [component: playbook-section]

### Plan corrections applied
- Non-goals (both): "points to iterate-plan" → "a phasing plan via `/create-plan`".
- Phase 0 (architect): the loop-guardrail parity statement is scoped to shared guardrails, with the size-note halt listed as iterate-review-only.

### Open-question answers
- Q1–Q4 — both lenses: answered identically to the current plan text (Q1 moot; Q2 iterate-review only; Q3 reviewed count with captured disclosed; Q4 the size note halts loop mode, and lens skip is conversational).

### New questions Codex raised
- None.

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Codex review pass 13 — answers (2026-12-04) [HISTORICAL]

### Verdict
REVISE (architect REVISE · product-manager **APPROVE**; no FAILED lenses)

### Findings
1. **The size note must precede checkpoint actions that can end the pass** — HIGH · lens: architect: A stall card on the same oversized pass could advance or abort before the recommendation is shown, and the recorded note would then suppress itself.
   → Editor: incorporated — the note is evaluated at fold time, before any checkpoint card, and shown before resolving any card that can advance or end the review; loop auto-Continue checks it first. Acceptance covers the same-pass stall. [introduced_by_pass: 11] [component: size-checkpoint-note]
2. **The reference can settle a card before register publication** — HIGH · lens: architect: Writing the resolution line before publishing leaves a settled card if the register write fails.
   → Editor: incorporated — validate first; the resolution line with the reference is written only on success under the existing contract; a write failure leaves the card pending and the AR proposed. [introduced_by_pass: 12] [component: ar-follow-up]
3. **Lens-skip guidance misses edits made outside the fold** — HIGH · lens: architect: Human edits between passes can move trust-boundary work into a narrowed pass.
   → Editor: incorporated (by simplification) — principle 3: check the actual input (folds, human edits, trust-boundary work) before every narrowed pass; normal selection if it touches the lens's area or is unclear. [introduced_by_pass: 12] [component: playbook-section]
4. **An interrupted disposition write can leave the draft missing** — MEDIUM · lens: architect: Resume treats a filled disposition slot as done even if the draft wasn't written.
   → Editor: incorporated — the draft is written before or with the disposition; a follow-up AR without its draft on resume is incomplete and the draft is written once. [introduced_by_pass: 12] [component: ar-follow-up]
5. **The follow-up check can miss one confirmation option** — MEDIUM · lens: product-manager: The fixture exercised only one affirmative choice.
   → Editor: incorporated — the fixture exercises both affirmative choices against a placeholder-sealed proposal. [introduced_by_pass: 12] [component: ar-follow-up]
6. **Lens-skip acceptance misses two return-to-normal cases** — MEDIUM · lens: product-manager: Trust-boundary fold and unknown-selection fallbacks aren't checked.
   → Editor: incorporated (by simplification) — both fallbacks are principle 3, which the acceptance check covers. [introduced_by_pass: 12] [component: playbook-section]

### Plan corrections applied
- G2, §1, R1, Phase 0 acceptance (editor, invariant walk after the card): restated as the four principles.
- TL;DR (product-manager): faster/cheaper is framed as the intended outcome, with each move's evidence stated at the level it supports.

### Open-question answers
- Q1–Q4 — architect: consistent with the plan text (Q4 adds that the size note surfaces before any checkpoint action that advances or ends the review; folded as finding 1).

### New questions Codex raised
- None.

### Decision cards

Streaks: `playbook-section` entering 2 (P11, P12) → candidate **3**; `ar-follow-up` 1 → 2; `size-checkpoint-note` 1 → 2.

- **simplification card** (`playbook-section`, streak 3 — the lens-skip guidance paragraph). Streak findings: P11-F6 acceptance omits eligibility/consent (product-manager, MEDIUM, introduced_by_pass 10); P12-F3 `--lenses` exact list (architect, MEDIUM, 10); P12-F4 acceptance vs the human's Converge choice (product-manager, HIGH, 10); P12-F6 multi-pass skip outlasting its conditions (product-manager, MEDIUM, 10); P13-F3 edits outside the fold (architect, HIGH, 12); P13-F6 two fallbacks unchecked (product-manager, MEDIUM, 12). 6 of 6 fold-caused.
  - Recommendation — **simplify (narrow)**: rewrite the paragraph as **four principles** instead of an ever-growing list of cases. (1) Suggest it only after the lens's two consecutive APPROVEs. (2) Ask first and get a clear yes; never skip on your own. (3) **Before every narrowed pass, look at the input you're about to send.** If anything in it (a fold, a human edit, trust-boundary work) touches the lens's area, or you can't tell what normal selection would pick, use normal selection. (4) Run a normal-selection pass before you recommend Converge; the human's choices are unchanged. Acceptance checks exactly those four. *Guarantee lost:* none (the cases were all instances of principle 3). *Accounting:* P11-F6 resolved (principles 1–2); P12-F3 resolved (principle 3's "can't tell" fallback); P12-F4 resolved (principle 4); P12-F6 and P13-F3 resolved (principle 3 runs before every narrowed pass, on the actual input); P13-F6 resolved (both fallbacks are principle 3).
  - Alternative — **simplify (remove)**: no lens-skip text in the skills; Kyle teaches it through his own agent instructions (CLAUDE.md / memory). *Accounting:* all six resolved by removal.
  - Alternative — fold once more (add the edits-outside-fold clause and the two acceptance fallbacks).
  - Alternative — split the plan.
  - chosen: simplify (narrow) — Kyle: "Four principles". The guidance became four principles; acceptance checks exactly those. Label `playbook-section` retained (narrowed, streak 0).

### Lens run summary
- architect: REVISE · product-manager: APPROVE

## Codex review pass 14 — answers (2026-12-04) [HISTORICAL]

### Verdict
REVISE (architect REVISE · product-manager **APPROVE**; no FAILED lenses)

### Findings
1. **Principle 3 tests the cumulative input** — HIGH · lens: both (product-manager MEDIUM): In a branch review the diff is cumulative, so the content that originally selected `security` always "touches its area", and principle 3 would forbid every skip; use case 1 also names a fixed lens pair.
   → Editor: incorporated — principle 3 checks what **changed since the lens last approved** (folds, human edits, trust-boundary work), falling back to normal selection when unsure; use case 1 and R1 aligned; the narrowed list is normal selection minus only the agreed lens. [introduced_by_pass: 13] [component: playbook-section]
2. **A pending card can't pick up a newly supplied reference** — HIGH · lens: architect: A card persisted against a `TBD` proposal omits the confirm options and is re-presented that way.
   → Editor: incorporated (by simplification) — no option gating; the card shows the reference and the human judges. [introduced_by_pass: 13] [component: ar-follow-up]
3. **Successful register publication can leave the reference unrecorded** — MEDIUM · lens: architect: An interruption after the RR entry is published but before the outcome is recorded.
   → Editor: skipped — not a plan defect — pre-existing behavior of every `confirm + add to register` in iterate-review today; the plan no longer adds a reference step inside the transition, so it's unchanged. Recorded as `skipped`. [introduced_by_pass: null] [component: ar-follow-up]
4. **The stall card can collect a choice before the size note is shown** — MEDIUM · lens: architect: "Before resolving" allows the answer to be solicited first; a stall-card Abort needs the split-intent rule too.
   → Editor: incorporated (by simplification) — the note is the first line before any question; a stall-card Abort uses the same split-intent rule. [introduced_by_pass: 13] [component: size-checkpoint-note]
5. **The size check can pass without a phasing-plan note** — MEDIUM · lens: product-manager: Acceptance checks only that the note isn't written wrongly, not that an Abort to split writes it.
   → Editor: incorporated (by simplification) — acceptance checks both Abort-to-split (writes the note) and any other Abort (doesn't). [introduced_by_pass: 12] [component: size-checkpoint-note]

### Plan corrections applied
- §3 (architect): the later checkpoint qualifies on its **own** reviewed count; an oversized `--once` pass doesn't carry its count forward.
- §2 (architect): "a rejected or deferred proposal files nothing" scoped to card transitions; filing authorized outside a card is independent.
- §3 (product-manager): the cited rates are labeled as pass-1 observations.
- Q2 (product-manager): rationale restated in accepted-risk terms (no "DC").
- G3, Non-goals, §2, §3, Phase 0, acceptance, R2 (editor, invariant walk after the cards): the placeholder rule removed throughout; size-note timing restated as first-line.

### Open-question answers
- Q1–Q4 — both lenses: consistent with the plan text.

### New questions Codex raised
- None.

### Decision cards

Streaks: `ar-follow-up` entering 2 (P12, P13) → candidate **3**; `size-checkpoint-note` entering 2 (P12, P13) → candidate **3**; `playbook-section` 0 → 1.

- **simplification card** (`ar-follow-up`, streak 3). Streak findings: P12-F1 no durable reference location (architect, HIGH, introduced_by_pass 5); P13-F2 reference settles the card before register publication (architect, HIGH, 12); P13-F4 draft missing after an interrupted write (architect, MEDIUM, 12); P13-F5 fixture misses one confirm option (product-manager, MEDIUM, 12); P14-F2 a pending card can't pick up a new reference (architect, HIGH, 13); P14-F3 published RR, then interrupted (architect, MEDIUM, 13; the same window exists today for any "confirm + add to register"). 5 of 6 fold-caused.
  - Recommendation — **simplify (remove the enforcement)**: drop the "placeholder can't confirm" precondition. The drafted card body and follow-up reference are written **in the disposition itself, in one edit**, and the existing accepted-risk confirmation card *shows* them. If the reference is `TBD`, the human sees that and decides (confirm, reject, or defer, as today). No skill-enforced reference binding, option gating, or new resume rule; every crash window is exactly the existing accepted-risk contract's. *Guarantee lost:* the skill no longer refuses a `TBD` confirmation; the human's judgment on the card replaces it (consistent with Kyle's pass-3 "take my word"). *Remaining layer:* the existing confirmation card and Converge hard gate. *Accounting:* P12-F1 resolved (the reference lives in the disposition, shown on the card); P13-F2 resolved (no extra ordering beyond the existing contract); P13-F4 resolved (one edit); P13-F5 resolved (no gated options to test; the fixture checks the card shows the draft and reference); P14-F2 resolved (no omitted options); P14-F3 not a plan defect (pre-existing behavior for every register publication; unchanged).
  - Alternative — **simplify (narrow)**: keep the rule but let *defer* carry it: a `TBD` proposal's card offers only reject/defer, and it's re-presented with confirm options at the next checkpoint once a reference is in the disposition. *Accounting:* P14-F2 resolved; the others as folded.
  - Alternative — fold once more (define reference refresh and RR reconciliation).
  - Alternative — split the plan.
  - chosen: simplify (remove the enforcement) — Kyle: "Show it, you judge". The placeholder rule is dropped; draft and reference live in the disposition (one edit) and are shown on the existing confirmation card. Label `ar-follow-up` retained (narrowed, streak 0).
- **simplification card** (`size-checkpoint-note`, streak 3). Streak findings: P12-F2 interrupted checkpoint consumes the note (both, HIGH, introduced_by_pass 11); P12-F5 Abort logged as split (product-manager, MEDIUM, 11); P13-F1 a stall card could end the pass first (architect, HIGH, 11); P14-F4 a stall-card choice collected before the note (architect, MEDIUM, 13); P14-F5 acceptance misses the positive split case (product-manager, MEDIUM, 12). 5 of 5 fold-caused.
  - Recommendation — **simplify (narrow)**: one ordering rule replaces the timing rules. **The size note is the first line of the checkpoint hand-back, shown before any card or question is asked**, and the stall card, if any, comes after it. The phasing-plan note is written whenever the human says they're stopping to split, through whichever Abort they use (ordinary or stall card), and never otherwise. Acceptance checks both: Abort-to-split writes the note, and any other Abort doesn't. *Guarantee lost:* none. *Accounting:* P12-F2 resolved (reused on resume, already folded); P12-F5 and P14-F5 resolved (split intent through any Abort; both cases checked); P13-F1 and P14-F4 resolved (the note precedes every question).
  - Alternative — **simplify (remove)**: no size note; the playbook says "mention size in your checkpoint summary when the review is large", as guidance only. *Accounting:* all resolved by removal; loop mode would no longer halt for size.
  - Alternative — fold once more.
  - Alternative — split the plan.
  - chosen: simplify (narrow) — Kyle: "First line, any Abort". The size note is the first line of the checkpoint hand-back, before any card or question; split intent through either Abort path records the phasing note. Label `size-checkpoint-note` retained (narrowed, streak 0).

### Lens run summary
- architect: REVISE · product-manager: APPROVE

## Codex review pass 15 — answers (2026-12-04) [HISTORICAL]

### Verdict
REVISE (architect REVISE · product-manager REVISE; no FAILED lenses)

### Findings
1. **A later reference would require editing a sealed disposition** — HIGH · lens: both: Pass 14's "records it in the disposition" can't reach a disposition sealed by an unattended pass or a *defer* checkpoint.
   → Editor: incorporated — a later reference is recorded in the current open pass's `### Decision cards` entry for that `AR-<n>`; the card shows the most recent value; sealed blocks are untouched; confirming with `TBD` stays the human's call. The fixture covers it. [introduced_by_pass: 14] [component: ar-follow-up]
2. **Skipping the only selected lens leaves an empty `--lenses`** — MEDIUM · lens: architect: Normal selection minus the agreed lens can be empty (e.g. `senior-dev` alone).
   → Editor: incorporated — principle 3: if the remainder is empty, run normal selection. [introduced_by_pass: 13] [component: playbook-section]

### Plan corrections applied
- R2 mitigation (both): "the human sees whether a follow-up actually exists" → the card shows the draft and the most recently recorded reference (including `TBD`), unverified, for the human to judge.

### Open-question answers
- Q1–Q4 — both lenses: consistent with the plan text.

### New questions Codex raised
- None.

### Lens run summary
- architect: REVISE · product-manager: REVISE

## Convergence (2026-12-04)

Converged after pass 15 by **Kyle's choice at the checkpoint, against a REVISE verdict** (the skill's human override; its rule only *recommends* Converge on APPROVE). Rationale offered at the checkpoint: the design held steady across passes 13–15; product-manager approved at passes 10, 13, and 14; pass 15 found two one-sentence wording slips from the pass-14 fold (both folded); and Phase 0 is itself `Iterate-review: YES`, so the actual SKILL.md text gets a Codex code review before merge. No `AR-<n>` is pending. HIGH+MEDIUM by pass (derived from the blocks above): 9, 11, 8, 7, 8, 7, 4, 4, 4, 7, 6, 6, 6, 5, 2. 93 findings incorporated, 1 skipped, 0 disputed; 12 simplification cards across 9 passes. Process note: pass 12 ran without the pass-11 checkpoint Kyle had asked for (editor error, disclosed at the pass-12 checkpoint). Handoff decision: **handoff** (fresh session; see `.handoff-prompt.md`).
