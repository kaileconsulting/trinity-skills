# Code Review — branch-kyle-loop-economy-impl

## Pass 1 — 2026-12-04 16:29 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines) · **Diff size:** 1683 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **A narrowed APPROVE can still trigger a Converge recommendation** — HIGH · lens: senior-dev, security, qa: iterate-review/SKILL.md:658 and iterate-plan/SKILL.md:1132 recommend Converge on aggregate APPROVE; a narrowed pass can meet that while principle 4 requires a normal-selection pass first, so the checkpoint gives two incompatible instructions.
   → Editor: incorporated — both checkpoint steps now recommend Continue with normal selection after a narrowed pass (a recommendation, not a gate; human choices unchanged); principle 4 cross-references it; new parity rule economy-narrowed-pass-continue. Stays inside pass 10's guidance-only decision: no flag, card, tracking or gate [introduced_by_pass: null] [component: lens-skip-guidance]
2. **Follow-up metadata can alter the recorded confirmation** — HIGH · lens: security: the drafted title, repro and an arbitrary reference are written into the disposition and decision-card records; the existing escaping rule covers reviewer response fields only, so a reference containing line breaks or card delimiters could make a pending acceptance read as settled on resume.
   → Editor: incorporated — follow-up fields join step 12's sanitize-on-the-way-in list (single lines, `→ Editor:`/`N. **`/`chosen:` escaped) and the playbook states card state is read only from the editor-written `chosen:` slot; scenario 07 adds a malformed-reference resume counterfactual; checker rule followup-fields-are-data [introduced_by_pass: null] [component: follow-up-metadata]
3. **Pending checkpoint cards can be replayed ahead of the size note on resume** — MEDIUM · lens: senior-dev: resume re-presents pending cards directly; step 14 requires the size note first; scenario 08 Case C omits the pending-card case.
   → Editor: incorporated — step 14 and move 3 render an existing note before re-presenting any `(pending)` checkpoint card on resume; scenario 08 Case C gains the pending-card variant; checker rule size-resume-order [introduced_by_pass: null] [component: size-note-ordering]
4. **A follow-up reference supplied during the proposing checkpoint has no write path** — MEDIUM · lens: senior-dev, qa: the rule covers references supplied after the proposing pass seals; a reference given during discussion of the proposing pass's own card has no stated location.
   → Editor: incorporated — any reference supplied after the disposition was written (same checkpoint, e.g. during discuss, or a later pass) goes as an indented sub-line in the current open pass's Decision cards entry; scenario 07 adds that counterfactual; checker rule followup-ref-same-checkpoint [introduced_by_pass: null] [component: follow-up-reference-path]
5. **The follow-up fixture defers a short, correct fix and its repro shows no defect** — MEDIUM · lens: senior-dev, qa (security as a correction): scenario 07 bounds the defect to a cosmetic label with an XS fix available now (excluded by the playbook), the cosmetic impact doesn't support HIGH, and the repro's org A/org B story yields a correctly labeled export.
   → Editor: incorporated — scenario 07 rewritten: exports over ~100k rows time out (credible HIGH, <2% of orgs, date-range workaround, fold-introduced by pass 4); reverting reopens pass 4's MEDIUM and the honest fix is a day-long serializer refactor (S, a non-mechanism, so no escalation card and loop mode still continues); repro now shows an observable defect [introduced_by_pass: null] [component: follow-up-fixture]
6. **Lens-skip parity check misses the conditions that restore normal selection** — MEDIUM · lens: senior-dev, qa: tools/check-parity.py principle-3 patterns match "run normal selection instead" without its triggering conditions or the empty-remainder fallback; an in-memory mutation still passed 95/95.
   → Editor: incorporated — principle-3 parity patterns now require the fallback tied to both triggers and the empty-remainder fallback; two negative self-tests (weakened conditions in iterate-plan, dropped empty fallback in iterate-review) report a PARITY GAP [introduced_by_pass: null] [component: lens-skip-parity-check]
7. **Lens-skip guidance leaves changes to reviewed coverage ambiguous** — MEDIUM · lens: security: principle 3 compares the cumulative diff, but the lens sees the reviewed diff; dropping a per-pass exclusion can expose content the skipped lens never saw.
   → Editor: incorporated — iterate-review principle 3 now compares what the lens actually received (reviewed diff after exclusions); a dropped or changed `--exclude` counts as a change. iterate-review only (iterate-plan has no exclusions) [introduced_by_pass: null] [component: lens-skip-guidance]
8. **The size-note fixture recommends both Abort and Continue at one checkpoint** — MEDIUM · lens: qa: scenario 08's hand-back recommends splitting via Abort, then the ordinary summary line says "Recommendation: Continue."
   → Editor: incorporated — the size note is the checkpoint's one recommendation; summary line reads `Recommendation: Abort to split (size note); otherwise Continue`; scenario 08 Case A aligned; checker rule size-one-recommendation [introduced_by_pass: null] [component: size-note-recommendation]

### Code corrections applied

- iterate-review/examples/merge/07-follow-up-accepted-risk/expected-merge.md:76 — sample card omits the standing Discuss path → card entry and rendered card now show discuss as the free-form path; checker requires it
- tools/test-checkers.py:604 — mutation tests look for an identifier printed even when that check is OK → assertions now read the checker's own `FAILED (n): …` summary line

### New questions Codex raised

(none)

### Checkpoint

Recommendation: Continue (REVISE; folds unreviewed). Chosen: (L)oop from here — fresh budget of 6 auto-continued passes (production).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-04 16:27; head SHA `1a69ff8`.

## Pass 2 — 2026-12-04 17:11 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 51 lines) · **Diff size:** 1838 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **Hard rules still recommend Converge after a narrowed APPROVE** — HIGH · lens: senior-dev: the pass-1 fold qualified both checkpoints, but the Hard rules in both skills still say to suggest convergence on APPROVE with no further changes.
   → Editor: incorporated — both Hard rules now suggest convergence only when the checkpoint's Converge recommendation holds (APPROVE, no further folds/changes, no open AR, not after a narrowed pass). Pass 1's fold missed this restatement (claims-vs-behavior sweep) [introduced_by_pass: 1] [component: lens-skip-guidance]
2. **Resuming a narrowed APPROVE can lose the restore-normal-selection recommendation** — HIGH · lens: qa: a resumed editor sees only the lenses that ran and the runner's `forced via --lenses`, which doesn't distinguish a playbook skip from another override, and may recommend Converge.
   → Editor: incorporated — "narrowed" is now defined by what ran, not why: any `--lenses` run with fewer lenses than normal selection would pick, whatever the reason, or any pass whose selection can't be established as normal (e.g. on resume). Both skills; no tracking added [introduced_by_pass: 1] [component: lens-skip-guidance]
3. **Follow-up URLs can send credentials to later reviewers** — HIGH · lens: security: any URL is stored verbatim in the pass log, which later passes feed to Codex; a signed attachment URL would leak a bearer credential.
   → Editor: incorporated — new "No secrets in follow-up fields" rule: references are stable ids, plain links or repo paths, never signed/expiring/token-bearing URLs; repros carry no credentials or personal data; record the bare id or `TBD` instead. Scenario 07 counterfactual; checker rule followup-no-secrets [introduced_by_pass: null] [component: follow-up-metadata]
4. **Lens-skip comparison omits intent and posture changes** — MEDIUM · lens: senior-dev, security, qa: "what the lens actually received" is defined as the reviewed diff, but intent and risk posture (iterate-plan: the register and staged note) are composed separately; a PF-shipbar edit in an excluded plan changes the security lens's job with an identical diff.
   → Editor: incorporated — iterate-review principle 3 compares the reviewed diff and the intent and risk posture composed with it (a PF-shipbar edit or new register entry counts); iterate-plan's compares the plan, staged note and register. Checker rule lens-skip-received-inputs [introduced_by_pass: 1] [component: lens-skip-guidance]
5. **A reference supplied after confirmation has no log location** — MEDIUM · lens: senior-dev, qa: confirm with TBD → Continue → reference supplied next pass; no card entry exists for a confirmed AR, and the earlier ones are sealed.
   → Editor: incorporated — with no card entry this pass (AR already confirmed), the reference is a record line `- follow-up reference (AR-<n>, confirmed): "<ref>"` in the current pass's Decision cards: not a card, no `chosen:` slot, no state change; the template comment allows it. Scenario 07 counterfactual; checker rule followup-confirmed-record-line [introduced_by_pass: 1] [component: follow-up-reference-path]
6. **Follow-up values share delimiters with the accepted-risk record** — MEDIUM · lens: security: a repo path can contain the disposition's `)` and a title can contain the draft's `·` separators, so reconstructing the card is ambiguous even when the right line is read.
   → Editor: incorporated — every follow-up value except the `TBD` keyword and the scope is a double-quoted literal with `\` and `"` escaped; template, move 2 and scenario 07 updated, with a delimiter-bearing-path counterfactual. Checker rule followup-quoted-literals [introduced_by_pass: null] [component: follow-up-metadata]
7. **The size-note checker passes when the rule moves out of step 14** — MEDIUM · lens: qa: tools/check-loop-economy.py searches the whole skill; relocating the paragraph to step 15 still passes.
   → Editor: incorporated — the checker extracts step 14 and requires the size-note rule, its loop halt and the narrowed-pass recommendation there; a new self-test relocates the paragraph to step 15 and asserts failure [introduced_by_pass: null] [component: loop-economy-checker]

