# Scenario 08 — size note at the checkpoint

Illustrates `../../../SKILL.md`'s [Loop economy](../../../SKILL.md#loop-economy--moves-the-editor-may-recommend)
move 3. The first time a pass reviews more than 3,000 lines, the checkpoint
hand-back opens with a note recommending a split. It's a note, not a card:
the human answers with the ordinary checkpoint choice. Read, not run, per
this directory's convention (`../README.md`). There are no lens responses;
the note comes from the pass summary's `diff_lines`.

## Case A — large from pass 1

**Pass summary (pass 1):** `diff_lines: {original: 6912, reviewed: 6703}`.

The pass-1 block records:

```markdown
Size advisory: 6703 reviewed lines > 3,000
```

The hand-back opens with the note, then continues as usual:

> Size note: this pass reviewed `6703` lines. Loops this size run 6+ passes about twice as often. I recommend splitting into phases: choose **Abort** and start a phasing plan with `/create-plan`, or continue as usual.
>
> Pass 1: REVISE across senior-dev, security, qa, 9 findings, 2 corrections. Recommendation: split (see the size note); otherwise Continue. Choose: (C)ontinue / (V)Converge / (A)bort / (L)oop.

If the human aborts to split, the log says so (for example, "Aborted to
split; first phase: the export pipeline"). If they continue, the review
goes on, and no later checkpoint repeats the note.

## Case B — crosses the threshold later, in loop mode

| Pass | `diff_lines.reviewed` | Checkpoint |
|---|---|---|
| 1 | 2410 | manual; the human chooses (L)oop; no note |
| 2 | 2890 | auto-continued |
| 3 | 3260 | **hands back** with the size note |
| 4 | 3520 | no note (pass 3 already gave it) |

Folds grew the diff past 3,000 lines at pass 3. Loop mode hands back there
instead of auto-continuing, so the human sees the recommendation. The note
is given once per review.

## Smaller points

- **The count is the reviewed diff**, after exclusions: 3,050 captured but
  2,900 reviewed gets no note.
- **Exactly 3,000 reviewed lines** gets no note. The threshold is more than
  3,000.
- **`--once` has no checkpoint**, so it shows no note.

## What a wrong result looks like

| Wrong output | Why it's wrong |
|---|---|
| The summary line says a bare "Recommendation: Continue" under the split note | The summary agrees with the note: split, otherwise the ordinary recommendation |
| A separate "split or continue" decision card | The note is a note. Split is the existing Abort |
| Loop mode auto-continues past pass 3 in Case B | A checkpoint carrying the size note hands back |
| A second note at pass 4 | Once per review is enough |
| The note fires on the captured count when the reviewed count is under 3,000 | The count is `diff_lines.reviewed` |
| The skill writes the phasing plan or cuts the branch itself | Splitting is the human's call |
