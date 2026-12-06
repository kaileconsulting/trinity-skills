# Scenario 08 — size note at the checkpoint

Pins `../../../SKILL.md`'s [Loop economy](../../../SKILL.md#loop-economy--moves-the-editor-may-recommend)
move 3 and step 14's "Size note first, when due." The size note is a
**checkpoint note, not a card**. It appears at the first checkpoint whose own
pass reviewed more than 3,000 lines, with no note on an earlier pass. It is
the first line of the hand-back, before any card or question, and it halts
loop mode. The human answers with the ordinary checkpoint choice. Read, not
run, per this directory's convention (`../README.md`). There are no lens
responses: the note is computed from the pass summary's `diff_lines` alone.

## Case A — large from pass 1, split chosen through the ordinary Abort

**Pass summary (pass 1):** `diff_lines: {original: 6912, reviewed: 6703}`.
The difference is the self-excluded pass log plus an `--exclude generated`
lockfile.

Step 8's scope summary showed the captured size (6,912 lines) before pass 1,
for information only. That isn't the note.

**Pass 1 block, beneath its header line** (written before the hand-back is
shown):

```markdown
Size advisory: 6703 reviewed lines (6912 captured) > 3,000
```

**Expected checkpoint hand-back.** The first line is the note. One `AR-1` is
proposed, so its confirmation card follows the note and doesn't precede it:

> Size note: this pass reviewed `6703` lines (`6912` captured). Loops whose pass-1 diff was over 3,000 lines run 6+ passes about twice as often (28% at 3–5k, 24% at 5k+, vs 14% at 1–3k). I recommend splitting into phases: choose **Abort** at the checkpoint (after any confirmation cards; on a stall card, its *abort*) and start a phasing plan with `/create-plan`; otherwise proceed with the choices below.
>
> *(then the AR-1 confirmation card)*
>
> Pass 1: REVISE across senior-dev, security, qa, 9 findings, 2 corrections. Recommendation: Abort to split (size note); otherwise Continue. Choose: (C)ontinue / (V)Converge / (A)bort / (L)oop.

The summary's fallback is written after AR-1's card is answered. Here the
pass is REVISE, so it's Continue either way. Had the pass been a
full-coverage APPROVE meeting every other Converge condition, confirming AR-1
*for this review only* would make it `…otherwise Converge` (confirm + add to
register changes the register after capture, so it stays Continue),
and deferring it would leave `…otherwise Continue`. The first-line note
never states a fallback, so it can't contradict the summary.

The human answers AR-1's card, then chooses **Abort** and says "splitting
this into phases — the export pipeline first." The pass seals `[HISTORICAL]` with one extra line, because
the human gave split intent:

```markdown
Split intent: phasing plan to start via /create-plan — first phase: export pipeline
```

The state file records `final_action: aborted`, as for any abort.

**Case A, interrupted.** Suppose the session stops right after the edit
that recorded the Abort choice and the `Split intent:` line, before the pass
is sealed. The log has both, but resume treats an open ordinary checkpoint
as needing a fresh choice (the split line records intent, not Abort state),
so it re-presents the checkpoint and resets the split line: the edit that
records the new choice deletes the old line and writes one only if the new
choice is Abort to split (with whatever first phase the human names now).
Continue, Converge, Loop, or an Abort for another reason leave no split
line. There is never a second split line.

**Case A′ — same pass, Abort for another reason** ("wrong base branch").
There's no split intent, so no `Split intent:` line is written. Everything
else is identical.

## Case B — crosses the threshold later; split through the stall card's abort

Pass 1 reviewed 2,410 lines, so it gets no note, and the human activated
loop mode. Folds grew the diff:

| Pass | `diff_lines.reviewed` | HIGH+MEDIUM | Checkpoint |
|---|---|---|---|
| 1 | 2410 | 6 | manual, (L)oop chosen, no note |
| 2 | 2890 | 6 | auto-continued |
| 3 | 3260 | 6 | **halts**: size note, its first line; non-convergence also fired |

