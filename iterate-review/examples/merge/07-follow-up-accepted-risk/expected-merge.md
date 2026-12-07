# Scenario 07 — accepted risk with a follow-up

Illustrates `../../../SKILL.md`'s [Loop economy](../../../SKILL.md#loop-economy--moves-the-editor-may-recommend)
move 2. Deferring a finding to a follow-up is an ordinary `accepted-risk`:
the same `AR-<n>` lifecycle, confirmation card and Converge gate as any
other, plus a drafted follow-up and a reference. Read, not run, per this
directory's convention (`../README.md`).

## Setup

A branch review of a reporting feature, about 7,000 reviewed lines, in loop
mode since pass 3. Pass 4's fold added an in-memory sort to fix a MEDIUM
about unstable row order in exports.

**Posture** (governing plan):

```
PF-blast: Report exports are read-only and regenerable on demand; a failed
          export changes no stored data. Orgs over 100k matching rows are <2%
          of orgs and can export by date range.
PF-shipbar: Blocks ship: cross-org data exposure (rows from another org) --
            trust boundary, full rigor. Logged-as-accepted: export limits for
            very large orgs when a date-range workaround exists.
```

**Lens response (pass 5):** [`pass-5.qa.response.json`](pass-5.qa.response.json)
has 1 HIGH and 1 LOW finding. `senior-dev` approved.

## Pass 5 — the editor's judgment

**Finding 1 — "Exports over ~100k rows now fail with a gateway timeout"
(HIGH).** It's real, and pass 4's sort caused it (`introduced_by_pass: 4`).
Why a follow-up fits here:

- It's an edge case with a workaround (fewer than 2% of orgs; date-range
  export still works), on a loop that's already long and large.
- It isn't trust-boundary code and loses no data.
- There's no short, correct fix. Reverting the sort reopens the MEDIUM it
  fixed, and the honest fix (stream pages in index order) is about a day's
  work, which is scope `S`.

The disposition:

```markdown
1. **Exports over ~100k rows now fail with a gateway timeout** — HIGH · lens: qa: reports/export.ts:96 — …
   → Editor: accepted-risk (AR-3, follow-up TBD) — export limit for orgs over 100k rows with a date-range workaround; PF-shipbar's logged-as-accepted class, no stored data affected (PF-blast) · follow-up card: S: stream large exports in index order instead of sorting in memory · repro: export any report matching >100k rows; request returns 504 after 30s · scope: S [introduced_by_pass: 4] [component: export-serialization]
```

Like any proposed accepted risk, this doesn't halt loop mode, and it blocks
Converge until the human confirms it.

## Pass 6 — the checkpoint

Pass 6 returns APPROVE, so the loop hands back. The human asks the agent to
file the follow-up. The agent does that through the project's own tooling
(here an Asana skill). The loop skill itself files nothing. The agent notes
the new task's link in pass 6's log, and the confirmation card shows it:

> **AR-3** · HIGH · `reports/export.ts:96` — exports over ~100k rows time out (introduced by pass 4)
> Rationale: export limit for <2% of orgs, date-range workaround; PF-blast / PF-shipbar logged-as-accepted.
> Follow-up: S: stream large exports in index order instead of sorting in memory · repro: export any report matching >100k rows; request returns 504 after 30s · reference: https://app.asana.com/0/0/1207731
> 1. **Confirm, this review only** (Recommended)
> 2. Confirm + add to register
> 3. Reject (reopens; fix it in this loop)
> 4. Defer (stays proposed; Converge stays blocked)
> *Or type anything to discuss.*

The human confirms, and the editor can now recommend Converge. If no
reference had been supplied, the card would show `TBD`, and confirming
anyway would be the human's call.

## What a wrong result looks like

| Wrong output | Why it's wrong |
|---|---|
| Loop mode halts at pass 5 because of the deferred HIGH | It's an ordinary proposed accepted risk, which doesn't halt the loop |
| Converge recommended while AR-3 is still `proposed` | Filing a follow-up isn't confirmation. Only the human's answer clears the gate |
| The skill calls a ticketing API itself, or refuses to confirm without a reference | The skill never files and never gates on the reference |
| A fix that needs a week, or one a two-line guard would solve, is deferred | Deferral is for fixes honestly scoped `XS`/`S` that aren't short enough to do now |
| A finding about rows from another org is deferred | That's the posture's trust boundary, where accepted-risk is unavailable |
| A signed share link with a token is pasted into the log as the reference | The log is a repo file sent to later reviewers. Record a plain link or an id |
