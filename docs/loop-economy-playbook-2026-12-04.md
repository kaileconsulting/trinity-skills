# Loop Economy Playbook — Plan

## TL;DR

Six months of running the trinity loops have produced three moves that make a review converge faster and cheaper. Kyle has been applying them by hand: **drop a lens that has approved twice in a row**, **card off an edge-case finding as a follow-up fix instead of folding it into an already-large loop**, and **split a diff that is too big to review well into phased work**. Agents that don't know about these moves don't use them, and on 2026-12-03 four large RLv2 loops (5.5k–9.3k-line diffs, 7–8 passes, all three lenses every pass) used 43% of the Team weekly allowance and 30% of the Plus one in about a day.

This plan writes the three moves into both loop skills as a **playbook of recommendations, not rules**. At the right checkpoint the editor *suggests* the move with its reasoning, including reasons not to, and the human decides on a decision card. Nothing auto-applies. Two small mechanisms carry the playbook: a runner `--skip-lenses` flag, which subtracts lenses *after* deterministic selection and reports when a skipped lens would have matched, and a **`deferred-to-card`** disposition that reuses the existing accepted-risk lifecycle (proposed → human-confirmed, blocks Converge until confirmed).

Outcome: 2.7.0. Loops that converge normally finish a pass or two sooner, large loops get an explicit "split this or card that" prompt before they grow, and the 2.6.2 CHANGELOG's misleading "~1 point per pass" figure is corrected.

## Why / Context

**Evidence (from `~/.codex/sessions` and the pass logs, 2026-12-04):**

- **Loop size predicts loop length.** Across 357 review logs, loops whose pass-1 diff was 1–3k lines ran 6+ passes 14% of the time. At 3–5k lines that doubled to 28%, and at 5k+ it was 24%. The step is at ~3k lines, and a higher threshold catches little more.
- **Large loops are where the spend goes.** On large diffs (first call 120–250k tokens), a `gpt-6.2-sol` lens spends a median 1.47M tokens with 7 tool calls, against 591k and 3 calls on `gpt-6.1-sol`. Window cost per token is about equal, so cost scales with how much each pass explores and how many passes and lenses run.
- **Dropping a lens after two consecutive approvals has been safe.** In 11 loops where a lens approved twice in a row, that lens never raised an incorporated HIGH/MEDIUM afterwards. The savings are modest, though: in the 12-03 large loops no lens ever approved twice, so this move helps ordinary loops finish, not the giant ones.
- **The giant loops stalled on fold-introduced findings.** In `feat-ccsg-official-block-members` the HIGH+MEDIUM count went 11, 8, 8, 7, 8, 5, 5, 5. Pass 8's findings were `introduced_by_pass: 7`, and the owner resolved the stall by carding three MEDIUMs to a follow-up. That move had to be improvised at the stall card. For HIGHs the skill currently offers only *incorporate* or *dispute*.
- **Quality is not the problem.** About 90% of findings in those loops were incorporated and about 9 of 90 disputed. The reviewer is finding real things; the loops are too big to close.

## Who / Use cases

1. **Ordinary loop, one lens settled.** In a 3-pass security-adjacent review, `security` approves at passes 1 and 2 while `qa` keeps finding things. At checkpoint 2 the editor suggests: "security has approved twice. Skip it from pass 3? Recommend yes: pass 2's folds touched only UI files." The human accepts, and pass 3 runs two lenses. Success: one fewer lens call per remaining pass, and the skip is visible in the pass header.
2. **Skipped lens becomes relevant again.** After a skip, a pass-4 fold edits an auth file. The runner's summary reports that `security` would have matched this pass, and the editor recommends reinstating it. Success: a skip never silently outlives the conditions that justified it.
3. **Edge-case HIGH on a big loop.** At pass 5 of a 7k-line loop, qa raises a HIGH about a race in a non-core export path, introduced by pass 4's fold. The editor proposes `deferred-to-card` with a drafted follow-up card ("XS: export context check after serialization"). The human confirms at the checkpoint, and the loop continues without growing the diff. Success: the HIGH is recorded with a card id, Converge is blocked until it is confirmed, and the follow-up is small enough to converge in 1–2 passes.
4. **Too big from the start.** A branch's pass-1 diff is 6,700 lines. Before fan-out, the editor shows a size card: "Loops this size run 6+ passes twice as often. Recommend splitting into phases via iterate-plan. Proceed anyway?" Success: the human makes the choice consciously, and the choice is logged.