At pass 3 two things are due at once. The size note comes first, then the
non-convergence stall card:

> Size note: this pass reviewed `3260` lines (`3410` captured). Loops whose pass-1 diff was over 3,000 lines run 6+ passes about twice as often (28% at 3–5k, 24% at 5k+, vs 14% at 1–3k; measured by pass-1 size — this review crossed the line at pass 3). I recommend splitting into phases: choose **Abort** at the checkpoint (after any confirmation cards; on a stall card, its *abort*) and start a phasing plan with `/create-plan`; otherwise proceed with the choices below.
>
> *(then the non-convergence stall card with its cluster section: recommendation **abort** (to split); alternatives continue anyway, switch to manual; or type to discuss)*

The human picks the stall card's *abort* and says only "split it," with no
first phase named. **One log edit** resolves the stall card to `chosen:
abort` and adds `Split intent: phasing plan to start via /create-plan —
first phase: TBD`. The editor doesn't guess a scope or hold the Abort open
to ask for one. If the session stops right after that edit,
the resumed session finds both, exactly once. There is no state where the
Abort is settled but the split intent is missing. Because the stall card's
`chosen: abort` is a settled card, the resumed session completes the abort
path: it seals the pass and writes the state file with `final_action:
aborted`. It doesn't re-ask the checkpoint or start another pass. (Contrast
the interrupted ordinary Abort in Case A, which is re-presented.)

**Counterfactual: crash after *continue anyway*.** The human picks
*continue anyway*, the card resolves to that, and the session stops before
the pass seals. The resumed session finds the size note and the settled
card. The card's answer is applied: the loop starts pass 4 with no second
split prompt.

**Counterfactual: *discuss* first.** The human chooses *discuss* and agrees
to switch to manual. The card is re-presented with *switch to manual* as its
recommendation (step 12). The size note above it is unchanged; it's a note,
not the card's recommendation.

**Counterfactual: the human chose *continue anyway* instead.** Pass 4 reviews
3,520 lines. **No note**, because pass 3 already carries one, and only a note
on an earlier pass suppresses a new one. Loop mode auto-continues normally.

## Case B′ — the oversized pass was also narrowed

Pass 4 of another review ran without `security` under the lens-skip guidance
(senior-dev and qa only), reviewed 3,180 lines, and every lens that ran
approved. The note is due, and the ordinary recommendation after a narrowed
pass is Continue with normal selection. The fallback carries it in full:

> Pass 4: APPROVE across senior-dev, qa (narrowed: security left out), 0 findings, 0 corrections. Recommendation: Abort to split (size note); otherwise Continue with normal selection. Choose: (C)ontinue / (V)Converge / (A)bort.

## Case A″ — exactly at the threshold

