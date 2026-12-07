# Handoff: Loop Economy Playbook (2.7.0) — implement Phase 0

> **Historical.** This was the implementation brief for Phase 0, which is complete. Its "Current step" and "First action" describe work already done; see the plan for the final status, including the pre-merge trim.

## Summary
Write three "loop economy" moves into the trinity loop skills, built almost entirely on existing machinery: (1) **accepted-risk with a follow-up** in iterate-review: a deferral is an ordinary `accepted-risk (AR-<n>, follow-up <ref>)` whose disposition also carries a drafted follow-up card body (title, repro, XS/S scope) and a reference, shown on the existing confirmation card for the human to judge (no enforcement, no new state); (2) a **size note** in iterate-review: the first line of the first checkpoint whose pass reviewed >3,000 lines, recommending a split (existing Abort + `/create-plan`), halting loop mode; (3) **lens-skip guidance**: a four-principle playbook paragraph in both skills (suggest `--lenses` minus a twice-approved lens, ask first, check changes since its last approval before every narrowed pass, normal selection before recommending Converge). **No runner changes, no new card types, no schema change.** Target: 2.7.0.

## Plan
Full plan at: [`loop-economy-playbook-2026-12-04.md`](loop-economy-playbook-2026-12-04.md) (this directory)
Read the body (TL;DR through References) first. The 15 HISTORICAL pass blocks below it are the review record. Skim the Convergence section and pass 10 (where lens skip became guidance), and don't re-open settled decisions.

## Current step
Phase 0, step 1: edit `iterate-review/SKILL.md` and `iterate-plan/SKILL.md` per the Phase 0 deliverables, then add fixtures and checks. Phase 0 is **Iterate-review: YES**: when the edits are done, run `/iterate-review --scope=branch` on this branch before Phase 1. Branch: plan drafted on `kyle/loop-economy-playbook`; implemented on `kyle/loop-economy-impl` (a worktree, so SKILL.md edits don't go live through the installed symlinks until merge).

## Decisions already made (don't re-litigate)
- Lens skip is **guidance only**: no `--skip-lenses` flag, skip card, `selection_mode`, or Converge gate (Kyle, pass 10, after ten passes of HIGHs on the mechanism).
- Deferral **is** accepted-risk: same ids, lifecycle, card, accounting, and Converge gates; no separate disposition, no `summary_schema` bump, no reviewer-prompt line (pass 3). The skill never files tickets; the project's own instructions/skills do (pass 6). A `TBD` reference is shown on the card, not blocked (pass 14). A later reference is recorded in the current pass's Decision cards entry, never by editing a sealed block (pass 15).
- The size advisory is a **checkpoint note**, not a card (pass 11): first line of the hand-back, before any card or question, stall card included (pass 14). Split intent through either Abort path logs the phasing-plan note. `--once` is exempt and doesn't carry its count forward.
- Plan converged at pass 15 by Kyle's override of a REVISE (two wording fixes folded); Phase 0's iterate-review is the backstop.

## Shipped commits referenced by the plan
- `3b0d3e5` — feat(runners): pin the reviewer to gpt-6.2-sol (2.6.2), whose CHANGELOG cost note Phase 1 corrects
- `2b4e5a3` … `af2c125` — this plan's draft and its 15 review passes (docs only)

## Remaining risks
- **Parity:** `tools/check-parity.py` asserts shared wording (the `card-sixth-moment` check counts named cards, and the loop guardrails are declared shared). No new card is added, but the size-note loop halt is iterate-review-only, so scope the guardrail parity statement accordingly (Phase 0 deliverable).
- **Symlinks:** `~/.claude/skills/iterate-*` point at this repo's checked-out branch, so SKILL.md edits go live for every project's agents as soon as they're saved. Keep edits coherent at each save, or work in a worktree.
- **Codex quota:** check `plan_type`/`used_percent` in the newest `~/.codex/sessions` file before the iterate-review run (Plus weekly was ~45% on 12-04).
- Before merge, run the pre-merge doc sweep: README, both SKILL.md files, `lenses/README.md`, CHANGELOG, memory.

## First action
Read the plan body, then read `iterate-review/SKILL.md` steps 12 (dispositions, accepted-risk confirmation card) and 14 (checkpoint, loop guardrails), and `iterate-plan/SKILL.md` step 10. Draft the "Loop economy" playbook section for iterate-review first. It's the anchor that every other edit points to.
