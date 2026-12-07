# trinity-skills

Three Claude Code skills that formalize the **Claude ⇄ Codex review loop** for planning and code review:

| Skill | What it does |
|---|---|
| **`create-plan`** | Scaffold a new plan markdown file in `docs/` using a canonical template (phases, iterate-review markers, HISTORICAL stubs) — including the project's **risk posture**: what ships, what the blast radius is, what the ship bar is, which code is a trust boundary. |
| **`iterate-plan`** | Iterate a plan between Claude (the editor — whichever model drives the session) and Codex (structured reviewer) until APPROVE. Runs an **architect** and a **product-manager** lens per pass, each fed the plan sections it needs, and merges their findings into one list. Codex never edits — it returns JSON-schema-validated findings + plan corrections + question answers; the editor folds them in. |
| **`iterate-review`** | Same loop applied to **code changes** — a working-tree diff, a feature branch, or a PR (open or merged). Deterministically selects **senior-dev** (always) plus **security** and **QA** based on what the diff touches, then merges their findings. The editor folds them into the working code. |

They're independent — install any one of them — but compose naturally:

```
                              human
                                │
                ┌───────────────┼───────────────┐
                ▼               ▼               ▼
         create-plan ──▶ iterate-plan ──▶ iterate-review
         (scaffold)      (design review)   (code review)
```

Version history, including the breaking changes and the known gaps, is in [`CHANGELOG.md`](CHANGELOG.md).

## Why this exists

Sending a plan or diff to Codex for review is high-value but tedious to do by hand: copy the markdown out, paste into a Codex prompt, copy the response back, manually decide what to incorporate, repeat. The trinity skills automate the shuttle while preserving the load-bearing invariants:

- **Claude is the sole editor.** Codex runs in a `-s read-only -a never` sandbox with `--output-schema` enforcement. It returns structured findings; the editor (the Claude session driving the skill) does every file edit.
- **No silent iteration.** After every pass the human is prompted to Continue / Converge / Abort. The skills never decide convergence themselves.
- **HISTORICAL audit trail.** Every pass appends a `[HISTORICAL]` block to the plan (or pass log) so subsequent passes see the full review history and can spot regressions or unfolded findings.
- **Not everything real is worth fixing here.** A reviewer with no sense of what you're building will file correct findings that are wrong for your project. The editor can decline them — but only against a written risk posture, with the reasoning recorded (see [Risk posture](#risk-posture--proportionality)).

## Persona lenses

One reviewer persona means one framing's blind spots applied to every issue category: an architect framing underweights product fit, a general staff-engineer framing underweights QA edge cases and security trust boundaries. So each pass now runs **several personas concurrently** and merges what they find.

```
                     ┌─ senior-dev ── codex exec ─┐
  select lenses ────▶├─ security ──── codex exec ─┤──▶ the editor merges ──▶ one findings list ──▶ ONE checkpoint
  (deterministic)    └─ qa ────────── codex exec ─┘    (dedupe, worst-of verdict,
                                                        lens attribution)
```

Four properties make this more than "ask the model twice":

- **Selection is a deterministic rules table, never an LLM router.** Lenses are picked by matching changed paths and changed diff lines against globs and regexes declared in each lens file. A router that mis-routes skips the lens that would have caught the bug, so routing is not left to judgment. `senior-dev` always runs as a floor, and genuinely borderline cases **include** the lens — a wasted Codex call is cheaper than a missed category.
- **One pass, one checkpoint.** N lenses produce exactly one merged findings list, one HISTORICAL block, and one Continue/Converge/Abort prompt. Fan-out must not multiply your workload.
- **Worst-of verdict.** The aggregate is the worst lens verdict, so one lens approving cannot carry a pass that another wants revised. Convergence requires every selected lens to approve.
- **A lens that fails is not silently skipped.** It is retried once; if it still fails it is recorded as `FAILED`, forces at-least-REVISE, and **blocks Converge** with a retry option. The loop never converges having quietly dropped a selected lens.