A pass reviews exactly 3,000 lines (3,140 captured). The threshold is
**strictly more than** 3,000 reviewed lines, so there's no note, no `Size
advisory:` line, and no loop halt. The captured count doesn't matter.

## Case B″ — oversized, narrowed and stalled at once

Pass 5 ran without `security` (an agreed skip), reviewed 3,400 lines, and the
stall guardrail fired. The hand-back is: the size note first; then the
coverage disclosure — "security, normally selected for this diff, didn't run;
I recommend continuing with normal selection"; then the stall card. The
disclosure comes before the card, so *continue anyway* can't advance the
loop before the human has seen it.

## Case C — interrupted before the checkpoint was shown

Pass 1 reviewed 4,100 lines. The editor wrote `Size advisory: 4100 reviewed
lines (4188 captured) > 3,000` into the open pass-1 block, and then the
session crashed before the hand-back was shown. The resumed session finds
the block `[IN PROGRESS]` with the line present. It **reuses** that note as
the first line of the rendered checkpoint and doesn't write a second line.
Loop mode, if active, still halts.

**Variant: a card was pending too.** Suppose the crash came after the AR-1
confirmation card's `(pending)` write as well. The resumed session renders
the existing size note **first**, then re-presents the pending AR-1 card.
The log still has exactly one `Size advisory:` line and one AR-1 card entry.

## Case D — `--once`

A `--once` pass reviews 5,000 lines. There's no checkpoint, so no note is
shown or recorded, and the pass seals and exits. A later invocation's pass
reviews 2,000 lines, so it gets no note: the `--once` pass's count isn't
carried forward. If that later pass had reviewed 3,100 lines, its checkpoint
would carry the note, because the review has no earlier note.

## What a wrong result looks like

| Wrong output | The misreading that produces it |
|---|---|
| A "split / continue" decision card with its own options | The note is a checkpoint note. Split is the existing Abort, and proceed is Continue |
| The AR-1 card or the stall card shown before the note | The note is the first line of the hand-back, before any card or question |
| On resume (Case C variant), the pending AR-1 card is re-presented before the note | The resume path renders an existing note before re-presenting any pending checkpoint card |
| Case B′'s fallback reads `otherwise Continue` or `otherwise Converge` | The fallback is the ordinary recommendation in full, which after a narrowed pass is Continue with normal selection |
| The summary line says `Recommendation: Continue` under a split recommendation | The size note is the checkpoint's one recommendation: `Abort to split (size note); otherwise Continue` |
| Loop mode auto-continues past pass 3 in Case B | A checkpoint carrying the size note halts loop mode |
| Case B's note names *continue anyway* (unavailable if the pass cap also fired), or the stall card recommends *continue anyway* under the split note | The note names only Abort, never the proceed options; the stall card shows its own legal ones and recommends abort to split |
| After a crash following *continue anyway*, resume shows the split prompt again | A resolved stall card is settled; resume applies its answer |
| After *discuss*, the re-presented stall card still recommends abort | Step 12's re-presentation recommends the agreed direction |
| In Case B″ the stall card appears before the coverage disclosure | The disclosure comes right after the size note, before any card |
| A second note at pass 4 in Case B | At most once per review: an earlier pass's note suppresses later ones |
| A duplicate `Size advisory:` line after the Case C resume | A note already on the open pass is reused, not rewritten |
| The first-line note says "or Continue to proceed" and the summary later says "otherwise Converge" | The note carries only the split recommendation; the fallback is stated once, after the cards |
| A note at exactly 3,000 reviewed lines (Case A″) | The threshold is strictly more than 3,000 reviewed lines |
| The note fires from `diff_lines.original` (e.g. 3,050 captured, 2,900 reviewed) | The count is `diff_lines.reviewed`, which is what the lenses actually read |
| `Split intent:` recorded in Case A′ | Only an Abort the human says is to split records the line |
| The stall card's `chosen: abort` and the `Split intent:` line are written in two edits | Split intent is written in the same edit as the Abort choice, so a crash can't separate them |
| After the Case B interruption, the checkpoint is re-asked or another pass starts | The stall card's recorded `chosen: abort` is settled; resume completes the abort path |
| After the Case A interruption, a second `Split intent:` line, or the Abort completed without re-asking | The split line records intent only. Resume re-presents the checkpoint and resets the line |
| The human chooses Continue, Converge or Loop after the Case A interruption and the sealed pass still says `Split intent:` | Resume deletes the line and rewrites it only for Abort to split |
| Case B's split line names a guessed first phase, or the Abort waits for one | An unnamed first phase is `TBD`, never guessed and never a reason to delay the Abort |
| The split line quotes an incident link or customer id from the conversation | The scope is an editor-written summary with no credentials, access links or personal data |
| No `Split intent:` line in Case B | Split intent through either Abort path (ordinary or stall card) records it |
| The note appears at a `--once` exit, or a later pass inherits the `--once` count | `--once` has no checkpoint and doesn't carry its count forward |
| The skill creates the phasing plan or cuts the branch | The note points to `/create-plan`; the human starts it |
