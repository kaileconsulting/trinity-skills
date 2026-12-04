# Loop Economy Playbook — Plan

## TL;DR

Six months of running the trinity loops have produced three moves that make a review converge faster and cheaper. Kyle has been applying them by hand: **drop a lens that has approved twice in a row**, **card off an edge-case finding as a follow-up fix instead of folding it into an already-large loop**, and **split a diff that is too big to review well into phased work**. Agents that don't know about these moves don't use them, and on 2026-12-03 four large RLv2 loops (5.5k–9.3k-line diffs, 7–8 passes, all three lenses every pass) used 43% of the Team weekly allowance and 30% of the Plus one in about a day.

This plan writes the three moves into both loop skills as a **playbook of recommendations, not rules**. At the right checkpoint the editor *suggests* the move with its reasoning, including reasons not to, and the human decides on a decision card. Nothing auto-applies. Two small mechanisms carry the playbook: a runner `--skip-lenses` flag, which subtracts lenses *after* deterministic selection and reports whether anything in a skipped lens's area has changed since it last approved, and a **`deferred-to-card`** disposition that reuses the existing accepted-risk lifecycle (proposed → human-confirmed, blocks Converge until confirmed) and needs a findable follow-up reference to confirm.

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
2. **Skipped lens becomes relevant again.** `security` was skipped after approving at pass 3. The auth file that originally selected it is still in the diff, which alone says nothing new. Then a pass-4 fold edits that auth file. The runner reports `changed_since_skip: true` for `security`, and before Converge can be offered the editor presents a reinstate card. The human either reinstates `security`, which then must complete a pass on the current diff, or keeps it skipped, and that choice is recorded. Success: a skip never silently outlives the conditions that justified it, and an unchanged original match never triggers a false reinstate.
3. **Edge-case HIGH on a big loop.** At pass 5 of a 7k-line loop, qa raises a HIGH about a race in a non-core export path, introduced by pass 4's fold. The editor proposes `deferred-to-card` with a drafted follow-up card ("XS: export context check after serialization"). The human confirms at the checkpoint, and the loop continues without growing the diff. Success: the HIGH is recorded with a card id, Converge is blocked until it is confirmed, and the follow-up is small enough to converge in 1–2 passes.
4. **Too big from the start.** A branch's pass-1 diff is 6,700 lines. Before fan-out, the editor shows a size card: "Loops over 3,000 lines run 6+ passes far more often (24% at 5k+, 28% at 3–5k, vs 14% at 1–3k). Recommend splitting into phases via iterate-plan. Proceed anyway?" Success: the human makes the choice consciously, and the choice is logged.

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
- **G2 — Lens skip, recommended.** After a lens returns APPROVE in two consecutive completed passes, the checkpoint offers a skip card. A runner `--skip-lenses` flag applies the choice after deterministic selection. Each pass, the runner reports for every skipped lens whether anything in that lens's area changed since the pass it last approved (`changed_since_skip`). When it did, or the runner can't tell, the editor presents a reinstate card, which must be answered before Converge is offered. Applies to both skills.
- **G3 — `deferred-to-card` disposition.** A new iterate-review disposition for a real finding that will be fixed in a named follow-up card rather than in this loop. It reuses the accepted-risk accounting rows exactly, with its own confirmation contract (§2). To confirm a deferral, it needs a **findable** follow-up reference: a free-form reference in any tracker, or a committed markdown file that contains the follow-up.
- **G4 — Size advisory.** Before fan-out, a card appears when the reviewed diff (after exclusions) exceeds 3,000 lines at pass 1, or first crosses 3,000 mid-loop. It recommends phased work via iterate-plan, with proceed as an option. It appears at most once per review. iterate-review only.
- **G5 — Corrections.** The 2.6.2 CHANGELOG gets a big-diff note. The README describes the playbook.

## Non-goals (MVP)

