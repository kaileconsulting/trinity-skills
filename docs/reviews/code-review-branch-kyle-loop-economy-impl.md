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
