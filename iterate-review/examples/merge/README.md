# Multi-lens merge fixtures

Worked examples for the merge half of the per-pass loop (`../../SKILL.md`
steps 11–14): semantic dedupe, worst-of verdict aggregation, `FAILED` handling,
lens attribution, and the single-checkpoint invariant.

## These are goldens, not tests

Selection routing is mechanical, so `../selection/` ships a script that runs it.
Merge is **Opus's semantic judgment by design** — the rule is "collapse findings
that target the same location and assert the same defect," and *same defect* is
not computable from the JSON. Scripting it would either re-implement judgment
badly or degrade the rule into the location-keyed dedupe the plan explicitly
rejected (Q3).

So these fixtures are read, not run. Their job is to make a regression
**recognisable**: each `expected-merge.md` ends with a "what a wrong result looks
like" table naming the specific misreading that produces each wrong output.

Use them by feeding the per-lens responses to a merge step and comparing against
the golden — during a live pass, when changing the shared machinery, or when
reviewing a change to either skill's merge prose.

## Scenarios

| Scenario | Verdicts in | Aggregate | Pins |
|---|---|---|---|
| [`01-dedupe-and-worst-of`](01-dedupe-and-worst-of/) | REVISE, REVISE, **APPROVE** | REVISE | Co-report collapses to one finding retaining both lens ids; two findings at the *same location* with *different defects* stay separate (R4, both directions); an approving lens does not pull the aggregate up |
| [`02-failed-lens-preserves-block`](02-failed-lens-preserves-block/) | **BLOCK**, **`FAILED`**, REVISE | BLOCK | `FAILED` is a REVISE **floor, not an assignment** — it must not downgrade a completed BLOCK; Converge unavailable; `(R)etry` offered; partial output from a failed lens is not salvaged |
| [`03-register-match-gates`](03-register-match-gates/) | REVISE | REVISE | `register_ref` validation's three gates (provenance, behavior, trust-boundary) evaluated **per-finding, not per-register-entry** — two findings sharing one `register_ref` get different dispositions; the complete-logical-bullet digest recipe, computed concretely, correctly changes when a wrapped continuation line is amended |
| [`04-accepted-risk-lifecycle`](04-accepted-risk-lifecycle/) | REVISE | REVISE | `accepted-risk` full lifecycle (`proposed`→`confirmed`/`rejected`→`reopened`, then terminal re-disposition — `incorporated`/`disputed` resolve the reopened item under its existing id, and only a *fresh* accepted-risk proposal takes a new `AR-` id) against the accounting table state by state; design-shaped-fold escalation halts *immediately* (unlike accepted-risk's continue-and-batch), with mechanism/non-mechanism boundary cases including a genuinely-ambiguous one; posture-dependency digest invalidation is two-sided (single- *and* multi-field descriptors, real sha256 values) and demonstrated across a simulated session boundary, not just asserted; and a chosen *cheaper alternative* is followed past its fold — it loses on re-review and escalates again with its own card, pinning that a resolved card authorizes the option chosen and never the ones declined |
| [`05-simplification-card`](05-simplification-card/) | REVISE | REVISE | The simplification card (simplification gate): candidate streak computed *before* the fold, card at the third consecutive HIGH/MEDIUM pass on one component, two-phase pending → resolved write with the finding's slot left empty meanwhile, per-operation accounting (remove and narrow resolve different subsets), *accept the risk* omitted on trust-boundary code, and a finding the chosen operation only partly resolves kept off `incorporated (by simplification)` — built from a real review's passes 1–3 |
| [`06-lockfile-exclusion`](06-lockfile-exclusion/) | (none — exclusion happens before fan-out) | — | Classed `--exclude generated` with per-path plain-text audit entries, disclosure in the pass header (paths and audits as code spans), and lens selection on the **original** diff (security survives the excluded lockfile) — built from a real Dependabot review. **Run, not only read:** `tools/check-runners.py` compares it byte for byte |
| [`07-follow-up-accepted-risk`](07-follow-up-accepted-risk/) | REVISE, then APPROVE | REVISE → APPROVE | Loop economy move 2: a deferral is `accepted-risk (AR-<n>, follow-up <ref>)` under the unchanged lifecycle — doesn't halt loop mode, blocks Converge until confirmed; draft card body (title, repro, XS/S scope) and reference written in one edit; the existing four-option confirmation card shows them; a reference supplied after the disposition (same checkpoint or a later pass) is a sub-line in the current pass's `### Decision cards` entry, sealed block untouched; follow-up values are plain text in code spans and references are an id, a stable item link with no query string and no credential anywhere in it, or a repo path, so a malformed, delimiter-bearing or Markdown-bearing value can't settle a pending card, be misread, or render as a link; a reference for an already-confirmed AR is a record line, not a card; the skill never files or gates on the reference; the deferred fix is honestly `S`, with no short fix available now |
| [`08-size-note`](08-size-note/) | (none — computed from `diff_lines`) | — | Loop economy move 3: the size note at the first checkpoint whose own pass reviewed >3,000 lines with no earlier note; first line of the hand-back before any card (AR card and stall card included, on resume too) and the checkpoint's one recommendation; halts loop mode; never twice (a resumed open checkpoint reuses its note); `--once` exempt and doesn't carry forward; split intent through the ordinary Abort or the stall card's abort records the `Split intent:` line, any other Abort doesn't |

Between them they cover every merge-side item in the plan's acceptance criteria:
dedupe, worst-of, `FAILED` handling, attribution, one HISTORICAL block, one
checkpoint, and both loop-mode halt conditions that depend on merge output.
Scenarios 03 and 04 cover the Risk Posture & Proportionality initiative's
register-match (Phase 1) and accepted-risk/escalation (Phase 2) mechanisms.

## File conventions

- `pass-1.<lensid>.response.json` — one synthetic Codex response per lens, matching
  what the real run writes to `state/<scope-hash>/`. Schema-valid against
  `../../reviewer-output.schema.json` (enforced by `tools/check-examples.py`).
- `pass-1.<lensid>.response.json.malformed` — a deliberately invalid response
  representing a failed lens. The suffix keeps it out of JSON validation; the
  invalidity is the point.
- `input.diff` — the diff under review, when the scenario doesn't reuse one from
  `../selection/`.
- `expected-merge.md` — inputs, expected aggregate verdict with reasoning, expected
  merged list with attribution, the expected pass-log block, the expected
  checkpoint, and the wrong-result table.

Responses are pretty-printed for reviewability. The real runtime writes
single-line JSON; the difference is formatting only.

## Adding a scenario

Pick **one** rule you want protected and build the smallest lens combination that
would break if it were misread. Scenario 02 is the model: it exists because
"raises to at least REVISE" has a plausible wrong reading that silently discards a
BLOCK, and no amount of prose in `SKILL.md` prevents someone implementing the
plausible one. A scenario that merely exercises the happy path protects nothing.