- **No automatic lens skipping, deferral, or splitting.** Each move is recommended on a card; see PF-shipbar.
- **No change to convergence beyond one gate.** Converge still requires aggregate APPROVE over the lenses that ran plus the existing predicate. A skipped lens's last verdict was APPROVE, by construction. The one addition is that an unanswered reinstate card blocks the Converge offer, the same way a `proposed` accepted-risk does.
- **No ticketing integration, and no required tracker.** The editor drafts the follow-up card text and records the reference the human gives. It can be any tracker's id or URL (Asana, Jira, Linear, GitHub, …), recorded free-form and not validated, or a path to a committed markdown file (a `TODO.md`, a plan's "Next up" section, a backlog file). A placeholder (`TBD`, empty, "later") is allowed while the deferral is `proposed` but can never confirm it. Creating the card in a tracker stays outside the skill.
- **No auto-splitting of diffs.** The size card points to iterate-plan; it does not cut the branch.

## Approach

### Proposed design

**1. Lens skip (both skills).**
- *Trigger:* a lens returned APPROVE in two consecutive completed passes. FAILED and aborted passes neither count nor reset, and a REVISE/BLOCK resets the streak. This is computed from the pass log's lens run summaries, which already exist.
- *Card:* the recommendation is either skip or keep, with a one-line reason. The editor weighs whether recent folds touched that lens's territory. Options: skip from next pass / keep / discuss. Recorded as a decision card in the pass block. In loop mode the card queues for the next human checkpoint, and the lens keeps running until the human approves the skip.
- *Re-offer after "keep":* the card is offered again on each new APPROVE that extends the streak (×3, ×4, …). Each offer is keyed by `(lens, streak length)`, so an interruption, a FAILED pass, or a pass where the lens didn't run never repeats the same card. A REVISE/BLOCK ends the streak and the count restarts.
- *Mechanism:* `run-pass --skip-lenses <id>@<baseline-pass>[,…]` (and the iterate-plan equivalent), where `<baseline-pass>` is the last pass the lens approved. Selection runs unchanged on the original input, then the skipped ids are removed. The summary gains `skipped_lenses: [{id, baseline_pass, would_have_matched, changed_since_skip: true|false|unknown, changed_sections}]`, and the pass header shows `Lenses: senior-dev, qa (skipped: security since P3, unchanged)`.
- *Admission (runner, checked before fan-out; any failure exits non-zero, consumes no pass number, and publishes no summary):* every id must be a known lens; `--skip-lenses` and `--lenses` are mutually exclusive; the baseline pass's summary must exist in the state dir and record that lens as APPROVE; and the effective lens set after subtraction must be non-empty. The runner can't see the human's choice itself. As with iterate-plan's `--ignore-register`, the editor passes `--skip-lenses` only for a lens whose skip card was answered *skip*, and the card plus the pass header keep that choice auditable.
- *Changed-since signal:* `would_have_matched` stays as a description of current selection, but it no longer drives anything. `changed_since_skip` does. **iterate-review:** the runner keeps each pass's reviewed diff in the state dir (`pass-N.reviewed.diff`), splits the baseline's and the current diff into per-path sections, and runs that lens's selection rules over only the sections that were added or changed since the baseline. A match sets the flag to `true`. **iterate-plan:** both lenses are `always: true`, so selection carries no signal. Instead the runner hashes each of the lens's `requires_sections` in the plan as composed at the baseline pass (`pass-B.<lens>.input.txt`) and in the current plan, and any difference sets `true`. In both skills a missing or unreadable baseline gives `unknown`, which is treated as `true`. The state dir survives interruptions and is pruned only at Converge, so the baseline does too.
- *Reinstatement:* when `changed_since_skip` is `true` or `unknown`, the checkpoint presents a reinstate card **before** Continue/Converge. The options are reinstate (recommended), keep skipped with a reason, or discuss. Converge is not offered while that card is unanswered. Reinstating means the next pass runs the lens, and Converge then needs a completed pass in which that lens ran on the current input. Keeping it skipped records the choice and moves the baseline to the current pass. The human can also reinstate at any checkpoint by dropping the id.
- *Why a new flag rather than `--lenses`:* `--lenses` freezes the whole set, so a lens a later fold newly triggers (for example qa after tests are deleted) would silently never run. Subtracting after selection keeps deterministic selection authoritative for everything not explicitly skipped.