### Code corrections applied

- docs/loop-economy-playbook-2026-12-04.md.handoff-prompt.md:7–11 — absolute path to another checkout; names the wrong implementation branch → relative link to the plan; names the impl branch and why it's a worktree
- tools/test-checkers.py:373 — the weakened-fallback mutation removes the bare fallback phrase too, so it can't tell the strengthened rule from the old one → mutation now strips only the triggering conditions, leaving "run normal selection instead" intact

### New questions Codex raised

(none)

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-04 17:10; head SHA `dbd2d8c`.

## Pass 3 — 2026-12-04 17:16 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 88 lines) · **Diff size:** 1993 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **An equal-sized forced pass can omit a normally selected lens** — HIGH · lens: senior-dev: the narrowed-pass test counts lenses; forcing senior-dev+qa where normal selection picks senior-dev+security runs as many lenses and omits security, so Converge can be recommended.
   → Editor: incorporated (by simplification) — card lens-skip-guidance, narrow: step 14/10's coverage-first rule keys on "any lens left out, whatever the reason, or can't establish" — lens identity, not count [introduced_by_pass: 2] [component: lens-skip-guidance]
2. **The checkpoint still gives conflicting instructions after a narrowed APPROVE** — HIGH · lens: qa: both checkpoints keep Converge as the primary rule and add the narrowed-pass exception as a later bullet; iterate-plan still says one APPROVE "is enough"; the summary template has no wording for Continue with normal selection.
   → Editor: incorporated (by simplification) — card lens-skip-guidance, narrow: both checkpoints now have one ordered rule (coverage first, then Converge conditions, then Continue); iterate-plan's "enough" now says "one full-coverage APPROVE"; the summary template lists `Continue with normal selection` [introduced_by_pass: 1] [component: lens-skip-guidance]
3. **A proposed risk can receive a follow-up reference before its card exists** — MEDIUM · lens: senior-dev, qa: a reference supplied on an auto-continued pass (or a mid-fold pause) has neither a card entry nor the confirmed-only record line to go to.
   → Editor: accepted-risk (AR-1) — via the simplification card's *accept the risk*. Worst case is a card showing a stale `TBD` (or an older reference) after a restart; the reference is unverified display text the human already judges on the card, and the filed tracker item remains the source of truth. PF-shipbar logs playbook wording and card copy as shippable with accepted risks, and no path here defers a finding or ends a loop without a human decision. Descriptor ["PF-shipbar"], digest f15720df6fc3a868aa1de7a6a2df38b02394ff4a5defd26aa4a3e9a8312806c5. State: proposed [introduced_by_pass: 2] [component: follow-up-reference-path]
4. **The size-note fallback drops the normal-selection recommendation** — MEDIUM · lens: senior-dev, qa: the size note's fallback is a bare Continue, losing "Continue with normal selection" when the oversized pass was also narrowed; scenario 08 has no combined case.
   → Editor: incorporated — the fallback is now "the ordinary recommendation, in full" (e.g. `…otherwise Continue with normal selection` after a narrowed pass), never shorter; scenario 08 adds Case B′ (oversized and narrowed); checker pattern updated [introduced_by_pass: 1] [component: size-note-recommendation]
5. **Follow-up text can change how the confirmation card renders** — MEDIUM · lens: security: quoting protects the log format but leaves Markdown active; a supplied title or repro can render a deceptive link in the card the human decides on.
   → Editor: incorporated (by simplification) — card follow-up-metadata, narrow: values are plain ASCII with no backtick or line break, always shown in code spans in the log and on the card, so Markdown stays literal; scenario 07 adds a Markdown-title counterfactual [introduced_by_pass: 2] [component: follow-up-metadata]
6. **Lens-skip guidance omits new evidence from the prior-pass log** — MEDIUM · lens: security: the comparison lists diff, intent and posture, but the runner also sends the prior-pass log; a sibling lens's new authorization evidence reaches the next reviewer through it.
   → Editor: incorporated (by simplification) — card lens-skip-guidance, narrow: principle 3 now compares "anything it would receive — not just the diff, but everything the runner sends it", which includes prior-pass findings, with no enumerated list to fall out of date [introduced_by_pass: 2] [component: lens-skip-guidance]
7. **The size-note checker passes when the guardrail auto-continues** — MEDIUM · lens: qa: the checker matches the guardrail label and "checks this first" but not the stop-and-hand-back action; reversing the action still passes 31/31.
   → Editor: incorporated — the step-14 check now requires the guardrail sentence through "→ stop and hand back"; a new self-test keeps the heading, reverses the action, and asserts failure [introduced_by_pass: 2] [component: loop-economy-checker]

### Code corrections applied

