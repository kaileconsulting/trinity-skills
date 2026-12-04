# Handoff: Loop Economy Playbook — Plan

## Summary
Codify three moves Kyle has been applying by hand in the trinity loops as a **playbook of recommendations, never rules**. Each is suggested on a decision card with reasoning, including reasons not to, and nothing auto-applies: (1) **skip a lens** after two consecutive APPROVEs (new runner `--skip-lenses`, which subtracts after deterministic selection and reports `would_have_matched` so the editor can recommend reinstating it; both skills); (2) **`deferred-to-card`** disposition for edge-case findings fixed later in a small follow-up card (reuses the accepted-risk lifecycle and accounting rows exactly; card reference required; iterate-review only); (3) a **size advisory** card when the reviewed diff passes 3,000 lines at pass 1 or first crosses it mid-loop (recommend phasing via iterate-plan; iterate-review only). Also corrects the 2.6.2 CHANGELOG's diff-specific "~1 point per pass" figure. Target: 2.7.0.

Plan drafted 2026-12-04 and **not yet reviewed**. The next step is `iterate-plan`.

## Plan
Full plan at: `/Users/adminformatics-pm/code/trinity-skills/docs/loop-economy-playbook-2026-12-04.md`
Read all of it. The Why section carries the evidence; the open questions Q1–Q4 have proposed answers for Codex to weigh.

## Current step
Run `/iterate-plan` on the plan (Kyle's default workflow: braindump → clarify → Opus drafts → Kyle reviews → iterate-plan). Branch `kyle/loop-economy-playbook`; plan and this handoff are committed there. iterate-plan sources the risk register from committed HEAD, so the plan must stay committed before each review pass.

**Symlink note:** `~/.claude/skills/iterate-*` point at this repo's checked-out branch. This branch is identical to `main` apart from these docs, so agents elsewhere are unaffected until Phase 0 code lands. Don't switch this folder to another branch mid-work without thinking about which skill version agents will run.

## Decisions already made (don't re-litigate)
- All three moves are recommendations on cards; Kyle chose this explicitly. PF-shipbar makes any auto-apply path a ship blocker.
- 3,000 lines is the advisory threshold (evidence: share of loops running 6+ passes goes from 14% at 1–3k to 28% at 3–5k across 357 logs).
- Deferral is available at any severity. It's playbook-encouraged for HIGH/MEDIUM edge cases on large or long loops, and HIGHs need explicit human confirmation.
- The size advisory fires at pass 1 **and** on the first mid-loop crossing.
- The 2.6.2 CHANGELOG correction is folded into Phase 1 (no separate PR).
- Plan shape: Phase 0 code (Iterate-review YES), Phase 1 docs closeout (NO). Risk posture adapted from the simplification-gate plan; no accepted risks seeded.

## Evidence sources (for re-checking numbers)
- Memory: `reviewer-model-ab` (A/B recipe + post-pin big-diff analysis), `codex-quota` (two accounts: Team + Plus, swapped via `~/.codex/auth.json.*` backups; weekly resets Thursdays).
- Stall example: `~/code/rlv2-wt-trainee-profile-access/docs/reviews/code-review-branch-feat-ccsg-official-block-members-2026-12-03.md` (pass 8 stall card).
- Lens-drop backtest: 11 loops where a lens hit 2× APPROVE; none later raised an incorporated HIGH/MEDIUM. No lens hit 2× APPROVE in the 12-03 giant loops.

## Remaining risks
- R1: a skipped lens misses a fold-introduced defect in its territory (12-03 pass-8 security HIGH came from a pass-7 fold). `would_have_matched` is the mitigation; keep it computed every pass.
- Parity: lens skip is shared machinery and needs a `tools/check-parity.py` rule. Deferral and the size advisory are iterate-review-only and must be declared so.
- Before merging, run the pre-merge doc sweep (README, both SKILL.md, `lenses/README.md`, CHANGELOG, memory).

## First action
Read the plan, then iterate-review `SKILL.md` steps 9, 12 (accounting table and dispositions) and 14 (checkpoint and loop guardrails) so you can judge Codex's findings. Check how much of the Codex usage window is used first (`plan_type` and `used_percent` in the newest `~/.codex/sessions` file), since both accounts were heavily used on 12-03. Then invoke `/iterate-plan docs/loop-economy-playbook-2026-12-04.md`.