**2. `deferred-to-card (DC-<n>, card <ref>)` (iterate-review).**
- A real finding, fixed later in a named follow-up card rather than in this loop. Lifecycle states and accounting rows are **identical to accepted-risk**; what differs is the confirmation contract below. It is `proposed` at fold time, batched for human confirmation at each checkpoint, does not halt loop mode, and blocks Converge while `proposed` or `reopened`. It uses the same rows of the accounting table, so no new accounting row is needed.
- *Different from accepted-risk:* the defect *will* be fixed, so it needs a drafted card body (title, repro, suggested scope XS/S) and a follow-up reference. Confirmation options: confirm / confirm and change scope / reject (→ `reopened`) / defer the decision. It is never written to `docs/risk-posture.md`.
- *Follow-up reference:* a placeholder is allowed while `proposed`. **Confirmation requires a findable reference**, which is one of two kinds. A *tracker reference* is free-form (any system), and the editor records it as given. A *file reference* is a repo path, optionally with an anchor, to a committed markdown file. At confirmation the editor checks that the file exists at HEAD and contains the drafted card's title. If the check fails, the confirmation doesn't complete, and the card says why. A placeholder never confirms.
- *Confirmation contract (what carries over from accepted-risk and what doesn't):* there's no posture-dependency digest, because a deferral rests on its follow-up, not on posture text. The trust-boundary exclusion carries over unchanged, checked against both the current and the base-revision `PF-shipbar`. On every later pass and on resume, the editor rechecks it, and a confirmed DC whose finding now falls inside a trust boundary returns to `reopened`. A **materially changed** finding (location, behavior, or claimed bound) is a new proposal under a new `DC-<n>` id. A changed reference or scope on the same finding keeps the id and returns to `proposed`.
- *Reviewer context:* confirmed DCs appear in the pass log, which lenses already receive as `=== PRIOR PASSES ===`. `reviewer-prompt.md` gains a line in the style of its ON RISK POSTURE guidance: a defect recorded as a confirmed deferral is tracked, so don't re-report it unless there's new evidence (it got worse, or it moved into a trust boundary). If a lens re-reports it unchanged anyway, the editor dispositions it with a reference to the existing `DC-<n>`, and it counts as dispositioned in every ledger.
- *`--once`:* there's no checkpoint, so DCs stay `proposed`. They are recorded in the pass log and the state file and are confirmed at the next interactive checkpoint, the same as accepted-risk under `--once`.
- *Provenance:* the state file's fixed disposition key set gains `deferred-to-card` in **both** skills (always `0` in iterate-plan), and `summary_schema` goes to `3`. The change only adds a key, so schema-2 files still read with the key as `0`. `tools/provenance-recipe.jq` reports DCs separately from accepted risks.
- *When the playbook recommends it:* edge-case findings that don't break core function, especially on loops already over ~3k lines or past pass 3, and especially fold-introduced ones (`introduced_by_pass` set). *When it doesn't:* the ship bar's trust boundaries; data loss or corruption; anything a short, correct fix resolves now (the existing anti-criterion against avoiding a small, honest fix applies unchanged).
- The HIGH guardrail treats a `deferred-to-card (proposed)` HIGH exactly like an `accepted-risk (proposed)` HIGH.
- Converge is blocked while any `DC-<n>` is `proposed` or `reopened`.

**3. Size advisory (iterate-review).**
- *Count:* the **reviewed** line count, after the runner's validated exclusions (pass-log self-exclusion and any `--exclude`), because that's what the lenses read. The captured count is shown alongside it for disclosure. Today that count exists only in the summary published *after* fan-out, so `run-pass` gains `--preflight`. It runs the same validation, sectioning, and exclusion code as a real pass, prints `{diff_lines: {original, reviewed}, excluded}` as JSON, and exits **without** any Codex call, summary, or pass number. The editor runs it before every fan-out that could still trigger the card.
- *When:* at most **once per review**, either at pass 1 if reviewed > 3,000, or at the first later pass whose reviewed count first exceeds 3,000. After it has fired, a drop below the threshold and a re-crossing never fire it again.
- *Card:* the recommendation is to split into phases via iterate-plan, citing the 14% → 24–28% evidence. The alternatives are proceed, proceed with scope narrowed (`--exclude` where valid), or abort. Narrowing re-runs `--preflight` and records the new reviewed size with the choice, and the card doesn't re-fire. Abort ends the review per the existing abort path.
- *Persistence:* this card uses the existing pre-fan-out block-opening exception (the malformed-posture card's pattern). The pass block opens `[IN PROGRESS]` with only the card, written `(pending)` before presentation. A session interrupted before the answer re-presents it on resume, because iterate-review resumes open blocks. On abort, the block is retagged `[ABORTED]`.
- *Loop mode:* the card halts the loop, because splitting, narrowing, and aborting each change what runs next.

**4. Playbook section.** One section per skill, "Loop economy — moves the editor may recommend," with each move's evidence, triggers, anti-triggers, and card shape. The checkpoint step (14 in iterate-review; its iterate-plan sibling) points to it. Parity: lens skip, including admission, the changed-since signal, and the reinstate gate, is shared machinery, so `tools/check-parity.py` gains a rule. Its signal source legitimately differs (diff sections vs. plan sections). Deferral and the size advisory are iterate-review-specific and listed as such. The `deferred-to-card` provenance key is the one deferral artifact present in both skills.

## Phasing

### Phase 0 — Loop economy playbook + deferred-to-card disposition (~7h)
**Deliverables:**
- `--skip-lenses <id>@<baseline>` in both runners (`review_runner.py` and `plan_runner.py`) with its admission checks, the `changed_since_skip` computation (diff sections vs. plan sections), per-pass `pass-N.reviewed.diff` retention in iterate-review's state dir, the `skipped_lenses` summary field, and the pass-header rendering.
- `run-pass --preflight` in iterate-review (reviewed/original counts, no Codex call, no pass consumed).
- iterate-review SKILL.md: playbook section, `deferred-to-card` disposition with its confirmation contract (DC ids, card-body fields, findable reference, trust-boundary recheck, `--once`), HIGH-guardrail, Converge, and dispositions wording, the size-advisory card and `--preflight` in step 9, the skip and reinstate cards at the step 14 checkpoint, and checkpoint pointers.
- `reviewer-prompt.md` (iterate-review): the confirmed-deferral line.
- Provenance: the `deferred-to-card` disposition key in both skills, `summary_schema: 3`, and `tools/provenance-recipe.jq`.
- iterate-plan SKILL.md: playbook section (lens skip only), the skip and reinstate cards at the step 10 checkpoint, and the checkpoint pointer.
- Checks: runner tests for skip-after-selection; each admission refusal (unknown id, `--lenses` combination, a baseline that isn't APPROVE or is missing, an empty effective set), all before fan-out with no summary; `changed_since_skip` false when only the original match persists, true when a changed section matches, and `unknown` when the baseline is missing; `--preflight` counts equal to the real pass's `diff_lines`; a parity rule for lens skip; fixtures showing a `deferred-to-card` HIGH does not halt loop mode but blocks Converge until confirmed, and that a placeholder reference cannot confirm.

**Acceptance:**
- `tools/check-all.sh` passes, including the new checks.
- A skipped lens never runs while skipped, and its `changed_since_skip` is reported every pass.
- No path skips a lens, defers a finding, or splits a review without a recorded human choice.
- In both skills, a skip card appears only after two consecutive qualifying APPROVEs, and the skip appears in the next pass header.
- Converge is never offered while a reinstate card is unanswered.
- Each skill's checkpoint step links to its playbook section.

**Iterate-review:** YES (rationale: changes the convergence trust boundary — lens skip, its reinstate gate and parity rule are shared by both skills; the `deferred-to-card` disposition and the size advisory change iterate-review's accounting and checkpoint)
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
- [ ] `--skip-lenses` subtracts after deterministic selection, refuses invalid requests before fan-out, and reports `changed_since_skip` every pass. An unanswered reinstate card blocks the Converge offer.
- [ ] A skip card appears only after two consecutive qualifying APPROVEs, is re-offered once per new APPROVE after "keep", and the skip appears in the pass header (both skills).
- [ ] A `deferred-to-card` confirms only with a findable reference (tracker reference, or a committed markdown file containing the follow-up).
- [ ] The size advisory measures the reviewed count via `--preflight` before fan-out, and fires at most once per review (pass 1 > 3k, or the first mid-loop crossing).
- [ ] Each skill's checkpoint links to its playbook section.
- [ ] `tools/check-all.sh` green; parity rule covers lens skip.
- [ ] CHANGELOG 2.7.0 + 2.6.2 correction; README updated.

## Risks

### R1 — A skipped lens misses a fold-introduced defect in its territory
The 12-03 pass-8 security HIGH was introduced by a pass-7 fold. A security lens skipped at pass 5 would not have seen it.
**Mitigation:** `changed_since_skip` is computed every pass against the lens's last approved input (unknown is treated as changed) and raises a reinstate card that blocks the Converge offer until it's answered. The skip card's recommendation must weigh recent folds, and the human can reinstate at any checkpoint.

### R2 — Deferral becomes a way to avoid work
"Card it" is easier than "fix it."
**Mitigation:** every deferral needs a drafted card body, a findable follow-up reference, and human confirmation. The pushback anti-criteria apply unchanged, deferral is excluded at trust boundaries (rechecked every pass), and Converge is blocked until confirmed.

### R3 — More cards add friction
Three new card types could slow loops in the opposite direction.
**Mitigation:** the size card shows at most once per review. The skip card appears only after a two-approval streak and can be batched with the accepted-risk cards at the same checkpoint. A declined skip is re-offered once per new APPROVE, which Kyle chose to get more chances to save tokens; each offer is keyed so it never repeats. A reinstate card appears only when the lens's area actually changed.

### R4 — The thresholds are folk wisdom
**Mitigation:** both are stated as tunable, and their evidence is cited in the playbook (PF-shipbar allows them as logged accepted risks).

## Open questions

- **Q1.** Should a skip card be re-offered after a "keep" answer? **Answered (pass 1, Kyle):** yes, on each new APPROVE that extends the streak, keyed by `(lens, streak length)` so it never repeats.
- **Q2.** Should `deferred-to-card` be available in iterate-plan, where deferring a plan finding means moving it to Out of scope or a follow-up plan? **Answered (pass 1, both lenses agree):** no for MVP. Moving an item to Out of scope changes what the plan commits to, while a code-review DC tracks a known defect that remains in the shipped change.
- **Q3.** Should the size advisory measure the reviewed diff (after `--exclude`) or the captured one? **Answered (pass 1, both lenses agree):** reviewed, obtained before fan-out by the same code that prepares the real pass (`--preflight`), with the captured count shown for disclosure.
- **Q4.** In loop mode, should a skip card halt the loop or queue for the next human checkpoint? **Answered (pass 1, both lenses agree):** queue the skip card, and the lens keeps running until the human approves. A reinstate card must be resolved before Converge is offered. The size card halts, because it fires before fan-out.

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