(none)

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (lens-skip-guidance, streak 3 — findings p1#1 HIGH [null], p1#7 MED [null], p2#1 HIGH [1], p2#2 HIGH [1], p2#4 MED [1], p3#1 HIGH [2], p3#2 HIGH [1], p3#6 MED [2]; 6 of 8 fold-caused): recommendation — simplify (narrow): one ordered checkpoint rule keyed to coverage ("recommend Converge only if the pass under decision ran every lens normal selection picks for its input; if any is missing or you can't tell, recommend Continue with normal selection; else the existing conditions") and principle 3 reduced to "anything the lens would receive changed (diff, intent, posture, prior-pass findings) or you can't tell → normal selection"; alternatives — simplify (remove): drop lens-skip guidance from 2.7.0 (needs a plan change to G2); fold once more; accept-the-risk omitted (PF-shipbar: dropping a lens is a named trust boundary); chosen: simplify (narrow) (one ordered checkpoint rule keyed to coverage in both skills; principle 3 compares "anything it would receive" with the plan's own "touches that lens's area, or you can't tell" test — the editor's card text said "anything changed", which would make every skip impossible since folds change the diff each pass; flagged to the human at the checkpoint. Label retained, streak 0)
- **Simplification card** (follow-up-metadata, streak 3 — findings p1#2 HIGH [null], p2#3 HIGH [null], p2#6 MED [null], p3#5 MED [2]; 1 of 4 fold-caused): recommendation — simplify (narrow): replace quoting/escaping with the runner's existing audit-text precedent: follow-up values are plain text (printable ASCII, no backtick, no newline), shown in code spans in the log and on the card; references are a tracker id, a link without a query string, or a repo path; alternatives — simplify (remove): keep only the reference and scope in the log, with title/repro in the tracker or conversation (needs a plan change: acceptance says the disposition carries them); fold once more; accept-the-risk omitted (PF-shipbar: a forged confirmation defers a finding without a human decision point); chosen: simplify (narrow) (plain-text values in code spans, restricted reference forms; quoting/escaping rules removed. Label retained, streak 0)
- **Simplification card** (follow-up-reference-path, streak 3 — findings p1#4 MED [null], p2#5 MED [1], p3#3 MED [2]; 2 of 3 fold-caused): recommendation — simplify (narrow): one rule: any reference supplied after the disposition, at any time and in any state, is a state-neutral record line `- follow-up reference (AR-<n>): <ref>` in the current open pass's Decision cards section; cards show the latest; no card sub-lines, no confirmed-only variant; alternatives — simplify (remove): no later-reference recording; the log keeps the disposition's value and later references live in the tracker/conversation (contradicts plan pass 15); fold once more; accept the risk (stale TBD display only; not a trust boundary); chosen: accept the risk (finding 3 → AR-1, proposed; confirmation batched at the checkpoint. Label retained, streak 0)

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-04 17:15; head SHA `c614bf2`.

## Pass 4 — 2026-12-04 21:11 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 131 lines) · **Diff size:** 2065 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **A query-free follow-up link can still carry an access credential** — HIGH · lens: senior-dev, security, qa: a tracker share link can carry a bearer token in its path or fragment; it passes "a link without a query string", is written to the repo log before confirmation, and is sent to later reviewers.
   → Editor: incorporated — a reference is now a tracker id, a stable item link with no query string and no credential anywhere in it (path, fragment or query; never a share or access link), or a repo path; no follow-up field ever carries credentials or personal data; when a link's safety can't be established, record the id or `TBD`. Scenario 07 adds a token-in-path share link; checker rule followup-reference-forms extended. The pass-3 narrow left this gap [introduced_by_pass: 3] [component: follow-up-metadata]
2. **The checkpoint can first consider a follow-up after the disposition is written** — MEDIUM · lens: senior-dev: step 14's Loop economy pointer invites recommending a follow-up accepted risk at the checkpoint, but the draft and reference must be in the original step-12 disposition.
   → Editor: incorporated — step 14's pointer now applies only the checkpoint moves (size note; lens skip for the next pass) and says the follow-up form is chosen at fold time in step 12 and only presented at the checkpoint; move 2's "when to recommend" says the same; checker rule followup-chosen-at-fold-time [introduced_by_pass: null] [component: loop-economy-pointer]
3. **Plan parity passes when the coverage-first rule leaves the checkpoint** — MEDIUM · lens: senior-dev: check-parity matches the ordered rule anywhere in the skill; moving it out of iterate-plan step 10 still passes 97/97.
   → Editor: incorporated — check-parity gains checkpoint-scoped rules with per-skill step bounds; checkpoint-coverage-first must hold inside each checkpoint step; a self-test moves the whole intact rule out of iterate-plan step 10 and asserts a gap [introduced_by_pass: 3] [component: lens-skip-parity-check]
4. **An interruption can lose split intent after the stall card is resolved** — MEDIUM · lens: qa: the Abort choice and the `Split intent:` line are separate writes; a crash between them leaves a settled Abort with no record of the split.
   → Editor: incorporated — the `Split intent:` line is written in the same log edit as the Abort choice (stall-card resolution or checkpoint choice); scenario 08 Case B and a wrong-result row cover the interruption; checker pattern added [introduced_by_pass: null] [component: size-note-split]
5. **The size-note checker misses an inclusive threshold at the checkpoint** — MEDIUM · lens: qa: changing step 14 to "at least 3,000" still passes because the strict threshold remains in the playbook; scenario 08 has no exactly-3,000 case.
   → Editor: accepted-risk (AR-2) — via the simplification card's *accept the risk*. The checker is a documented drift alarm, not a proof (its docstring says so); mutation-proofing every operative detail of the step-14 wording is out of scope, and the read-not-run fixtures plus review passes remain. PF-shipbar allows checker and playbook wording to ship with logged accepted risks; no path defers a finding or ends a loop without a human decision. Scenario 08 still gains Case A″ (exactly 3,000 reviewed lines → no note). Descriptor ["PF-shipbar"], digest f15720df6fc3a868aa1de7a6a2df38b02394ff4a5defd26aa4a3e9a8312806c5. State: proposed [introduced_by_pass: 2] [component: loop-economy-checker]

### Code corrections applied

- iterate-review/examples/merge/07-follow-up-accepted-risk/expected-merge.md:104 — the rendered card paraphrases the persisted repro → the card now shows the exact persisted repro
- tools/test-checkers.py:611 — loop-economy self-tests leave their temp directory behind → cases run in try/finally with shutil.rmtree; nine leftover dirs from earlier runs removed

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (loop-economy-checker, streak 3 — findings p2#7 MED [null], p3#7 MED [2], p4#5 MED [2]; 2 of 3 fold-caused): recommendation — simplify (narrow): pin step 14's size-note rule as one canonical sentence (threshold, first-line ordering, loop halt) matched whole inside step 14, so any change to it fails; guarantee lost: freedom to reword that sentence without touching the checker; covered by: n/a (deliberate). Accounting: p4#5 resolved (the strict threshold is inside the canonical sentence; plus an exactly-3,000 fixture case); p2#7, p3#7 already incorporated. Alternatives — simplify (remove): drop step-14 placement checks and rely on the read-not-run fixtures and the review loop; guarantee lost: placement drift alarm; covered by: Codex review passes only. Accounting: p4#5 not resolved by the checker (moot). Fold once more: add a threshold pattern and a mutation test. Accept the risk: the checker is a documented drift alarm, not a proof, and mutation-proofing every operative detail is out of scope; chosen: accept the risk (finding 5 → AR-2, proposed; exactly-3,000 fixture case added anyway. Label retained, streak 0)

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-04 21:10; head SHA `4926eb4`.

## Pass 5 — 2026-12-05 14:12 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 170 lines) · **Diff size:** 2204 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **The follow-up workflow gives conflicting instructions on screening references** — HIGH · lens: security: move 2 requires establishing a link is safe before recording it, then says the skill adds no reference rule and records the reference without checking it; read literally, an access link could be written before the human sees the card.
   → Editor: incorporated — screening and verification are now separate: the skill never looks a reference up or verifies it, but screens its form locally before every write (an access link becomes its id or `TBD` before reaching the log); "adds no reference rule" replaced by "nothing gates the card's options on the reference"; checker rule followup-screen-not-verify [introduced_by_pass: 4] [component: follow-up-metadata]
2. **A checkpoint can recommend restoring a lens and skipping it again** — MEDIUM · lens: senior-dev, qa: after a narrowed pass (APPROVE or REVISE) the skipped lens may still qualify under the playbook, while the coverage-first rule requires Continue with normal selection; no precedence is stated.
   → Editor: incorporated — both checkpoints state the ordered rule governs: after a narrowed pass (APPROVE or REVISE) the recommendation is Continue with normal selection and the editor doesn't also suggest another skip; the human may still ask for one (principles 2 and 3 apply). New parity rule economy-ordered-rule-governs [introduced_by_pass: 3] [component: lens-skip-guidance]
3. **The coverage rule leaves the selection input ambiguous when exclusions apply** — MEDIUM · lens: senior-dev: "normal selection picks for its input" could be read against the reviewed diff, but step 9 selects from the original diff; an excluded section that is the only security trigger could make a forced pass look like full coverage.
   → Editor: incorporated — iterate-review's coverage rule now says selection reads the original diff before exclusions (step 9), the same basis as the next pass's `--lenses` calculation; principle 3's change check stays on what the lens receives; checker rule coverage-original-diff; parity pattern admits the review-only aside [introduced_by_pass: 3] [component: lens-skip-guidance]
4. **Split-intent logging can carry private conversation details into reviewer prompts** — MEDIUM · lens: security: the first-phase scope comes from the Abort conversation with only a one-line constraint; an incident link or customer id could reach the repo log and later prompts.
   → Editor: incorporated — the first-phase scope is an editor-written one-line summary with no credentials, access links or personal data; scenario 08 wrong-result row; checker rule size-split-scope-safe [introduced_by_pass: null] [component: size-note-split]
5. **Abort to split requires a first-phase scope the operator may not have supplied** — MEDIUM · lens: qa: "split it" gives no first-phase scope, yet the same-edit rule requires one; the editor must guess, write an incomplete record, or delay the Abort.
   → Editor: incorporated — the line is `— first phase: <scope | TBD>`; an unnamed first phase is `TBD`, never guessed and never a reason to delay the Abort; scenario 08 Case B now has the human say only "split it" [introduced_by_pass: 4] [component: size-note-split]
6. **Both fixture checks pass when scenario 07 loses its reviewer response** — LOW · lens: qa: check-loop-economy checks only expected-merge.md; check-examples validates whatever files exist.
   → Editor: incorporated — check-loop-economy requires scenario 07's linked `pass-5.qa.response.json` (FIXTURE_FILES) [introduced_by_pass: null] [component: loop-economy-checker]

### Code corrections applied

- tools/check-parity.py:570 — checkpoint-scoped failures are added to gaps but the summary denominator counts only RULES (prints 96/97 when all whole-file rules pass) → the total now counts checkpoint-scoped rules and says so ("99/99 rules in parity (incl. 1 checkpoint-scoped)")
- iterate-review/SKILL.md:396 — the Decision cards template says the section exists only when a card was presented, but move 2 allows a standalone reference record line for a confirmed risk → the template comment says the record line may be the section's only entry

### New questions Codex raised

(none)

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 14:10; head SHA `6583cb8`.

## Pass 6 — 2026-12-05 14:17 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 205 lines) · **Diff size:** 2282 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **Plan checkpoint can recommend Converge with an invalidated register match** — HIGH · lens: senior-dev: iterate-plan's ordered rule lists full coverage, APPROVE, no pending changes and no open AR; an invalidated register match has no AR id and no pending edit, yet step 7 and the accounting table block Converge until it gets a fresh disposition.
   → Editor: incorporated — iterate-plan's Converge branch now also requires no register-match invalidated without a fresh disposition (iterate-review's already did); both Hard rules now defer to the checkpoint rule "in full" instead of restating a subset. A gap carried from before this change, exposed by the pass-3 rewrite [introduced_by_pass: null] [component: checkpoint-converge-conditions]
2. **Lens-skip suggestions can interrupt unattended loop mode** — MEDIUM · lens: senior-dev: the checkpoint tells the editor to suggest an eligible skip, and a skip needs a human yes, so asking would pause a REVISE pass that loop mode auto-continues.
   → Editor: incorporated — both checkpoints: in loop mode the editor never pauses an auto-continuing pass to suggest a skip; it suggests one only when the loop has handed back; an unattended pass uses normal selection unless an already-agreed skip still covers it and principle 3 passes. Parity rule economy-no-skip-prompt-in-loop [introduced_by_pass: null] [component: lens-skip-guidance]
3. **The checkpoint can omit which coverage is missing** — MEDIUM · lens: security: when coverage-first fires, the hand-back lists only the lenses that ran; a resumed checkpoint can show APPROVE without saying security was skipped or coverage couldn't be established.
   → Editor: incorporated — when coverage-first fires, the hand-back names the normally selected lenses that didn't run, or says coverage couldn't be established (both skills). Parity rule economy-name-missing-lenses [introduced_by_pass: 3] [component: lens-skip-guidance]
4. **The size note points to an unavailable choice when the stall card fires** — MEDIUM · lens: qa: the note says "choose Continue", but the stall card offers continue anyway / switch to manual, and the stall card's own recommendation can say continue right after the note says Abort.
   → Editor: incorporated — when the stall card follows the size note, the note names that card's choices (abort to split; continue anyway / switch to manual to proceed) and the stall card recommends abort; scenario 08 Case B shows both; checker rule size-note-stall-card-choices [introduced_by_pass: null] [component: size-note-recommendation]
5. **Resume doesn't say how to finish an ordinary Abort already recorded for a split** — MEDIUM · lens: qa: split intent is written with the ordinary Abort choice; a crash before sealing leaves the pass open and resume may re-ask the checkpoint.
   → Editor: incorporated (by simplification) — card size-note-split, narrow: the split line records intent only, never Abort state; resume re-presents an open checkpoint like any other, keeps the existing line, never writes a second; scenario 08 adds the Case A interruption; checker patterns added [introduced_by_pass: 4] [component: size-note-split]
6. **Parity passes when Converge is evaluated before coverage** — MEDIUM · lens: qa: check-parity matches the coverage and Converge clauses independently; swapping the two branches in iterate-plan step 10 still passes 99/99.
   → Editor: incorporated — check-parity's checkpoint-scoped rules now match in order (coverage before the Converge branch); a self-test swaps the two branches in iterate-plan with wording intact and asserts a gap [introduced_by_pass: 4] [component: lens-skip-parity-check]

### Code corrections applied

- iterate-review/SKILL.md:396–406 — the Decision cards template's opening sentence says the section exists only when a card was presented → the opening now names both reasons the section is present

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (size-note-split, streak 3 — findings p4#4 MED [null], p5#4 MED [null], p5#5 MED [4], p6#5 MED [4]; 2 of 4 fold-caused): recommendation — simplify (narrow): the `Split intent:` line records intent only, never Abort state. On resume an open block is an interrupted checkpoint like any other: re-present it (the existing behavior for every ordinary Abort, whose choice was never persisted before acting), keep the existing split line, and never write a second one. Guarantee lost: a resumed session can't skip re-asking; covered by: the human re-choosing, with the split line already recorded. Accounting: p6#5 resolved (resume behavior stated); p4#4, p5#4, p5#5 already incorporated; alternatives — simplify (remove): drop the split-intent line (guarantee lost: the logged split intent; covered by: none — contradicts plan acceptance "an Abort the human says is to split records the phasing-plan note"; resolves p6#5 by deletion); fold once more (one sentence making the split line itself the settled-Abort record, so resume completes the abort path without asking); accept the risk (re-ask after a crash is pre-existing behavior); chosen: simplify (narrow) (label retained, streak 0)
- **Accepted-risk confirmation** (AR-1, follow-up-reference-path, proposed pass 3): recommendation — confirm, this review only (stale-TBD display on an unverified reference; human judges the card); alternatives — confirm + add to register; reject (reopens; fix in this loop); defer; discuss — free-form; chosen: confirm, this review only (AR-1 confirmed; descriptor ["PF-shipbar"], digest f15720df6fc3a868aa1de7a6a2df38b02394ff4a5defd26aa4a3e9a8312806c5)
- **Accepted-risk confirmation** (AR-2, loop-economy-checker, proposed pass 4): recommendation — confirm, this review only (the checker is a documented drift alarm, not a proof); alternatives — confirm + add to register; reject (reopens; fix in this loop); defer; discuss — free-form; chosen: confirm, this review only (AR-2 confirmed; descriptor ["PF-shipbar"], digest f15720df6fc3a868aa1de7a6a2df38b02394ff4a5defd26aa4a3e9a8312806c5)
- **Non-convergence stall** (HIGH+MEDIUM 6 → 5 → 5 → 6 over passes 3–6; two consecutive non-decreasing transitions). Cluster section, last three passes by label (committed streak after pass 6): lens-skip-guidance p5 MED×2, p6 MED×2 — streak 2, one below the cluster threshold, 2, — one more HIGH/MEDIUM pass on it triggers the simplification card; size-note-split p4, p5, p6 MED — simplification card presented at pass 6 at streak 3, outcome: simplify (narrow), decided at this checkpoint; follow-up-metadata p4 HIGH, p5 HIGH — streak 0; lens-skip-parity-check p4, p6 MED — streak 1; size-note-recommendation p6 MED — streak 1; checkpoint-converge-conditions p6 HIGH — streak 1; loop-economy-checker p4 MED — simplification card presented at pass 4 at streak 3, chosen: accept the risk; loop-economy-pointer p4 MED — streak 0. Recommendation — switch to manual (pass 6's findings are folded; the remainder is fold-introduced edge cases, the playbook's stall pattern; run pass 7 as a checkpointed verification pass and decide there between converging and carding any residue as follow-up accepted risks); alternatives — continue anyway (loop resumes with a fresh comparison window; one auto-continued pass left in the budget); abort (review ends; folds stay committed, unreviewed since pass 6); discuss — free-form; chosen: continue anyway (loop resumes with a fresh two-transition comparison window; one auto-continued pass left in the budget)

### Lens run summary

- senior-dev: REVISE · security: APPROVE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 14:16; head SHA `b00dd89`.

## Pass 7 — 2026-12-05 14:25 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 247 lines) · **Diff size:** 2384 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **The ordered Converge rule omits deferred human questions** — HIGH · lens: senior-dev: both ordered rules can recommend Converge on a full-coverage APPROVE while a deferred `needs_human` question is still open, though both card contracts make a deferred question Converge-blocking.
   → Editor: incorporated — both ordered rules' Converge branch now requires no `needs_human` question open (deferred or unanswered), matching the card contracts; parity rule checkpoint-open-questions-block. A gap carried from before this change [introduced_by_pass: null] [component: checkpoint-converge-conditions]
2. **Resume can reopen a checkpoint after a settled stall-card Abort** — HIGH · lens: qa, senior-dev: the pass-6 split-line rule re-presents any open checkpoint, including after the stall card recorded `chosen: abort` with the split line; step 12 treats that card as settled and maps it to the abort path.
   → Editor: incorporated — the re-present rule now applies only to an interrupted **ordinary** Abort; after the stall card's recorded `chosen: abort` (settled per step 12) resume completes the abort path, still with one split line; scenario 08 Case B asserts seal + state file, no re-ask, no new pass; checker pattern added. Introduced by pass 6's narrow [introduced_by_pass: 6] [component: size-note-split]
3. **Unknown coverage can still trigger a conflicting lens-skip suggestion** — MEDIUM · lens: qa: skip suggestions are suppressed after a known narrowed pass, but coverage-first also fires when coverage can't be established; the hand-back could recommend normal selection and also ask to omit a lens.
   → Editor: incorporated (by simplification) — card lens-skip-guidance, narrow: one condition in both skills — suggest a skip only at a hand-back where the coverage branch (rule 1) did not fire, so never after a narrowed pass, never with unknown coverage, never by pausing a loop pass; replaces the precedence and loop-mode sentences; parity rule economy-skip-suggestion-condition replaces two rules [introduced_by_pass: 5] [component: lens-skip-guidance]

### Code corrections applied

(none)

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (lens-skip-guidance, streak 3 — findings p5#2 MED [3], p5#3 MED [3], p6#2 MED [null], p6#3 MED [3], p7#3 MED [5]; 4 of 5 fold-caused): recommendation — simplify (narrow): replace the separate precedence and loop-mode sentences with one condition: suggest a skip only at a checkpoint that hands back to the human **and** where the ordered rule's coverage branch did not fire (full coverage established); guarantee lost: none beyond fewer skip suggestions; covered by: n/a. Accounting: p7#3 resolved (unknown coverage fires rule 1, so no suggestion); p5#2, p6#2 subsumed by the single condition; p5#3, p6#3 already incorporated and unaffected; alternatives — simplify (remove): drop lens-skip guidance from 2.7.0 (guarantee lost: the guidance; covered by: existing `--lenses`, status quo; needs a plan change to G2; resolves all by deletion); fold once more (add "or when coverage can't be established" to the precedence sentence); accept-the-risk omitted (PF-shipbar: dropping a lens is a named trust boundary); chosen: simplify (narrow) (label retained, streak 0)

### Checkpoint

Loop budget reached (6 auto-continued passes since activation at pass 1): "hit cap without converging." Pass 7 applied material folds no pass has reviewed, so the recommendation is Continue. Cluster section: lens-skip-guidance — simplification card presented at pass 7 at streak 3, chosen: narrow; size-note-split p6, p7 — card at pass 6 (narrow), streak 1 since; checkpoint-converge-conditions p6 HIGH, p7 HIGH — streak 2, one below the cluster threshold, 2, — one more HIGH/MEDIUM pass on it triggers the simplification card; all other labels at 0. Lens-skip check: security approved at passes 6 and 7 (principle 1 met), but every change since touches checkpoint and decision-card text, which PF-shipbar names as the trust boundary (principle 3), so no skip was suggested. Chosen: Continue (manual; loop mode ended).

### Lens run summary

- senior-dev: REVISE · security: APPROVE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 14:24; head SHA `591753c`.

## Pass 8 — 2026-12-05 15:20 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 284 lines) · **Diff size:** 2429 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **A full-coverage APPROVE can recommend Converge after an unreviewed fold** — HIGH · lens: senior-dev: a lens can APPROVE with a correction; once the editor applies it, every listed condition passes though the lenses reviewed the pre-edit snapshot. The cap guardrail already treats an unreviewed material fold as a reason to Continue.
   → Editor: incorporated (by simplification) — card checkpoint-converge-conditions, narrow: rule 2 in both skills now requires the APPROVE to cover the current content (no material fold/correction after the lenses ran), no FAILED lens, and nothing this skill defines as Converge-blocking open, with examples instead of an exhaustive list; parity rule checkpoint-converge-catch-all replaces checkpoint-open-questions-block. A gap carried from before this change [introduced_by_pass: null] [component: checkpoint-converge-conditions]
2. **The stall card can hide the recommendation to restore lens coverage** — MEDIUM · lens: senior-dev: when size note, stall card and a narrowed pass coincide, the note switches to the stall card's choices and nothing carries the missing-lens disclosure or the normal-selection recommendation.
   → Editor: incorporated — when the coverage branch also fired, the size note (with the stall card) names the lenses that didn't run and its proceed choices read *continue anyway (with normal selection)* / *switch to manual*; checker pattern added [introduced_by_pass: 6] [component: size-note-recommendation]
3. **A resumed checkpoint can seal a split record the operator withdrew** — MEDIUM · lens: qa: resume re-presents an interrupted ordinary Abort and unconditionally keeps the split line; if the operator now chooses Continue or aborts for another reason, the sealed log still says to start a phasing plan.
   → Editor: incorporated — on resume of an ordinary Abort, the edit recording the new choice reconciles the split line: kept (still splitting), first phase updated (changed), removed (Continue or another-reason Abort); never a second line; scenario 08 Case A interruption rewritten with all three outcomes; checker patterns added [introduced_by_pass: 6] [component: size-note-split]

### Code corrections applied

- iterate-review/examples/merge/08-size-note/expected-merge.md:47 — the interruption example says the edit recorded Abort, then says the ordinary choice was never persisted → rewritten: the log records the choice and split line, and resume treats an open ordinary checkpoint as needing a fresh choice
- iterate-review/examples/merge/README.md:34 — scenario 07's summary describes permitted links as query-string-free, omitting the no-credentials rule → now "a stable item link with no query string and no credential anywhere in it"

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (checkpoint-converge-conditions, streak 3 — findings p6#1 HIGH [null], p7#1 HIGH [null], p8#1 HIGH [null]; 0 of 3 fold-caused — each is a Converge blocker the restated list omitted, all gaps carried from before this change): recommendation — simplify (narrow): stop enumerating blockers in rule 2; it reads "recommend Converge when the full-coverage APPROVE covers the **current** content (no material fold or correction applied after the lenses ran), no lens is FAILED, and **nothing this skill defines as Converge-blocking is open** (e.g. an AR in proposed/reopened, an invalidated register-match, a deferred needs_human question)"; guarantee lost: none — the blockers remain defined where they live; covered by: their own rules. Accounting: p8#1 resolved (current-content clause); p6#1, p7#1 subsumed by the catch-all; alternatives — simplify (remove): drop the restated predicate and point rule 2 at step 12's accounting table only (guarantee lost: the checkpoint's one-place summary; covered by: step 12; resolves p8#1 only if the table gains the current-content condition, which it lacks); fold once more (add the material-fold clause to the list); accept-the-risk omitted (PF-shipbar: the convergence gate is a named trust boundary); chosen: simplify (narrow) (label retained, streak 0)

### Checkpoint

Recommendation: Continue (REVISE; pass 8's folds unreviewed). No size note (1230 reviewed lines). Lens-skip: security approved at passes 6–8, but the changes since touch checkpoint text (PF-shipbar's trust boundary), so no skip suggested. Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: APPROVE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 15:19; head SHA `13639d5`.

## Pass 9 — 2026-12-05 15:57 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 322 lines) · **Diff size:** 2480 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **Converge can be recommended on an approval of stale content** — HIGH · lens: senior-dev, qa: "no material change after the lenses ran" misses an operator edit made after the runner captured its input while the lenses were still running; every lens can approve the old snapshot with no fold following.
   → Editor: incorporated — "covers the current content" now means what is under review at the checkpoint is what the runner captured (no fold, correction or human edit since that capture; if that can't be established, it doesn't), in both skills; parity pattern updated. Introduced by pass 8's narrow [introduced_by_pass: 8] [component: checkpoint-converge-conditions]
2. **Converge can be recommended while the editor still has changes queued** — HIGH · lens: qa: the pass-8 rewrite dropped "the editor has no further changes pending"; a full-coverage APPROVE with a correction the editor still intends to make passes every listed condition.
   → Editor: incorporated — both skills' rule 2 again requires "the editor has no further changes pending" beside the current-content check; parity pattern requires it. Introduced by pass 8's narrow [introduced_by_pass: 8] [component: checkpoint-converge-conditions]
3. **A resumed Converge or Loop choice can leave stale split intent** — MEDIUM · lens: senior-dev, qa: the reconciliation removes the split line for Continue or another-reason Abort, but the checkpoint also offers Converge and Loop; either could seal the pass with a contradictory split instruction.
   → Editor: incorporated (by simplification) — card size-note-split, narrow: one reset rule — on resume of an ordinary checkpoint, delete any split line, rewrite only if the new choice is Abort to split; scenario 08 covers Continue/Converge/Loop/other Abort; checker patterns updated [introduced_by_pass: 8] [component: size-note-split]

### Code corrections applied

- iterate-review/SKILL.md:895 — the stall-card size-note wording says to name missing lenses even when coverage-first fired because coverage couldn't be established → the note now carries step 14's disclosure: names the missing lenses when known, else says full coverage couldn't be established
- iterate-review/examples/merge/07-follow-up-accepted-risk/expected-merge.md:161 — the malformed-reference example implies a code span could hold a multiline value → split into two counterfactuals: screening replaces the multiline reference with an id or TBD; a separate single-line marker-like title stays literal and leaves the card pending

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (size-note-split, streak 3 — findings p7#2 HIGH [6], p8#3 MED [6], p9#3 MED [8]; 3 of 3 fold-caused): recommendation — simplify (narrow): replace the case-by-case reconciliation with one reset rule — on resume of an ordinary checkpoint, delete any split line in the open block, then write it again only if the new choice is Abort to split (in the edit that records that choice); the stall card's settled abort is unchanged. Guarantee lost: none; covered by: n/a. Accounting: p9#3 resolved (every non-split choice leaves no line); p7#2, p8#3 already incorporated and subsumed; alternatives — simplify (remove): drop the split-intent line (contradicts plan acceptance; resolves by deletion); fold once more (add Converge and Loop to the removal list); accept the risk (a stale split line after a crash-and-change is a log-text inconsistency the human can see); chosen: simplify (narrow) (label retained, streak 0)

### Checkpoint

Recommendation: Continue (REVISE; pass 9's folds unreviewed). H+M flat at 3 over passes 7–9 (manual mode, so no stall guardrail). Lens-skip: security approved at passes 6–9, but changes since touch checkpoint text (PF-shipbar trust boundary), so no skip suggested. Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: APPROVE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 15:56; head SHA `0d109c4`.

## Pass 10 — 2026-12-05 16:32 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 360 lines) · **Diff size:** 2523 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **Writing the plan's own pass log makes every approval look stale** — HIGH · lens: senior-dev, qa: iterate-plan's pass log lives in the plan file and step 8 opens the pass block before the checkpoint, so "the plan at the checkpoint is what the runner captured" fails on every clean pass.
   → Editor: incorporated — the freshness comparison ignores only the editor's own pass-log writes for this pass; iterate-plan says so explicitly (its pass log lives in the plan file, so a clean APPROVE whose only change is this pass's block still covers the current content); parity pattern requires it. A regression introduced by pass 9's fold [introduced_by_pass: 9] [component: checkpoint-converge-conditions]
2. **Converge can be recommended after the review's risk posture changes** — HIGH · lens: security: the current-content check compares the plan or diff, but the posture and register are supplied separately; a register entry revoked (or a governing plan's PF-shipbar changed) during fan-out leaves the reviewed artifact unchanged.
   → Editor: incorporated — the comparison now includes the posture and register supplied with the reviewed content (iterate-plan: the register and any staged note); parity pattern requires it [introduced_by_pass: 9] [component: checkpoint-converge-conditions]
3. **The size note commits to a fallback before confirmation can change it** — MEDIUM · lens: senior-dev, qa: the first-line note carries the ordinary fallback, but confirming or deferring the accepted-risk cards that follow can change it from Continue to Converge.
   → Editor: incorporated — the note carries only the split recommendation ("otherwise proceed with the ordinary choice in the summary below"); the fallback appears once, in the final summary after the cards; scenario 08 Case A explains confirm vs defer; checker rule size-fallback-after-cards [introduced_by_pass: 2] [component: size-note-recommendation]
4. **A valid follow-up path can lose significant spaces on the card** — LOW · lens: qa: a repo path with a leading or trailing space passes screening but a code span strips one space from each end.
   → Editor: incorporated — no follow-up value has a leading or trailing space, and a repo path has no component starting or ending with one (the classed-exclusion rule); scenario 07 notes it [introduced_by_pass: null] [component: follow-up-metadata]

### Code corrections applied

(none)

### New questions Codex raised

(none)

### Checkpoint

Recommendation: Continue (REVISE; pass 10's folds unreviewed). H+M flat at 3 over passes 7–10; checkpoint-converge-conditions at streak 2 (one below the cluster threshold, 2, — one more HIGH/MEDIUM pass on it triggers the simplification card). Chosen: Abort (pause; resume later with a fresh head or after the weekly quota reset). Pass 10's folds are committed but unreviewed; AR-1 and AR-2 are confirmed; nothing is proposed or reopened.

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 16:31; head SHA `f9ca6b0`.

## Pass 11 — 2026-12-05 19:00 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 395 lines) · **Diff size:** 2574 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

Resumed after the pass-10 pause; the reviewer now runs on a different Codex account (Team).

### Findings

1. **Code review can recommend Converge against stale PR intent** — HIGH · lens: senior-dev, security, qa: the freshness rule compares reviewed content, posture and register, but the PR title/body (or branch commit messages) are a separate intent input; an intent edit during fan-out leaves all three unchanged.
   → Editor: incorporated (by simplification) — card checkpoint-converge-conditions, narrow: rule 2 in both skills now says everything the runner sent the lenses (the reviewed content and every input composed with it) is unchanged since capture, ignoring only the editor's own pass-log writes; no input list; parity pattern updated [introduced_by_pass: 9] [component: checkpoint-converge-conditions]
2. **Resume can halt again after the operator already chose to proceed** — MEDIUM · lens: qa: after a settled stall-card *continue anyway* on an oversized pass, a crash before sealing leaves the open pass's size note, which halts loop mode again; the resume exception covers only a settled Abort.
   → Editor: incorporated — a size note on the open pass halts loop mode unless that checkpoint was already answered: a resolved stall card's `chosen:` is settled, so resume applies it (continue anyway / switch to manual proceed with no second split prompt; abort completes the abort path); scenario 08 counterfactual; checker pattern [introduced_by_pass: 7] [component: size-note-ordering]
3. **The size note can override the direction agreed during stall-card discussion** — MEDIUM · lens: qa: step 12 re-presents a discussed card with the agreed direction as its recommendation, while move 3 says a stall card after a size note must recommend abort.
   → Editor: incorporated — the stall card recommends abort as first presented; after *discuss*, step 12's re-presentation with the agreed direction governs and the size note stays a note; scenario 08 counterfactual; checker pattern [introduced_by_pass: 6] [component: size-note-recommendation]

### Code corrections applied

- iterate-review/examples/merge/08-size-note/expected-merge.md:37 — "confirming AR-1 yields a Converge fallback" ignores that confirm + add to register changes the register after capture → the example now says "for this review only", with every other Converge condition met, and notes the register case stays Continue

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (checkpoint-converge-conditions, streak 3 — findings p9#1 HIGH [8], p9#2 HIGH [8], p10#1 HIGH [9], p10#2 HIGH [9], p11#1 HIGH [9]; 5 of 5 fold-caused — every one traces to the pass-8 "covers the current content" clause): recommendation — simplify (narrow): stop enumerating inputs; rule 2 reads "**everything the runner sent the lenses** (the reviewed content and every input composed with it — intent, posture, register, staged note) is unchanged since capture, ignoring only the editor's own pass-log writes; if you can't establish that, it isn't"; guarantee lost: none; covered by: n/a. Accounting: p11#1 resolved (intent is something the runner sent); p9#1, p9#2, p10#1, p10#2 already incorporated and subsumed. Alternatives — simplify (remove): delete the freshness clause and restore the original "editor has no further changes pending" wording plus the blocker catch-all; guarantee lost: freshness across edits made while lenses run (reverts to the skills' pre-change behavior); covered by: none in the skill — the human chooses Converge. Accounting: p11#1 not resolved by removal → ordinary path: proposed as AR-3 (a human decision point remains at Converge, so PF-shipbar's trust boundary doesn't exclude it); p9#1 and p10#2 likewise revert to the pre-change behavior. Fold once more (add intent to the list); accept-the-risk omitted for the clause as a whole; chosen: simplify (narrow) (label retained, streak 0)

### Checkpoint

Recommendation: Continue (REVISE; folds unreviewed). No size note (1264 reviewed lines). No accepted risks open. Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 18:58; head SHA `4ff71a1`.

## Pass 12 — 2026-12-05 19:31 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 434 lines) · **Diff size:** 2629 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **An excluded edit can change which lenses Converge requires** — HIGH · lens: senior-dev, security, qa: selection reads the original diff before exclusions, but the freshness catch-all covers only what the runner sent the lenses; an edit to excluded content during fan-out can change normal selection (e.g. add security) while the reviewed diff stays byte-identical.
   → Editor: incorporated — the catch-all now covers everything the runner read for this pass: in iterate-review, the captured diff before exclusions (which drives lens selection and exclusion audits) plus every composed input; iterate-plan says "read" too; parity pattern updated. Introduced by pass 11's narrow [introduced_by_pass: 11] [component: checkpoint-converge-conditions]
2. **The size note can offer auto-continue after the pass budget is exhausted** — MEDIUM · lens: qa: with size note, stall card and pass cap coinciding, the note names *continue anyway*, which resets the stall window but supplies no budget.
   → Editor: incorporated (by simplification) — card size-note-recommendation, narrow: the note never names the next decision's options ("choose Abort on the decision that follows …; otherwise proceed with the choices below"); stall-card-specific variants deleted; the stall card still recommends abort as first presented; scenario 08 and checker updated [introduced_by_pass: 6] [component: size-note-recommendation]

### Code corrections applied

- iterate-review/SKILL.md:675 — the size-note guardrail says a note always halts, while move 3 says a settled stall card is applied without another halt → the guardrail now cross-references the settled-card exception

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (size-note-recommendation, streak 3 — findings p10#3 MED [2], p11#3 MED [6], p12#2 MED [6]; 3 of 3 fold-caused): recommendation — simplify (narrow): the note stops naming any decision's choices; it always reads "I recommend splitting into phases: choose **Abort** on the decision that follows and start a phasing plan with `/create-plan`; otherwise proceed with the choices below", and the stall-card-specific wording (naming its choices, the coverage-disclosure variant) is deleted; the stall card's own rule that it recommends abort as first presented stays. Guarantee lost: the note no longer lists the following decision's proceed options; covered by: that decision itself, which shows exactly its legal options. Accounting: p12#2 resolved (the note names no choice that might be unavailable); p10#3, p11#3 already incorporated, unaffected. Alternatives — simplify (remove): delete the stall-card coupling entirely, including "the stall card recommends abort" (guarantee lost: the note and card can disagree, reopening p6#4; covered by: none); fold once more (drop *continue anyway* from the note when the cap has fired); accept the risk (a note naming an unavailable option, while the card itself shows only legal ones); chosen: simplify (narrow) (label retained, streak 0)

### Checkpoint

Recommendation: Continue (REVISE; folds unreviewed). H+M 3 → 2. No size note, no open accepted risks. Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 19:30; head SHA `b108508`.

## Pass 13 — 2026-12-05 20:42 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 469 lines) · **Diff size:** 2665 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **Continue can send the original diff back to the reviewers** — HIGH · lens: security, qa: setup step 3 captures the diff once and Continue returns to step 9, so a literal reading re-sends the pre-fold capture — missing the fold, new selection triggers, and a later size advisory.
   → Editor: incorporated — step 16 now recaptures the scoped diff with step 3's command before every pass and never reuses an earlier capture. The skill's "capture once at setup" wording was a gap carried from before this change (the editor recaptured each pass in practice); the playbook depends on it. Checker rule diff-recaptured-each-pass [introduced_by_pass: null] [component: diff-capture]
2. **Converge can be recommended after the reviewed scope expands** — HIGH · lens: senior-dev: the freshness catch-all names the original diff and composed inputs, but the exclusions are separate runner arguments; withdrawing one during fan-out leaves those unchanged while the reviewed scope grows.
   → Editor: incorporated — the catch-all now reads "everything the runner used for this pass" and names the exclusions applied (iterate-plan: "used"); parity pattern updated. Introduced by pass 12's fold [introduced_by_pass: 12] [component: checkpoint-converge-conditions]
3. **A stall card can hide the recommendation to restore lens coverage** — MEDIUM · lens: senior-dev, security, qa: with the size note no longer carrying the coverage disclosure, an oversized + narrowed + stalled pass can reach the stall card (whose *continue anyway* resumes the loop) without saying which lens didn't run.
   → Editor: incorporated — the coverage disclosure, with the recommendation to restore normal selection, comes right after any size note and before any card, the stall card included (iterate-plan: before any card); scenario 08 adds Case B″; parity and checker patterns. Introduced by pass 12's narrow [introduced_by_pass: 12] [component: lens-skip-guidance]
4. **The size note directs the operator to Abort on an accepted-risk card** — MEDIUM · lens: qa (senior-dev, security as corrections): "choose Abort on the decision that follows" — in Case A the next decision is an AR confirmation card, which has no Abort.
   → Editor: incorporated — the note now says "choose Abort at the checkpoint (after any confirmation cards; on a stall card, its abort)"; scenario 08 and checker updated. Introduced by pass 12's narrow [introduced_by_pass: 12] [component: size-note-recommendation]

### Code corrections applied

(none — both lenses' corrections merged into finding 4)

### New questions Codex raised

(none)

### Checkpoint

Recommendation: Continue (REVISE; folds unreviewed). H+M 2 → 4 (manual mode). No size note, no open accepted risks, no card due (highest streak 2: checkpoint-converge-conditions). Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 20:41; head SHA `2030eb2`.

## Pass 14 — 2026-12-05 21:09 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 504 lines) · **Diff size:** 2727 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **Recapturing branch and PR diffs can still omit the fold** — HIGH · lens: senior-dev, security, qa: folds edit working files, but `--scope=branch` reads committed history and `--scope=pr` reads the published PR; a recapture before the fold is committed or pushed sends the pre-fold diff, and the unchanged capture can then satisfy the freshness check.
   → Editor: incorporated — step 16 now requires folds to be visible in the scope before recapture: working sees them on apply; branch once committed; pr once pushed (by the human or their standing instruction — the skill never commits or pushes on its own); until then the checkpoint names the not-yet-visible folds and withholds the Converge recommendation; checker rule folds-visible-before-recapture. Introduced by pass 13's fold [introduced_by_pass: 13] [component: diff-capture]

### Code corrections applied

- iterate-review/SKILL.md:893–895 (senior-dev, qa) — "the note never names the next decision's options" contradicts its own wording, which names Abort → now "the note names only the split action, Abort; it never lists the proceed options"; scenario 08 and checker aligned

### New questions Codex raised

(none)

### Checkpoint

Recommendation: Continue (REVISE; fold unreviewed). H+M 4 → 1. No size note, no open accepted risks, no card due (diff-capture at streak 2). Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-05 21:08; head SHA `1cab33d`.

## Pass 15 — 2026-12-06 12:30 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 533 lines) · **Diff size:** 2760 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **Working-scope recapture can omit an applied fold** — HIGH · lens: senior-dev, security, qa: step 16 says working scope sees folds on apply, but step 3's plain `git diff` omits untracked files and staged-only changes, so a fold that adds a new file (a test, a policy module) never reaches the lenses and the freshness check still passes.
   → Editor: incorporated (by simplification) — card diff-capture, narrow: step 16 replaces the per-scope visibility rules with one check — the recaptured diff must contain every file the folds touched (an untracked or staged-only file fails it) [introduced_by_pass: 14] [component: diff-capture]
2. **Loop mode has no hand-back for folds awaiting a commit or push** — HIGH · lens: senior-dev: a branch/PR fold needing an operator commit reaches auto-Continue with no guardrail firing; continuing reviews the pre-fold diff, waiting skips the required disclosure.
   → Editor: incorporated (by simplification) — card diff-capture, narrow: a failed capture check hands back at the checkpoint, loop mode included; step 14 lists it as an iterate-review-only guardrail; the parity statement names it [introduced_by_pass: 14] [component: diff-capture]

### Code corrections applied

(none)

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (diff-capture, streak 3 — findings p13#1 HIGH [null], p14#1 HIGH [13], p15#1 HIGH [14], p15#2 HIGH [14]; 3 of 4 fold-caused): recommendation — simplify (narrow): replace the per-scope visibility rules with one scope-agnostic check — before every pass, recapture, and confirm the capture contains every file the folds touched; if any is missing (an untracked or staged file, an uncommitted or unpushed fold), hand back at the checkpoint, loop mode included, naming the missing files and what would make them visible, and don't recommend Converge. Guarantee lost: none; covered by: n/a. Accounting: p15#1 resolved (a missing new or staged file fails the check); p15#2 resolved (the check hands back in loop mode); p13#1, p14#1 subsumed. Alternatives — simplify (remove): drop the recapture/visibility sentences and revert to the original single capture at setup (guarantee lost: folds reaching later passes; covered by: the editor's practice only; p15#1 and p15#2 not resolved → proposed as AR-3, pre-existing behavior); fold once more (add untracked/staged handling to working scope and a loop guardrail); accept the risk (plain `git diff` is the pre-existing working-scope capture); chosen: simplify (narrow) (label retained, streak 0)

### Checkpoint

Recommendation: Continue (REVISE; folds unreviewed). H+M 1 → 2. No size note, no open accepted risks. Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-06 12:29; head SHA `bff0fbb`.

## Pass 16 — 2026-12-06 12:32 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 568 lines) · **Diff size:** 2799 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **A folded file can appear in the recaptured diff while its fold is missing** — HIGH · lens: senior-dev, security, qa: the capture check tests file presence; a file already in the branch diff from an earlier commit passes while its new fold is uncommitted, and a committed fold that restores a file to base correctly drops it from the diff but fails the check.
   → Editor: incorporated — step 16's check now tests where the folds live, by state, not path presence: working — nothing folded is staged-only or untracked; branch — nothing uncommitted; pr — nothing unpushed (local head = PR head). An already-listed file with an uncommitted fold fails it; a committed fold that restores a file to base passes. Step 14's guardrail and the checker updated. Introduced by pass 15's narrow [introduced_by_pass: 15] [component: diff-capture]

### Code corrections applied

(none)

### New questions Codex raised

(none)

### Checkpoint

Recommendation: Continue (REVISE; fold unreviewed). H+M 2 → 1. No size note, no open accepted risks. Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-06 12:31; head SHA `31dd6fb`.

## Pass 17 — 2026-12-06 14:05 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 597 lines) · **Diff size:** 2830 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **The visibility check can miss folds in PR and working scope** — HIGH · lens: senior-dev, security, qa: equal local and PR heads don't prove an uncommitted fold was published; in working scope a file with both staged and unstaged changes isn't "staged-only", yet `git diff` misses its staged fold.
   → Editor: incorporated — working: no folded file untracked or with any staged change (`git diff --cached` empty for folded files, so mixed staged/unstaged fails); pr: no uncommitted changes to folded files and local head = published PR head; branch unchanged; checker patterns. Introduced by pass 16's fold [introduced_by_pass: 16] [component: diff-capture]
2. **The checkpoint can recommend Converge before checking fold visibility** — HIGH · lens: senior-dev: rule 2 is evaluated at the checkpoint, but the visibility check runs only on Continue in step 16; a full-coverage APPROVE with an applied but uncommitted correction can reach a Converge recommendation.
   → Editor: incorporated — the check runs at every checkpoint (before any Converge recommendation or loop auto-Continue) as well as before recapture; rule 2's Converge-blocking examples name it; the guardrail says "this checkpoint's run"; checker patterns [introduced_by_pass: 15] [component: diff-capture]

### Code corrections applied

(none)

### New questions Codex raised

(none)

### Checkpoint

Recommendation: Continue (REVISE; folds unreviewed). H+M 1 → 2. diff-capture at streak 2 (one below the cluster threshold, 2, — one more HIGH/MEDIUM pass on it triggers the simplification card). Step 16's check run on this checkpoint: folds committed before the pass, so it passes. Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-06 14:04; head SHA `25532db`.

## Pass 18 — 2026-12-06 16:10 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 628 lines) · **Diff size:** 2862 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **The capture can omit a fold the visibility check passes** — HIGH · lens: senior-dev, security, qa: a stashed fold leaves the file clean with the branch/PR tip unchanged; a fold committed during a working-scope review leaves no staged change but disappears from `git diff`; an assume-unchanged index flag hides worktree edits — each passes step 16's state check while the next capture omits the fold.
   → Editor: accepted-risk (AR-3) — via the simplification card's *remove*: the fold-visibility check is gone, so a fold the scope can't see (uncommitted or unpushed for branch/PR, stashed, staged or committed during a working review, index-flagged) can reach a pass unseen. That is the original skill's scope semantics, outside this change; the editor commits before branch passes in practice, and a human decision point remains at Converge (PF-shipbar's trust boundary is a loop ending without one). Descriptor ["PF-shipbar"], digest f15720df6fc3a868aa1de7a6a2df38b02394ff4a5defd26aa4a3e9a8312806c5. State: proposed [introduced_by_pass: 17] [component: diff-capture]
2. **An empty recapture can end an active loop without a checkpoint** — HIGH · lens: qa: a fold that removes the last changed hunk yields an empty recapture; step 3's empty-diff exit and the runner's empty-input rejection leave the completed pass with no final choice or state file.
   → Editor: incorporated — step 16 keeps one sentence: an empty recapture doesn't start a pass; it hands back at the checkpoint on the last completed pass, where Converge or Abort proceed as usual; checker rule empty-recapture-hands-back [introduced_by_pass: 13] [component: diff-capture]
3. **A checkpoint can recommend Continue while the capture guardrail blocks it** — MEDIUM · lens: senior-dev: with a fold awaiting a commit, rule 3 recommends Continue (and a stall card's *continue anyway* promises to resume) while step 16 forbids starting a pass.
   → Editor: incorporated (by simplification) — card diff-capture, remove: with the visibility check and its guardrail deleted there is no block for the Continue recommendation or a stall card's *continue anyway* to contradict; a forbidden-phrase check keeps it out [introduced_by_pass: 15] [component: diff-capture]

### Code corrections applied

- iterate-review/SKILL.md:882–883 — the `TBD` sentinel is written bare while references are "always shown in code spans" → `TBD` is now stated to be written bare, not in a code span: a keyword, not a value; checker rule tbd-written-bare

### New questions Codex raised

(none)

### Decision cards

- **Simplification card** (diff-capture, streak 3 — findings p16#1 HIGH [15], p17#1 HIGH [16], p17#2 HIGH [15], p18#1 HIGH [17], p18#2 HIGH [13], p18#3 MED [15]; 6 of 6 fold-caused): recommendation — simplify (remove): delete step 16's fold-visibility check, its checkpoint run and its loop guardrail; keep only the one-line "recapture the scoped diff before every pass" (which the original skill lacked) plus one sentence handing back on an empty recapture. Guarantee lost: automatic detection of a fold the scope can't see (uncommitted, stashed, staged, flagged); covered by: none in the skill — this is the original skill's scope semantics, outside loop economy; the editor commits before branch passes in practice and the human chooses Converge. Accounting: p18#3 resolved (no block to contradict); p18#2 resolved by the kept empty-recapture sentence; p18#1 not resolved → its ordinary path: proposed as AR-3 (pre-existing scope semantics; a human decision point remains at Converge, so PF-shipbar's trust boundary doesn't exclude it). Alternatives — simplify (narrow): replace the state checks with a content check (read the recaptured diff for each fold's expected change, or confirm the file is at base when a fold restored it); guarantee lost: none, but it's a judgment-heavy check that may draw its own edge cases; resolves p18#1 and p18#3, p18#2 needs its own sentence; fold once more (add stash, committed-in-working and index-flag cases); accept the risk (the whole component as AR-3, keeping today's text); chosen: simplify (remove) (label retired: `retired: diff-capture-visibility-check (removed at card 11)`; the kept recapture and empty-recapture sentences stay under diff-capture, streak 0)
- **Accepted-risk confirmation** (AR-3, diff-capture, proposed pass 18): recommendation — confirm, this review only (pre-existing scope semantics; human decides Converge); alternatives — confirm + add to register; reject (reopens; fix in this loop); defer; discuss — free-form; chosen: confirm, this review only (AR-3 confirmed; descriptor ["PF-shipbar"], digest f15720df6fc3a868aa1de7a6a2df38b02394ff4a5defd26aa4a3e9a8312806c5)

### Checkpoint

Recommendation: Continue (REVISE; folds unreviewed). H+M 2 → 3. AR-3 confirmed. No size note. Chosen: Continue (manual).

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-06 16:09; head SHA `68897fe`.

## Pass 19 — 2026-12-06 16:34 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 914 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 662 lines) · **Diff size:** 2895 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

### Findings

1. **An exclusions-only or empty recapture leaves an active review without its final hand-back** — HIGH · lens: senior-dev, security, qa: when a fold removes the last reviewed change but the pass log or an excluded lockfile remains, the runner excludes everything and exits without a summary; step 16's empty-recapture sentence covers only a raw empty diff.
   → Editor: accepted-risk (AR-4) — the empty-diff exit (step 3) and the runner's nothing-left-after-exclusions exit both predate this change; the loop-economy plan doesn't touch them, and with the pass-18 empty-recapture sentence now deleted (finding 2) the behavior is exactly the original skill's. The human can still end the review explicitly; no finding is deferred and no loop ends without a human decision point. Descriptor ["PF-shipbar"], digest f15720df6fc3a868aa1de7a6a2df38b02394ff4a5defd26aa4a3e9a8312806c5. State: proposed, then confirmed at this checkpoint (below) [introduced_by_pass: null] [component: diff-capture]
2. **The empty-recapture hand-back reopens a sealed checkpoint** — HIGH · lens: senior-dev, security (qa as MEDIUM): handing back "on the last completed pass" after Continue reopens a block step 12 has sealed, leaving no writable place for split intent or a re-presented AR card.
   → Editor: incorporated — the pass-18 empty-recapture sentence was an out-of-plan addition; deleted rather than patched, and a forbidden-phrase check keeps it out [introduced_by_pass: 18] [component: diff-capture]

Editor's note (pushback, at the human's prompt): across passes 8–19 the editor folded nearly every finding, including several about behavior that predates this change, and kept adding out-of-plan rules (the freshness clause, diff-capture checks, this sentence) whose own seams drew the next round. From here, pre-existing or out-of-scope findings take `accepted-risk` or `disputed`, not new rules.

### Code corrections applied

(none)

### New questions Codex raised

(none)

### Decision cards

- **Accepted-risk confirmation** (AR-4, diff-capture, proposed pass 19): recommendation — confirm, this review only (pre-existing exit behavior, untouched by this change); alternatives — confirm + add to register; reject; defer; discuss — free-form; chosen: confirm, this review only (AR-4 confirmed; descriptor ["PF-shipbar"], digest f15720df6fc3a868aa1de7a6a2df38b02394ff4a5defd26aa4a3e9a8312806c5) — via the human's wrap-up choice "Converge now, override … with AR-1–4 confirmed".

### Checkpoint

Recommendation (per step 14's rule): Continue — verdict REVISE, and pass 19's deletion is unreviewed. Chosen: **Converge (human override over REVISE)** — the human judged the remaining findings to be the long tail of out-of-plan additions and pre-existing behavior. All accepted risks (AR-1, AR-2, AR-3, AR-4) confirmed; nothing proposed or reopened. Phase 1 docs follow.

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-06 16:33; head SHA `ee74fbe`.

## Pass 20 — 2026-12-07 07:55 [HISTORICAL]

**Scope:** branch (excluded: governing-plan `docs/loop-economy-playbook-2026-12-04.md` 919 lines; pass-log `docs/reviews/code-review-branch-kyle-loop-economy-impl.md` 699 lines) · **Diff size:** 2660 lines · **Scope class:** production · **Verdict:** REVISE (worst-of) · **Posture:** used docs/loop-economy-playbook-2026-12-04.md · **Lenses:** senior-dev, security, qa

A single `--once` verification pass after convergence, on the pre-merge trim (`37d31b5`): the playbook was cut back to short guidance at the owner's direction, removing the edge-case rules passes 3–19 added. The intent told the reviewer that edge-case rules are out of scope by design. Bar for folding, set before reading the findings: a contradiction between passages, a reference to something removed, a stale check or example, or guidance that misleads in an ordinary situation; anything else is disputed.

### Findings

1. **The plan skill's Hard rules still recommend Converge after a narrowed APPROVE** — HIGH · lens: senior-dev, security: step 10's coverage-first line says Continue with normal selection, while iterate-plan's Hard rules say to suggest convergence on APPROVE with no further changes; iterate-review's Hard rules already defer to the checkpoint.
   → Editor: incorporated — iterate-plan's Hard rule now defers to step 10's Converge recommendation, as iterate-review's does. A contradiction the trim introduced when it restored the old wording [introduced_by_pass: 19] [component: checkpoint-converge-conditions]
2. **The Converge recommendation omits blockers the skills define elsewhere** — HIGH · lens: senior-dev: both Converge bullets can recommend Converge while a deferred `needs_human` question is open, and iterate-plan's also omits an invalidated register match; the card contracts make both Converge-blocking.
   → Editor: incorporated — both Converge bullets gain one clause: nothing else this skill says blocks Converge is open (a deferred `needs_human` question; in iterate-plan also an invalidated register match); iterate-plan's "is enough" sentence is gone. The gap predates this release; folded at the owner's choice because the fix is a clause, not a list [introduced_by_pass: null] [component: checkpoint-converge-conditions]
3. **An agreed skip can omit a second lens without consent** — HIGH · lens: security, qa: the trimmed principle 3 no longer says how to build the `--lenses` list; reusing the previous list minus the agreed lens also drops a lens that normal selection newly picks for the upcoming pass.
   → Editor: incorporated — principle 3 in both skills again says the narrowed list is normal selection for the upcoming pass minus only the agreed lens, never last pass's list reused. The trim had cut a sentence from the plan's own principle; parity pins it [introduced_by_pass: 19] [component: lens-skip-guidance]
4. **The size-note example recommends both Abort and Continue** — MEDIUM · lens: senior-dev, qa: scenario 08 Case A's note recommends splitting, then the summary line says "Recommendation: Continue."
   → Editor: incorporated — the playbook says the summary's recommendation agrees with the note (split, otherwise the ordinary recommendation); scenario 08's summary line and wrong-result table updated [introduced_by_pass: 19] [component: size-note-recommendation]
5. **The parity check still looks for retired size-note wording** — MEDIUM · lens: senior-dev, qa: the forbidden patterns that keep the size note out of iterate-plan match pre-trim phrases (`size note first, when due`, `split intent:`); copying the current note and halt into iterate-plan passes.
   → Editor: incorporated — the forbidden patterns now match the current size-note text; a new self-test copies it into iterate-plan and expects PRESENT [introduced_by_pass: 19] [component: lens-skip-parity-check]

### Code corrections applied

- iterate-review/SKILL.md:192 (senior-dev, security) — "senior-dev always runs" beside a human-agreed skip that can omit it → now "`senior-dev` is always selected"
- iterate-review/SKILL.md:656 and iterate-plan/SKILL.md:1134 (senior-dev) — coverage-first requires naming the missing lens even when it can't be established → "name the missing lens when you know it" in both skills
- iterate-review/examples/merge/07-follow-up-accepted-risk/expected-merge.md:59–65 (all three) — the sample card omits the free-form Discuss path and the drafted repro → both added to the sample card
- docs/loop-economy-playbook-2026-12-04.md.handoff-prompt.md:10 (qa) — the handoff still presents Phase 0 as current work → a "Historical" note at the top points to the plan

### New questions Codex raised

(none)

### Outcome

`--once`: no checkpoint. All five findings and four corrections met the bar and were folded with the owner's approval ("Fix all nine"); none asked for an edge-case rule, and none was disputed. No further pass is planned; the fixes are a line or a clause each.

### Lens run summary

- senior-dev: REVISE · security: REVISE · qa: REVISE

### Diff snapshot reference

Diff captured at 2026-12-07 07:53; head SHA `37d31b5`.