## Risk posture

### Full variant (initiatives)

#### PF-audience — Audience & reach

Kyle, as the single operator, plus every Claude/Codex session running the trinity loops across his repos (ResearchLogix_v2 is the heaviest consumer). The installed skills are symlinks to this repo's checked-out branch, so a change reaches every project at once. The repo is public; external readers are passive consumers — nothing in these skills executes for them.

#### PF-blast — Blast radius & recoverability

A defective change degrades the review process itself, and the worst failure mode is *silent*: a lens dropped while later folds touch its territory, or a finding carded off that should have been fixed in the loop, lets un-reviewed defects reach downstream builds before anyone notices. The skill files revert trivially via git; the real cost is what ships in the meantime.

#### PF-shipbar — Ship bar

Any change that drops a lens, defers a finding, or ends a loop **without a human decision point** blocks ship — the convergence gate and the decision-card contract are the trust boundary, and full rigor applies there regardless of posture. Every move in this plan may only be *recommended on a card*; none auto-applies. The thresholds (3k diff lines, two consecutive approvals), playbook wording, and card copy can ship with logged accepted risks.

## Goals (MVP)

- **G1 — Playbook section.** One "Loop economy" section in each loop skill, referenced from the checkpoint step. It names the moves, when each tends to help, and when not to use them.
- **G2 — Lens skip, recommended.** After a lens returns APPROVE in two consecutive completed passes, the checkpoint offers a skip card. A runner `--skip-lenses` flag applies the choice after deterministic selection. The summary reports any skipped lens whose selection rules matched this pass, and the editor then recommends reinstating it. Applies to both skills.
- **G3 — `deferred-to-card` disposition.** A new iterate-review disposition for a real finding that will be fixed in a named follow-up card rather than in this loop. It reuses the accepted-risk lifecycle and accounting rows exactly, and the editor must record the follow-up card reference.
- **G4 — Size advisory.** A card when the reviewed diff exceeds 3,000 lines at pass 1, or first crosses 3,000 mid-loop, recommending phased work via iterate-plan, with proceed as an option. iterate-review only.
- **G5 — Corrections.** The 2.6.2 CHANGELOG gets a big-diff note. The README describes the playbook.

## Non-goals (MVP)

- **No automatic lens skipping, deferral, or splitting.** Each move is recommended on a card; see PF-shipbar.
- **No change to convergence.** Converge still requires aggregate APPROVE over the lenses that ran plus the existing predicate. A skipped lens's last verdict was APPROVE, by construction.
- **No ticketing integration.** The editor drafts the follow-up card text and records whatever reference the human gives (an Asana id, issue number, or "TBD"). Creating the card in a tracker stays outside the skill.
- **No auto-splitting of diffs.** The size card points to iterate-plan; it does not cut the branch.

## Approach

### Proposed design

**1. Lens skip (both skills).**
- *Trigger:* a lens returned APPROVE in two consecutive completed passes. FAILED passes don't count, and a REVISE/BLOCK resets the streak. This is computed from the pass log's lens run summaries, which already exist.
- *Card:* the recommendation is either skip or keep, with a one-line reason. The editor weighs whether recent folds touched that lens's territory. Options: skip from next pass / keep / discuss. Recorded as a decision card in the pass block.
- *Mechanism:* `run-pass --skip-lenses <ids>` (and the iterate-plan equivalent). Selection runs unchanged on the original diff, then the skipped ids are removed. The summary gains `skipped_lenses: [{id, would_have_matched, matched_context}]`, and the pass header shows `Lenses: senior-dev, qa (skipped: security since P3)`.
- *Reinstatement:* when a skipped lens `would_have_matched` on content added since it was skipped, the checkpoint recommends reinstating it. The human can always reinstate, and does so by dropping the id from `--skip-lenses`.
- *Why a new flag rather than `--lenses`:* `--lenses` freezes the whole set, so a lens a later fold newly triggers (for example qa after tests are deleted) would silently never run. Subtracting after selection keeps deterministic selection authoritative for everything not explicitly skipped.