Lenses are data-shaped records in `<skill>/lenses/<id>.md` — frontmatter declaring selection rules and required context, then a persona fragment layered onto the shared reviewer contract. Adding one is a new file. (A pluggable persona-pack loader is [issue #1](https://github.com/kaileconsulting/trinity-skills/issues/1).)

Every folded finding records which lens raised it, so you can measure whether the added lenses are earning their cost.

## Loop mode

Both skills accept `--loop` (alias `--until-approve`), and every checkpoint offers `(L)oop from here`. Loop mode **automates `Continue` only — never `Converge`.** It auto-continues through REVISE passes and halts, handing back to you, on any of six guardrails (seven in `iterate-review`):

- **APPROVE reached** — stops so you make the Converge call.
- **Max-pass cap** — default 6, `--max-passes=N`, a fresh budget per activation. The hand-back groups recent findings by component (see [the simplification gate](#the-simplification-gate)).
- **BLOCK verdict.**
- **Non-convergence** — the merged HIGH+MEDIUM count fails to strictly decrease across two consecutive transitions. Same component grouping on the card.
- **A fold needing human judgment** — an un-incorporated HIGH, or an open question only you can settle (see below).
- **A simplification card** — one component has drawn HIGH/MEDIUM findings on three consecutive passes (see [the simplification gate](#the-simplification-gate)).
- **A size note** (`iterate-review` only) — the pass reviewed more than 3,000 lines; the hand-back opens with a recommendation to split (see [loop economy](#loop-economy)).

Every auto-continued pass still appends its HISTORICAL block, so the loop is unattended but not silent.

### Which questions stop the loop

A reviewer that raises a question classifies it by **who can settle it**, and that label decides whether an unattended loop stops:

| `settled_by` | Meaning | Loop behavior |
|---|---|---|
| `resolvable_in_fold` | answerable from the full plan / the repo — the reviewer only saw a slice | the editor answers it and **continues** |
| `needs_lookup` | a fact settles it, but reaching it needs a call the reviewer can't make | the editor performs the lookup and **continues**; if the lookup fails it becomes `needs_human` |
| `needs_human` | no fact settles it — your preference, risk tolerance, or product judgment | **halts**, always |

Without this, the guardrail read "a question the editor can't answer from the plan + repo context," which lumped all three together: an unattended loop would stop to ask something one file read would have answered. **When a reviewer is unsure, the contract requires `needs_human`** — an unnecessary escalation costs a question, while mislabeling your decision as machine-resolvable invites a fabricated answer. Each label carries a one-line `why` so it can be audited rather than trusted, and the editor overrides a label it doesn't believe.

## The simplification gate

The stall guardrail counts findings, and that misses the most expensive failure: a loop that keeps finding fault with **the same mechanism**, pass after pass, each fold patching one more edge case. The count keeps moving, because every fold produces a new, distinct finding, so the counter sees progress where a human sees churn. In practice the escape always came from you, outside the loop, saying "stop refining and simplify." Since 2.5.0 both skills ask that question themselves.

- **Every finding is tagged with the mechanism it targets** (`[component: <label>]`), chosen by the editor at fold time: same mechanism, same label, however it's worded or whichever lens raised it; a replacement mechanism gets a new label.
- **When one component draws HIGH or MEDIUM findings on three consecutive passes**, the editor stops before folding the third and shows you a **simplification card**. It recommends removing, narrowing or replacing the mechanism. It states what guarantee each option loses and which remaining layer still covers it, and which of the streak's findings each option actually resolves. *Remove the mechanism* is always offered. *Fold once more* is always offered too, and never recommended.
- **It only presents.** Nothing ends a loop, deletes a mechanism, or drops a finding because of a streak. The worst case of an early card is one answer of *fold once more (premature)*, and those answers are counted: if more than one in three early cards is called premature, the threshold moves to 4.
- **Fold-provenance is shown as evidence, not used as a trigger.** Each card lists how many of the streak's findings a previous fold caused, but a fold-caused finding is sometimes the important one, so it never triggers anything by itself ([issue #6](https://github.com/kaileconsulting/trinity-skills/issues/6)).

The rule came from a downstream repo's playbook, where it ended two long loops in 4 and 5 passes. Replayed against the history, it presents the card at pass 3 of a code review whose human made the same call at pass 3, and at pass 6 of a plan review that ground on to pass 10 before removing the mechanism. Both are worked examples under `examples/merge/`.

## Loop economy

Since 2.7.0 both skills carry a short playbook of moves for making a loop converge faster and cheaper. **They're recommendations, never rules:** each reaches you through a decision point that already exists, and nothing applies itself.

- **Lens skip (both skills, guidance only).** Once a lens has approved on two consecutive passes, the editor may ask whether to leave it out for a pass or two (the existing `--lenses` flag). It asks first, checks before every narrowed pass that nothing in the lens's area has changed, and falls back to normal selection when unsure. Each checkpoint checks **coverage first**: after a pass that left a normally selected lens out, the recommendation is "Continue with normal selection" (naming the missing lens), never Converge. In 11 loops where a lens approved twice in a row, it never raised an incorporated HIGH/MEDIUM afterwards. Giant loops rarely qualify, though.
- **Accepted risk with a follow-up (`iterate-review`).** "Fix it in a follow-up instead of growing this loop" is an ordinary accepted risk, `accepted-risk (AR-<n>, follow-up <ref>)`, under the same confirmation card and Converge gate. The disposition carries a drafted ticket (title, repro, scope `XS`/`S`) and a reference, and the card shows them. The skill never files the ticket; your project's own instructions or skills do. It's recommended for edge cases on long or large loops, never for trust boundaries, data loss, or anything a short, correct fix resolves now.
- **Size note (`iterate-review`).** At the first checkpoint whose pass reviewed more than 3,000 lines, the hand-back opens with a recommendation to split into phases (Abort, then `/create-plan`). Across 357 review logs, loops whose first pass was 1–3k lines ran 6+ passes 14% of the time, against 24–28% above 3k.

The thresholds are rules of thumb from one operator's history. The playbook is deliberately short: it gives a capable agent options and the experience behind them, and leaves the unforeseen cases to its judgment. See each `SKILL.md`'s "Loop economy" section.

## Review cost & diff exclusions

Every lens gets the whole diff, and Codex re-sends it across its file-reading turns, so input volume is what a review spends against your ChatGPT usage limit. Reasoning effort barely registers (under 1% of tokens). Two things keep that cost down.

**The reviewer model is pinned** (2.5.1; moved to `gpt-6.1-sol` in 2.6.1 and to `gpt-6.2-sol` in 2.6.2, verified on Codex 0.173.0). Both runners pass `-m gpt-6.2-sol` to every call instead of taking Codex's default, which a Codex release can change. When Codex 0.157.0 silently moved its default to `gpt-6-astra`, reviews started draining the shared 5-hour window at roughly 9× the rate. Cost per pass grows with diff size: on large diffs a `gpt-6.2-sol` lens spends about 2.5× the tokens of a `gpt-6.1-sol` one (see the 2.6.2 correction in the CHANGELOG), which is part of why [loop economy](#loop-economy) exists. If quota behavior ever shifts suddenly, check which model your recent sessions ran: `grep -o '"model":"[^"]*"'` in the newest file under `~/.codex/sessions/`. The pin itself is one constant, `CODEX_MODEL` in `bin/runner_shared.py`.

**Content the reviewer doesn't need leaves the diff, through the runner, and is always disclosed** (2.6.0). Review practice was already excluding it by hand, silently, with nothing to stop a production file going with it. Now:

- **The review's own pass log is dropped automatically.** It already reaches every lens as `=== PRIOR PASSES ===`, so sending it inside the diff was pure duplication. Only the literal default log path (`docs/reviews/code-review-<scope-tag>.md`) is trusted, so a `--log-path` override or a symlinked log slot excludes nothing. A rename or copy between the log and another path always stays reviewed.
- **Anything else is the editor's call, by class:** `--exclude <class>:<path-or-glob>` on `run-pass` / `run-lens`.

  | Class | For | Must hold, or the runner refuses before any Codex call |
  |---|---|---|
  | `governing-plan` | the converged plan the review treats as its spec | the intent names it on exactly one `Governing-plan:` line; it's a regular, non-executable `.md` file |
  | `generated` | lockfiles, generated files (production allowed) | each path has a plain-text audit entry in the intent's `=== EXCLUDED SUMMARY ===` block saying what the editor checked |

  Only plain paths qualify (printable ASCII, no backtick, backslash, double quote or `: `, no component padded with spaces), and audit text is plain too; anything unusual stays in review. There is deliberately no `docs` class: "is this documentation?" kept admitting code during this feature's own review, so other docs are reviewed like code.
- **Every exclusion is visible.** The runner records it in `pass-N.summary.json` (`excluded`, with line counts and each `generated` audit), and the pass header's `Scope:` line copies it from there, for example ``branch (excluded: pass-log `docs/reviews/code-review-branch-x.md` 136 lines; generated `composer.lock` 17 lines — `every dist.url is an api.github.com zipball`)``. A diff that exclusions empty entirely creates no pass, and the runner lists what it removed.
- **Exclusion never changes which lenses run.** Selection reads the original diff, so an excluded lockfile still triggers `security`.

The worked example, `iterate-review/examples/merge/06-lockfile-exclusion/`, is a real Dependabot review done this way, and `tools/check-runners.py` runs it byte for byte. Expect roughly 10–20% less input per lens on plan-driven branches; the pass summary's `diff_lines` shows what was removed each pass. The check on actual savings is the `used_percent` Codex logs per call.

## Risk posture & proportionality

Every version before this one made the reviewer **find more**. That has a cost the loop couldn't see: a finding can be entirely correct and still be disproportionate to what you're actually building — hardening for a scale you'll never reach, an auth boundary your deployment topology already provides, an edge case whose worst outcome is mild inconvenience. Folding those anyway is how review cost ends up 2–3× build cost, and how a phase takes ten passes instead of four.

The fix is not a laxer reviewer. It's giving the loop **the project's own risk posture**, and giving the editor a principled, recorded way to say *no* — in **both** skills: `iterate-review` had this from 2.3.0; `iterate-plan` gained the same machinery in 2.4.0, ported nearly verbatim.

```
create-plan                iterate-plan / iterate-review
────────────               ────────────────────────────────────────────
PF- posture fields ──────▶ posture reaches every lens's input
(what ships, blast         (a plan's own `## Risk posture` section
 radius, ship bar,          arrives with the plan; iterate-review
 trust boundaries)          composes a RISK POSTURE intent block)
                                        │
                                        ▼
                           reviewer files a finding
                                       │
docs/risk-posture.md ────▶ ┌───────────┴───────────┐
(accepted risks,           ▼                       ▼
 RR- entries, read at      register-match          accepted-risk (AR-<n>)
 HEAD by iterate-plan)     already accepted,       new proposal → YOU confirm
                           no edit, no re-ask      or reject at a checkpoint
```

**Posture is captured once, at plan time.** `create-plan` asks for it as `PF-` fields, so it exists before any code does and isn't invented mid-argument to win one.

**It reaches every reviewer, in both skills.** A plan's own `## Risk posture` section arrives with the full plan text on every `iterate-plan` pass; `iterate-review` composes the same fields, plus the accepted-risks register, into a `RISK POSTURE` intent block. Either way, the `security` lens stops re-filing "this endpoint has no auth" against a deployment whose perimeter is documented — a real dispute that recurred three times across one project's phases before this existed, re-argued from scratch every time.

**Two ways a finding can be declined, and they're different — in both skills.** `register-match` means *you already decided this* — the finding falls inside a recorded entry's bound, so it needs no code edit (or plan edit) and no fresh confirmation. `accepted-risk` means *this is new* — the editor proposes it with a written rationale, and it stays open, blocking convergence, until you confirm or reject it at a checkpoint. **The editor can propose; only you can accept.**

**A confirmation knows what it rests on.** Every confirmed risk records the posture fields its rationale depends on, plus a digest of their content. Edit one of those fields and the confirmation invalidates itself and comes back for a fresh decision; edit anything else and it stands. Your acceptance was of a specific bound, not of a topic.

**Trust boundaries are exempt from all of it.** Code — or plan content — you named in `PF-shipbar` can never be declined — not via `accept the risk`, not via register-match, not via editor pushback. `iterate-review` reads posture at both the current revision and the diff's base revision, so a same-diff edit can't excuse the defect it's narrowing the boundary for; `iterate-plan` has no diff to anchor to, so it reads the register from **HEAD only, never the working tree** — a freshly seeded, uncommitted register entry is invisible to review until it's committed, and the plan's own posture is checked at both the current pass and the start of the pass, the plan-side analog of the same anti-gaming shape.

**When the editor must stop and ask.** Before folding any finding, it checks whether incorporating it needs a *new mechanism* — a schema change or migration, a new persisted or protocol field, an invariant outliving the request, a background process, a new dependency (`iterate-review`), or, for a plan, a fold that would materially alter approved scope — adding or removing a phase, changing Goals/Non-goals, moving acceptance coverage between phases (`iterate-plan`'s plan-shaping-fold escalation). If so it pauses **at that finding** and presents a decision card rather than quietly designing something (or committing to unapproved scope). Cards are the same shape everywhere the loop needs judgment: a recommendation, up to three alternatives, and an always-available *discuss*. A card is never skipped, and **a resolved card authorizes the option you chose — never the ones you declined.**

What this does **not** do: decide anything for you. Nothing is accepted without your confirmation, nothing on a trust boundary is negotiable, and every declined finding leaves a written rationale in the pass log (or the plan's own HISTORICAL blocks) pointing at the posture field it rests on. The goal is fewer passes spent arguing about things you already settled — not fewer things fixed.

## Prerequisites

- [Claude Code](https://claude.com/claude-code) (the skills run inside it)
- [Codex CLI](https://github.com/openai/codex) — tested against `codex-cli 0.125.0+`. The skills shell out via `codex -a never exec ... --output-schema ...`.
- `python3` ≥ **3.9** — required by the `bin/` runner scripts (stdlib only, no pip installs). macOS ships no interpreter by default; the Xcode Command Line Tools' 3.9.6 clears the floor, as does any Homebrew or distro python3. Runners fail fast with a clear message below the floor.
- `git`, `bash`, and `gh` (only needed for `iterate-review --scope=pr:<n>`).

## Install

```bash
git clone https://github.com/kaileconsulting/trinity-skills.git
cd trinity-skills
./install.sh
```

`install.sh` creates symlinks from `~/.claude/skills/{create-plan,iterate-plan,iterate-review}/` into the cloned repo, so your local Claude Code sees them as installed skills and any `git pull` updates them immediately. It refuses to overwrite existing non-symlink directories (so a hand-edited skill of the same name won't be clobbered).

Because it symlinks rather than copies, **the installed skills track your checked-out branch** — switching to a branch without these skills changes the installed behavior with no warning.

Restart Claude Code after installing for the skills to appear in the available-skills list.

Want the original single-reviewer versions too? `./install.sh --with-v1` — see [V1](#v1--the-original-single-reviewer-skills).

## Quick start

Inside any Claude Code session:

```
/create-plan refactor-payments
```

walks you through plan-type selection (`initiative` or `fix`), phase metadata, and the project's [risk posture](#risk-posture--proportionality), then writes `docs/refactor-payments-YYYY-MM-DD.md`. Fill in TL;DR / Why / Approach, then:

```
/iterate-plan docs/refactor-payments-2026-05-19.md
```

sends the plan to Codex; the editor folds Codex's structured findings back into the file; you confirm Continue / Converge after each pass. On convergence, the editor optionally writes a handoff prompt for a fresh Sonnet session to execute the plan.

Per phase, ship commits then:

```
/iterate-review --scope=branch
```

runs the same loop against `git diff $(git merge-base HEAD main)...HEAD`. Pass log lands at `code-review-branch-<name>.md` next to your work. Other scopes:

- `--scope=working` — uncommitted working-tree changes
- `--scope=pr:123` — open or merged GitHub PR (uses `gh pr diff`)
- `--once` — single-pass review, no loop
- `--loop` — auto-continue REVISE passes, stop at APPROVE (see [Loop mode](#loop-mode))

## Runner scripts & the one-rule permission model

Historically each review pass improvised unique shell to compose lens inputs and invoke Codex — commands that could never be pre-approved, so a 10-pass review meant dozens of opaque permission prompts and a settings file full of dead one-shot rules. The runner scripts replace that with three stable executables under each skill's `bin/` (`run-lens`, `run-pass`, `prune-state`; stdlib-only Python ≥ 3.9). A stable script accepts *arguments*, so one documented allowlist rule per skill covers every invocation:

```json
// .claude/settings.json → permissions.allow — adjust the path to YOUR install:
// symlink install (default ./install.sh):
"Bash(~/.claude/skills/iterate-review/bin/* *)"
"Bash(~/.claude/skills/iterate-plan/bin/* *)"
// copied-directory install: use the directory you copied to, e.g.
"Bash(/path/to/your/skills/iterate-review/bin/* *)"
"Bash(/path/to/your/skills/iterate-plan/bin/* *)"
```

With those rules in place, the review machinery generates **zero further Bash permission prompts** end to end. What remains is deliberate: scope selection at the start, the skills' mandated human checkpoints, and pass-log / plan appends via Claude Code's normal file-edit permissions. The runner composes and invokes; it never folds, never writes pass logs, never decides.

The two skills share their runner machinery literally: `runner_shared.py` and `prune-state` are duplicated **byte-identically** between the two `bin/` directories and hash-checked by `tools/check-parity.py`, so both skills always run the same reviewed lock/publication/validation code. The adapted halves (`review_runner.py` vs `plan_runner.py` — composition and selection) are pinned by per-skill behavioral fixtures instead.

**Pass-log default is off the repo root.** New pass logs default to `<repo-root>/docs/reviews/code-review-<scope-tag>.md` (created on demand); `--log-path` still overrides. **Existing logs are untouched** — no migration, no renames; move old root-level `code-review-*.md` files yourself if and when you want them gathered.

**State cleanup is part of the loop.** On Converge the skill prunes the review's state directory (`prune-state --scope <hash> --yes`) — the pass log is the durable record; composed inputs, raw responses, and pass summaries are intermediates. Pass `--keep-state` to keep them for auditing or debugging a bad merge. For runs that were aborted or abandoned, `prune-state` is age-based and dry-run by default: `prune-state --older-than 30 --yes` removes state untouched for 30 days (30 is an example, not policy — pick your own threshold). It never touches pass logs, `state/<hash>.json` records, anything outside `state/`, or a scope holding a live run lock; `prune-state --force-unlock <scope>` is the explicit recovery path for a wedged lock. Bare `prune-state` prints a read-only overview of accumulated state.

## Directory layout

```
trinity-skills/
├── create-plan/
│   ├── SKILL.md
│   └── template.md
├── iterate-plan/
│   ├── SKILL.md
│   ├── bin/                        # runner scripts: run-lens, run-pass, prune-state
│   ├── reviewer-prompt.md          # shared contract; defers ROLE/FOCUS to the lens
│   ├── reviewer-output.schema.json
│   ├── lenses/                     # architect, product-manager + selection rules
│   ├── examples/                   # merge + composition goldens, a real Codex response
│   └── state/                      # gitignored at runtime; only example.json tracked
├── iterate-review/
│   ├── SKILL.md
│   ├── bin/                        # runner scripts: run-lens, run-pass, prune-state
│   ├── reviewer-prompt.md
│   ├── reviewer-output.schema.json
│   ├── lenses/                     # senior-dev, security, qa + selection rules
│   ├── examples/
│   │   ├── selection/              # routing fixtures + runnable reference impl
│   │   ├── composition/            # byte-deterministic assembly goldens
│   │   └── merge/                  # merge / verdict-aggregation goldens
│   └── state/                      # gitignored at runtime
├── v1/                             # frozen single-reviewer skills (see below)
├── tools/                          # dev-time checks (see below)
└── docs/                           # plans; archive/ holds shipped ones,
                                    # reviews/ holds in-flight pass logs
```

Two files live in **your** repo rather than this one: `docs/<plan>.md` (written by `create-plan`, carrying the `PF-` posture fields) and `docs/risk-posture.md` (the accepted-risks register, written only when you confirm an entry). Neither is created speculatively — the register appears the first time you accept a risk.

`state/` directories hold per-invocation run state (per-lens Codex response JSON, final state files). They're populated at runtime through the symlink and excluded from version control.

## Dev checks

The skills are prose, so two failure modes are invisible without tooling: the two skills' shared machinery drifting apart, and fixtures quietly ceasing to mean anything. `tools/` guards both.

```bash
tools/check-all.sh          # everything; requires python3 + pip install jsonschema
```

Its output is the live count of what's covered — deliberately not restated here, since a number in prose goes stale the first time a fixture is added.

| Check | What it asserts |
|---|---|
| `iterate-review/examples/selection/check-selection.py` | A **second implementation** of the deterministic selection rules, run against a set of golden diff fixtures. The rules claim any two implementations agree; until this existed there was one, and it was a language model reading prose. |
| `tools/check-examples.py` | Every fixture validates against its skill's schema — and fixtures whose *names* make a claim have that claim verified. |
| `tools/check-parity.py` | Every shared-machinery rule is present in **both** skills' per-pass loops (semantic parity, not byte-identity: prose may differ, rules may not); phrases that must be **absent** stay absent (a lifted rule's old wording, the sibling side of a deliberate asymmetry); and the designated shared runner files (`runner_shared.py`, `prune-state`) are **byte-identical** across both `bin/` directories, by content hash. |
| `tools/check-loop-economy.py` | `iterate-review`'s skill-only loop-economy rules — accepted risk with a follow-up, the size note and its placement in step 14 — plus a few phrases that must stay absent and the presence of worked examples 07 and 08. (The lens-skip rules, shared by both skills, are in `check-parity.py`, including the coverage-first line, which must sit inside each checkpoint step before the Converge recommendation.) Both pin only the playbook's commitments, not its wording. |
| `tools/check-cluster-streak.py` | The simplification gate's streak counting (`cluster_tracker.py`), boundary case by boundary case, including a real 11-pass review end to end — and that the threshold written into each SKILL.md matches the development constant. |
| `tools/check-provenance-recipe.py` | The shared `jq` analytics recipe reproduces its tallies from sample state files, reading schema 1 and 2 side by side, including the simplification-card measures. |
| `tools/check-runners.py` | The iterate-review runner scripts' promised behavior: byte-deterministic composition, strict diff sectioning and every exclusion rule (each refusal, the crossing-rename keep, the disclosure format, scenario 06 run byte for byte), exit contracts, lock lifecycle, pass-log resolution, prune safety — against a copied install with a fake `codex`. |
| `tools/check-scope-classification.py` | The production/non-production path heuristic (`scope_classifier.py`), boundary case by boundary case, and that SKILL.md step 3's prose lists exactly the segments and root doc names the code uses. |
| `tools/check-plan-runners.py` | The iterate-plan port's adapted behavior: section extraction, always-all selection, `--plan`/`--note` boundaries, plus a wiring smoke over the shared contracts. |
| `tools/test-checkers.py` | Tests that the checkers above actually fail when they should. |

Worth knowing what they don't cover: `check-parity.py` checks a rule is *stated*, not that it is *correct*, and the merge step is deliberately not scripted — semantic dedupe is the editor's judgment, so it ships worked goldens to compare against rather than assertions. See `tools/README.md`.

## V1 — the original single-reviewer skills

`v1/` holds `iterate-plan` and `iterate-review` frozen as they shipped before persona lenses: one Codex call per pass, no selection, no fan-out, no merge, no loop mode.

```bash
./install.sh --with-v1
```

They install as `iterate-plan-v1` / `iterate-review-v1` and coexist with the current skills — separate state, separate pass logs, and descriptions written so a generic "review this" request routes to the current version. For a short diff where one reviewer pass is plainly enough, V1 is the smaller tool.

To roll back entirely instead: `git checkout v1.0 && ./install.sh`. Details and the full list of what differs from the snapshot are in [`v1/README.md`](v1/README.md).

## How it works under the hood

Each iterate-* skill invokes Codex as one subprocess **per selected lens**, each with three structural guarantees:

1. **Sandbox** — `codex -a never exec -m gpt-6.2-sol -s read-only --skip-git-repo-check` makes file writes structurally impossible from Codex's side. The reviewer model is pinned in `bin/runner_shared.py` (`CODEX_MODEL`) rather than inherited from Codex's default, which can change with any Codex release; reasoning effort still comes from `~/.codex/config.toml`.
2. **Output schema** — `--output-schema <reviewer-output.schema.json>` forces Codex's response into a strict JSON shape (verdict + findings + corrections + answers). Free-form prose is rejected by Codex's runtime before it reaches the editor.
3. **Patch-marker rejection** — the editor scans each response for `*** Begin Patch`, unified-diff markers, and merge-conflict markers before folding. Defense in depth against a Codex response that smuggles a patch into a description field.
4. **Reviewer text is data, never control.** Findings are model-authored strings written into a pass log that also carries the review's own progress markers. They're sanitized to single logical lines with marker sequences escaped, and progress is only ever read from editor-written structural positions — so a crafted source comment can't induce a lens to emit a line that makes a resuming session think an unfixed HIGH was already handled.

This makes the editor/reviewer separation a structural property of the system, not a trust property. Even an out-of-contract response gets caught at the gateway.

The lens fan-out sits on top without weakening any of it: the shared `reviewer-prompt.md` carries the contract and defers only ROLE and FOCUS to the lens fragment, so every lens runs under identical restrictions and returns the same schema. Merging N responses into one findings list is the editor's job, consistent with the editor-as-sole-editor — dedupe collapses findings that share **both** a location and an asserted defect, so two distinct concerns about the same line stay distinct, and a finding both lenses raised keeps both attributions.

## License

MIT — see [LICENSE](LICENSE).

## Contributing

Issues and PRs welcome. Two things to know:

- **Run `tools/check-all.sh`** before opening a PR, and add a check's own failure mode to `tools/test-checkers.py` in the same change that adds the check. A check never observed failing has not been shown to work.
- **Don't edit `state/`** in PRs — it's runtime artifact. Only `state/example.json` is tracked, and that's reference documentation, not test data.
- **Reviewer prompts (`reviewer-prompt.md`), schemas (`reviewer-output.schema.json`), and lens records (`lenses/*.md`) are load-bearing** — changing them changes how every plan / diff is reviewed going forward. Treat edits to those files as protocol changes, not refactors. `lenses/README.md` is the source of truth for selection semantics; `check-selection.py` reads its rule data rather than restating it, so a rules change may legitimately fail the fixtures. Update the goldens deliberately, not reflexively.
- **Keep the two skills' shared machinery in semantic parity.** `iterate-plan` steps 5–10 and `iterate-review` steps 9–16 describe the same machine in deliberately different prose. Editing one and forgetting the other produces no error anywhere except `tools/check-parity.py`.
- **Don't fix bugs in `v1/`.** It's a frozen snapshot; its value is behaving the way it behaved. See [`v1/README.md`](v1/README.md).
