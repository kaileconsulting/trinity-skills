# Scenario 07 — accepted risk with a follow-up

Pins `../../../SKILL.md`'s [Loop economy](../../../SKILL.md#loop-economy--moves-the-editor-may-recommend)
move 2: a deferral **is** an ordinary `accepted-risk`, written as
`accepted-risk (AR-<n>, follow-up <ref>)`, and step 12's lifecycle,
confirmation card and accounting table apply to it **unchanged**. The only
additions are a drafted follow-up card body (title, repro, scope `XS`/`S`) and
a reference, written in the disposition in one edit and **shown** on the
existing confirmation card. Read, not run, per this directory's convention
(`../README.md`).

## Setup

A branch review of a reporting feature. The pass-1 diff was 7,140 reviewed
lines; the size note fired at pass 1 and the human chose Continue, so there
is no size note here (at most once per review — see scenario 08). Passes 1–4
ran normally. The loop is in loop mode from pass 3.

**Posture** (governing plan):

```
PF-blast: Report exports are regenerable on demand; a wrong header label is
          cosmetic and corrected by re-running the export. No stored data changes.
PF-shipbar: Blocks ship: cross-org data exposure (rows from another org) --
            trust boundary, full rigor. Logged-as-accepted: cosmetic export
            labelling defects that are regenerable.
```

**Lens response (pass 5):** [`pass-5.qa.response.json`](pass-5.qa.response.json)
— 1 HIGH, 1 LOW. `senior-dev` approved this pass (response not shown).

## Pass 5 — fold decisions

**Finding 1 — "Export job can read a stale org context after serialization"
(HIGH, qa).** Pass 4's fold added the context check that runs too early, so
`introduced_by_pass: 4`. The rows are fetched by the original org id, so no
other org's data is exposed. Only the header's display name can be stale, and
that's the cosmetic, regenerable class `PF-shipbar` logs as accepted, not its
trust boundary. The loop is past pass 3 and over 3,000 lines, the fix belongs
to a non-core export path, and an honest fix (capture the display name with
the id, and test an org switch mid-export) is scoped `XS`. The playbook's
"when to recommend" conditions all hold, and none of its "when not to"
conditions apply. Editor proposes a follow-up accepted risk.

Written **in one edit**, with nothing added later to the sealed block:

```markdown
1. **Export job can read a stale org context after serialization** — HIGH · lens: qa: reports/export.ts:118 — the context check … previous org's display name in the CSV header. Rows themselves are fetched by the original org id.
   → Editor: accepted-risk (AR-3, follow-up TBD) — cosmetic header label on a regenerable export, inside PF-blast's bound and PF-shipbar's logged-as-accepted class; not a cross-org row exposure · follow-up card: "XS: export header — capture org display name with org id" · repro: start a long export, switch org before it finishes, header shows the previous org's name · scope: XS [introduced_by_pass: 4] [component: export-org-context]
2. **Retry banner copy says 'saved' before the save resolves** — LOW · lens: qa: …
   → Editor: skipped — LOW, cosmetic; noted for the same follow-up if the human wants it [introduced_by_pass: null] [component: retry-banner]
```

Posture-dependency descriptor `["PF-blast", "PF-shipbar"]` and its
length-prefixed digest are recorded exactly as for any accepted risk (scenario
04 shows the recipe; values omitted here).

**Loop mode does not halt.** A HIGH dispositioned `accepted-risk (proposed)`
satisfies the HIGH guardrail (accounting table, `proposed` row), so pass 5
auto-continues to pass 6. The follow-up form changes nothing about this.

## Pass 6 — the reference arrives after pass 5 sealed

Pass 6 returns APPROVE from both lenses. The loop halts on **APPROVE reached**
and hands back. Before the checkpoint, the human says "file that follow-up."
The agent files it through the project's own follow-up skill (here an Asana
skill). The loop skill files nothing, and filing happens outside any card
step. Asana returns task `1207731` with its URL.

The reference is recorded in **pass 6's** open block, under `### Decision
cards`. The sealed pass-5 block still reads `follow-up TBD`:

```markdown
### Decision cards

- **Accepted-risk confirmation** (AR-3): follow-up reference: https://app.asana.com/0/0/1207731 (recorded pass 6; supersedes pass 5's TBD); recommendation — confirm, this review only (cosmetic, regenerable, XS follow-up filed); alternatives — confirm + add to register; reject (fix now: XS fold); defer; chosen: (pending)
```

### Expected checkpoint (pass 6)

The confirmation card is presented **before** the Continue/Converge choice. It
uses the four existing options and **shows** the follow-up fields:

> **AR-3** · HIGH · `reports/export.ts:118` — stale org display name in export header (introduced by pass 4)
> Rationale: cosmetic, regenerable; PF-blast / PF-shipbar logged-as-accepted.
> Follow-up: "XS: export header — capture org display name with org id" · repro: long export + org switch · scope XS · reference: https://app.asana.com/0/0/1207731
> 1. **Confirm, this review only** (Recommended)
> 2. Confirm + add to register
> 3. Reject (reopens; fix it in this loop)
> 4. Defer (stays proposed; Converge stays blocked)

The human picks 1. `AR-3` moves to `confirmed` and the card's `chosen:` slot is
resolved in place. With no item left in `proposed` or `reopened`, the
aggregate is APPROVE and a normal-selection pass has run, so the editor
recommends **Converge**. The state file's `accepted-risk` count includes AR-3,
like any accepted risk.

**Counterfactual: the human had chosen Defer at pass 6.** AR-3 would stay
`proposed` and Converge would stay blocked (the existing hard gate). The card
would be re-presented at every later checkpoint, showing the most recently
recorded reference.

**Counterfactual: no reference was ever supplied.** The pass-6 card would
show `reference: TBD`. Confirming with `TBD` is the human's call: nothing
gates the options on the reference, and the skill never verifies one.

## What a wrong result looks like

| Wrong output | The misreading that produces it |
|---|---|
| Loop mode halts at pass 5 because of the deferred HIGH | Treated the follow-up form as a new disposition with its own halt rule; it's `accepted-risk (proposed)`, which satisfies the HIGH guardrail |
| Converge recommended at pass 6 while AR-3 is still `proposed` | Treated "follow-up filed" as resolution; only the human's confirmation clears the Converge gate |
| The pass-5 `[HISTORICAL]` block is edited to replace `TBD` with the Asana URL | Edited a sealed block; a later reference goes in the current open pass's `### Decision cards` entry |
| The draft card body is appended to the disposition in a second write on a later pass | The draft and the reference are written in the disposition itself, in one edit |
| A fifth card option ("file follow-up") or a new card type appears | The follow-up form reuses the existing four-option confirmation card unchanged |
| The editor calls a ticketing API from the card step, or the skill refuses to confirm until a reference exists | The skill never files and never gates on the reference; filing follows the project's own instructions, outside any card step |
| The fix is scoped `M` and still recommended as a follow-up | A fix that can't honestly be scoped `XS`/`S` shouldn't be recommended for deferral |
| The finding concerned rows from another org and was still deferred | That's `PF-shipbar`'s trust boundary; accepted-risk (and so its follow-up form) is unavailable there |