**2. `deferred-to-card (DC-<n>, card <ref>)` (iterate-review).**
- A real finding, fixed later in a named follow-up card rather than in this loop. Lifecycle and accounting are **identical to accepted-risk**: `proposed` at fold time, batched for human confirmation at each checkpoint, does not halt loop mode, and blocks Converge while `proposed` or `reopened`. It uses the same rows of the accounting table, so no new accounting row is needed.
- *Different from accepted-risk:* the defect *will* be fixed, so it needs a card reference and a drafted card body (title, repro, suggested scope XS/S). Confirmation options: confirm / confirm and change scope / reject (→ `reopened`) / defer the decision. It is never written to `docs/risk-posture.md`.
- *When the playbook recommends it:* edge-case findings that don't break core function, especially on loops already over ~3k lines or past pass 3, and especially fold-introduced ones (`introduced_by_pass` set). *When it doesn't:* the ship bar's trust boundaries; data loss or corruption; anything a short, correct fix resolves now (the existing anti-criterion against avoiding a small, honest fix applies unchanged).
- The HIGH guardrail treats a `deferred-to-card (proposed)` HIGH exactly like an `accepted-risk (proposed)` HIGH.

**3. Size advisory (iterate-review).** Before fan-out, if the diff's total lines exceed 3,000 at pass 1, or first exceed 3,000 at a later pass, the editor presents a card. The recommendation is to split into phases via iterate-plan, citing the 14% → 28% evidence. The alternatives are proceed, proceed with scope narrowed (`--exclude` where valid), or abort. The size counts as of the runner's existing `diff_lines` summary field. It is shown once per crossing, not every pass.

**4. Playbook section.** One section per skill, "Loop economy — moves the editor may recommend," with each move's evidence, triggers, anti-triggers, and card shape. The checkpoint step (14 in iterate-review; its iterate-plan sibling) points to it. Parity: lens skip is shared machinery, so `tools/check-parity.py` gains a rule. Deferral and the size advisory are iterate-review-specific and listed as such.

## Phasing

### Phase 0 — Loop economy playbook + deferred-to-card disposition (~5h)
**Deliverables:**
- `--skip-lenses` in both runners (`review_runner.py` and the iterate-plan runner), the `skipped_lenses` summary field, and the pass-header rendering.
- iterate-review SKILL.md: playbook section, `deferred-to-card` disposition with its lifecycle (DC ids, card-body fields, confirmation options), HIGH-guardrail and dispositions wording, the size-advisory card in step 9, and checkpoint pointers.
- iterate-plan SKILL.md: playbook section (lens skip only) and checkpoint pointer.
- Checks: runner tests for skip-after-selection, `would_have_matched`, and the refusal of an unknown id; a parity rule for lens skip; a fixture showing a `deferred-to-card` HIGH does not halt loop mode but blocks Converge until confirmed.

**Acceptance:**
- `tools/check-all.sh` passes, including the new checks.
- A skipped lens never runs while skipped, and its `would_have_matched` is reported.
- No path skips a lens, defers a finding, or splits a review without a recorded human choice.

**Iterate-review:** YES (rationale: changes the disposition/accounting rules and checkpoint recommendations shared by iterate-review and iterate-plan — the convergence trust boundary)
**Status:** not started

### Phase 1 — Closeout: CHANGELOG (incl. 2.6.2 correction), README, doc sweep (~1h)
**Deliverables:**
- CHANGELOG 2.7.0, plus a dated note under 2.6.2 giving the big-diff numbers (1.47M vs 591k tokens per lens, ~1.5–2× window per large-diff lens) so "~1 point per pass" isn't read as general.
- README: a playbook paragraph and the `--skip-lenses` flag.
- Pre-merge doc sweep across README, both SKILL.md files, `lenses/README.md`, and memory.

**Acceptance:**
- No doc states or implies that these moves auto-apply.
- The 2.6.2 cost claim is qualified.

**Iterate-review:** NO (rationale: docs-only)
**Status:** not started

## Acceptance criteria

- [ ] All three moves appear only as recommendations on decision cards, each with recorded outcomes.
- [ ] `deferred-to-card` shares accepted-risk's accounting rows; Converge is blocked while any DC is `proposed`/`reopened`.
- [ ] `--skip-lenses` subtracts after deterministic selection; skipped lenses that match are surfaced.
- [ ] Size advisory fires at pass 1 > 3k and on the first mid-loop crossing only.
- [ ] `tools/check-all.sh` green; parity rule covers lens skip.
- [ ] CHANGELOG 2.7.0 + 2.6.2 correction; README updated.

## Risks

### R1 — A skipped lens misses a fold-introduced defect in its territory
The 12-03 pass-8 security HIGH was introduced by a pass-7 fold. A security lens skipped at pass 5 would not have seen it.
**Mitigation:** `would_have_matched` runs every pass and triggers a reinstate recommendation. The skip card's recommendation must weigh recent folds, and the human can reinstate at any checkpoint.

### R2 — Deferral becomes a way to avoid work
"Card it" is easier than "fix it."
**Mitigation:** every deferral needs a drafted card body and human confirmation, the pushback anti-criteria apply unchanged, deferral is excluded at trust boundaries, and Converge is blocked until confirmed.

### R3 — More cards add friction
Three new card types could slow loops in the opposite direction.
**Mitigation:** the size card shows only on a crossing, the skip card appears only after a two-approval streak and can be batched with the accepted-risk cards at the same checkpoint, and a declined skip is not re-offered until the streak grows.

### R4 — The thresholds are folk wisdom
**Mitigation:** both are stated as tunable, and their evidence is cited in the playbook (PF-shipbar allows them as logged accepted risks).

## Open questions

- **Q1.** Should a skip card be re-offered after a "keep" answer? Proposed: only when the streak grows again (APPROVE ×3, ×4…), never every pass.
- **Q2.** Should `deferred-to-card` be available in iterate-plan, where deferring a plan finding means moving it to Out of scope or a follow-up plan? Proposed: no for MVP, since Out of scope already covers it.
- **Q3.** Should the size advisory measure the reviewed diff (after `--exclude`) or the captured one? Proposed: reviewed, since that's what the lenses read.
- **Q4.** In loop mode, should a skip card halt the loop or queue for the next human checkpoint? Proposed: queue it like accepted-risk, because a missed skip costs only tokens. The size card halts, because it fires before fan-out.

## Out of scope

- Model choice (handled in 2.6.x).
- Changing lens selection rules in `lenses/README.md`.
- Creating follow-up cards in Asana or GitHub automatically.
- Changing the max-pass cap or non-convergence guardrail thresholds.

## Closeout

- [ ] CHANGELOG 2.7.0 dated; README updated.
- [ ] Update memory (`reviewer-model-ab`, `codex-quota`, `trinity-expansion`): 2.7.0 shipped, playbook location.
- [ ] Move plan to archive: `git mv docs/loop-economy-playbook-2026-12-04.md docs/archive/`.
- [ ] Final commit with a "shipped" message referencing this plan.

## References

- Memory: `reviewer-model-ab` (post-pin reality check, 2026-12-04), `codex-quota` (two accounts, weekly levels).
- Evidence logs: `rlv2-wt-trainee-profile-access/docs/reviews/code-review-branch-feat-ccsg-official-block-members-2026-12-03.md` (pass 8 stall card), `rlv2-wt-official-block-members/docs/reviews/code-review-branch-feat-nci-editor-and-pub-badges-2026-12-03.md`.
- iterate-review SKILL.md: step 9 (selection, `--lenses`), step 12 (accounting table, dispositions, decision cards), step 14 (checkpoint, loop guardrails).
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

| Phase | Iterate-review | Status | Last pass | Pass log |
|-------|----------------|--------|-----------|----------|
| Phase 0 | NO  | n/a | n/a | n/a |
| Phase 1 | YES | not started | — | — |
| Phase 2 | CONDITIONAL | not started | — | — |
-->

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
