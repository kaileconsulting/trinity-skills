#!/usr/bin/env python3
"""Pin iterate-review's skill-specific loop-economy rules (2.7.0).

`tools/check-parity.py` covers what BOTH loop skills must say, including the
lens-skip guidance's four principles. Two loop-economy moves exist only in
`iterate-review` (accepted risk with a follow-up, and the size note at the
checkpoint), so parity can't pin them. This checker does, using the same
markdown normalisation as check-parity so formatting never matters. It also
checks that their worked examples exist.

Like check-parity, it's a drift alarm, not a proof: it checks that each rule
is stated, not that it's stated correctly.

Plan: docs/loop-economy-playbook-2026-12-04.md (Phase 0).

Usage:
    tools/check-loop-economy.py
"""

from __future__ import annotations

import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(REPO, "iterate-review", "SKILL.md")
MERGE = os.path.join(REPO, "iterate-review", "examples", "merge")

# (rule id, description, patterns that must ALL appear in normalised text)
RULES: list[tuple[str, str, list[str]]] = [
    # --- move 2: accepted risk with a follow-up ---------------------------
    ("followup-is-accepted-risk", "a deferral is an ordinary accepted risk, lifecycle unchanged",
     [r"is an accepted risk, not a new disposition",
      r"accepted-risk \(ar-<n>, follow-up <ref>\)",
      r"lifecycle applies unchanged"]),
    ("followup-template", "the pass-log disposition template admits the follow-up form",
     [r"accepted-risk \(ar-<n>\[, follow-up <ref> \| tbd\]\)"]),
    ("followup-one-edit", "draft body and reference written in the disposition, in one edit",
     [r"title, repro, and suggested scope \(xs or s\)",
      r"in the disposition itself, in one edit"]),
    ("followup-card-shows", "the existing confirmation card shows the draft and reference",
     [r"the existing accepted-risk confirmation card shows them",
      r"same four options, same outcomes, nothing gated on the reference"]),
    ("followup-never-files", "the skill never files anything",
     [r"the skill never files anything"]),
    ("followup-later-ref", "a later reference goes in the current open pass, never a sealed block",
     [r"current open pass's ### decision cards entry",
      r"never by editing a sealed \[historical\] block"]),
    ("followup-plain-text", "follow-up values are plain text in code spans (runner audit precedent)",
     [r"follow-up values are plain text in code spans",
      r"printable ascii with no backtick and no line break",
      r"a card's state is read only from its editor-written chosen: slot"]),
    ("followup-ref-same-checkpoint", "a reference given during the proposing checkpoint uses the same path",
     [r"later in the same checkpoint \(e\.g\. during discuss on the proposing pass's own card\)"]),
    ("followup-reference-forms", "references are an id, a query-string-free link, or a repo path; no secrets",
     [r"a reference is only a tracker id, a stable item link with no query string and no credential anywhere in it",
      r"no follow-up field ever carries credentials or personal data",
      r"when you can't establish that a link is safe to record, record the tracker id or tbd"]),
    ("followup-screen-not-verify", "references are screened locally before every write, never looked up",
     [r"never looks a reference up or verifies it",
      r"locally and before every write, is screen the reference's form"]),
    ("size-split-scope-safe", "split scope is editor-written, secret-free, TBD when undecided",
     [r"first phase: <scope \| tbd>",
      r"editor-written one-line summary with no credentials, access links or personal data",
      r"never guessed, and never a reason to delay the abort"]),
    ("size-note-names-no-options", "the note names only Abort, never the proceed options; the stall card recommends abort",
     [r"the note names only the split action, abort; it never lists the proceed options",
      r"when the stall card follows the note, the card's recommendation is abort \(to split\) as first presented",
      r"if the human chooses discuss, step 12's rule governs the re-presented card",
      r"choose abort at the checkpoint \(after any confirmation cards; on a stall card, its abort\) and start a phasing plan with /create-plan; otherwise proceed with the choices below"]),
    ("diff-recaptured-each-pass", "Continue recaptures the scoped diff before every pass",
     [r"recapture the scoped diff with step 3's command",
      r"never reuse an earlier pass's capture"]),
    ("capture-contains-folds", "folds must live where the scope reads (checked by state, not path presence)",
     [r"at every checkpoint \(before any converge recommendation or loop auto-continue\) and again before recapturing, check that the folds live where the scope reads",
      r"by state, not by whether a path appears in the diff",
      r"no folded file may be untracked or have any staged change",
      r"no folded file may have uncommitted changes and the local head must be the published pr head",
      r"a fold outside what the scope reads \(step 16's check, run here\)",
      r"hand back at the checkpoint, loop mode included",
      r"don't recommend converge on an approval that couldn't have seen them"]),
    ("capture-check-guardrail", "step 14 lists the capture-check halt as iterate-review-only",
     [r"folds missing from the capture \(iterate-review only - not a shared guardrail\)"]),
    ("disclosure-before-stall-card", "coverage disclosure comes right after the size note, before any card",
     [r"right after any size note and before any card, the stall card included"]),
    ("coverage-original-diff", "coverage is judged on the original diff (step 9)",
     [r"selection reads the original diff, before exclusions"]),
    ("followup-chosen-at-fold-time", "the follow-up form is chosen at fold time, only presented at the checkpoint",
     [r"an accepted risk with a follow-up is chosen at fold time in step 12",
      r"never first at the checkpoint"]),
    ("followup-confirmed-record-line", "a reference for a confirmed AR is a record line, not a card",
     [r"follow-up reference \(ar-<n>, confirmed\)",
      r"which is not a card: it has no chosen: slot and changes no state"]),
    ("followup-xs-s-only", "no deferral when the fix can't honestly be scoped XS/S",
     [r"can't honestly be scoped xs or s"]),

    # --- move 3: size note -------------------------------------------------
    ("size-count", "counts the summary's reviewed lines, captured shown alongside",
     [r"diff_lines\.reviewed", r"diff_lines\.original shown alongside"]),
    ("size-when", "first checkpoint whose own pass is over 3,000, no earlier note",
     [r"first checkpoint whose own pass reviewed more than 3,000 lines",
      r"at most once per review"]),
    ("size-first-line", "first line of the hand-back, before any card or question",
     [r"first line of the checkpoint hand-back, before any card or question",
      r"non-convergence stall card included"]),
    ("size-resume-reuse", "a note on the current open pass is reused, not rewritten",
     [r"is reused when the resumed checkpoint is rendered",
      r"unless that checkpoint was already answered: a resolved stall card's recorded chosen: is settled"]),
    ("size-resume-order", "on resume the note renders before any pending checkpoint card",
     [r"rendered before any \(pending\) checkpoint card is re-presented"]),
    ("size-fallback-after-cards", "the note carries only the split recommendation; the fallback comes after cards",
     [r"the note carries the split recommendation; the ordinary fallback is stated only in the final summary line, after the checkpoint's cards are answered"]),
    ("size-one-recommendation", "the size note is the checkpoint's one recommendation",
     [r"it is the checkpoint's one recommendation",
      r"recommendation: abort to split \(size note\); otherwise <the ordinary recommendation, in full>",
      r"never a fallback shorter than the ordinary recommendation it stands for"]),
    ("size-once-exempt", "--once leaves the note available and carries nothing forward",
     [r"--once pass \(no checkpoint\) leaves the note available and doesn't carry its count forward"]),
    ("size-no-new-card", "decided by the ordinary checkpoint choice",
     [r"decided by the ordinary checkpoint choice - no new card or option"]),
    ("size-split-intent", "split intent through either Abort path records the line; other Aborts don't",
     [r"split intent: phasing plan to start via /create-plan",
      r"the stall card's abort",
      r"an abort for any other reason records no such line",
      r"in the same log edit that records the abort choice",
      r"the line records intent only, never abort state",
      r"resets the split line: it deletes any split line in the open block and writes one again only if the new choice is abort to split",
      r"every other choice leaves no split line, and there is never a second one",
      r"after the stall card's abort, the card's recorded chosen: abort is settled \(step 12\), so resume completes the abort path without asking again"]),
    ("size-loop-halt", "the size note halts loop mode, iterate-review only",
     [r"size note \(iterate-review only - not a shared guardrail\)",
      r"loop auto-continue checks this first"]),

    # --- no new machinery ---------------------------------------------------
    ("still-six-cards", "no new card type: still six named human-judgment moments",
     [r"six named human-judgment moments"]),
    ("parity-scoped", "the parity statement scopes the loop-economy moves out",
     [r"loop mode \+ the shared guardrails",
      r"iterate-review-only and outside the parity contract"]),
]

# Rules that must hold INSIDE step 14 (the checkpoint), not merely somewhere
# in the file: placement is the point (pass-2 finding 7).
STEP14_RULES: list[tuple[str, str, list[str]]] = [
    ("size-checkpoint-step", "step 14 carries the size-note rule and its loop halt",
     [r"size note first, when due",
      r"size note \(iterate-review only - not a shared guardrail\) - this checkpoint carries the size note \(above\) → stop and hand back"]),
    ("coverage-first-in-checkpoint", "step 14's ordered rule checks coverage before Converge",
     [r"coverage first\. if the pass under decision did not run every lens normal selection picks",
      r"recommendation: <continue\|continue with normal selection\|converge>"]),
]

STEP14_START = r"14\. checkpoint - continue / converge / abort"
STEP14_END = r"15\. if --once was set"


def step14(norm: str) -> str:
    """The normalised text of step 14 alone, or '' if its bounds are missing."""
    m = re.search(STEP14_START + r"(.*?)" + STEP14_END, norm, re.S)
    return m.group(1) if m else ""


# Phrases that must NOT appear: new card counts or enforcement wording.
FORBIDDEN: list[tuple[str, str, list[str]]] = [
    ("no-seventh-card", "no seventh named human-judgment moment",
     [r"seven named human-judgment moments", r"seventh named human-judgment moment"]),
    ("no-skip-flag", "no lens-skip runner flag",
     [r"--skip-lenses"]),
]

# Companion files each worked example links to; a missing one fails.
FIXTURE_FILES: dict[str, list[str]] = {
    "07-follow-up-accepted-risk": ["pass-5.qa.response.json"],
}

FIXTURES: list[tuple[str, list[str]]] = [
    ("07-follow-up-accepted-risk",
     [r"what a wrong result looks like", r"accepted-risk \(ar-3, follow-up tbd\)",
      r"follow-up reference:", r"discuss"]),
    ("08-size-note",
     [r"what a wrong result looks like", r"size advisory:", r"split intent:"]),
]


def normalise(text: str) -> str:
    text = text.replace("*", "").replace("`", "")
    text = text.replace("—", "-").replace("–", "-").replace("≥", ">=")
    text = re.sub(r"\s+", " ", text)
    return text.lower()


def main() -> int:
    if not os.path.exists(SKILL):
        print(f"error: {SKILL} not found", file=sys.stderr)
        return 2
    with open(SKILL, encoding="utf-8") as fh:
        norm = normalise(fh.read())

    failed: list[str] = []
    width = max(len(r[0]) for r in RULES + STEP14_RULES + FORBIDDEN)
    print("loop economy (iterate-review only)")
    for rule_id, desc, pats in RULES:
        missing = [p for p in pats if not re.search(p, norm)]
        print(f"  {'OK     ' if not missing else 'MISSING'}  {rule_id:<{width}}  {desc}")
        for p in missing:
            print(f"           -> no match for {p!r}")
        if missing:
            failed.append(rule_id)

    print("\nstep 14 placement")
    s14 = step14(norm)
    if not s14:
        print("  MISSING  step 14 bounds not found")
        failed.append("step14-bounds")
    for rule_id, desc, pats in STEP14_RULES:
        missing = [p for p in pats if not re.search(p, s14)]
        print(f"  {'OK     ' if not missing else 'MISSING'}  {rule_id:<{width}}  {desc}")
        for p in missing:
            print(f"           -> not in step 14: {p!r}")
        if missing:
            failed.append(rule_id)

    print("\nforbidden phrases (must be absent)")
    for rule_id, desc, pats in FORBIDDEN:
        hits = [p for p in pats if re.search(p, norm)]
        print(f"  {'OK     ' if not hits else 'PRESENT'}  {rule_id:<{width}}  {desc}")
        for p in hits:
            print(f"           -> matched {p!r}")
        if hits:
            failed.append(rule_id)

    print("\nworked examples")
    for name, pats in FIXTURES:
        path = os.path.join(MERGE, name, "expected-merge.md")
        if not os.path.exists(path):
            print(f"  MISSING  {name}: {path} not found")
            failed.append(name)
            continue
        with open(path, encoding="utf-8") as fh:
            fx = normalise(fh.read())
        missing = [p for p in pats if not re.search(p, fx)]
        missing += [f"file {f}" for f in FIXTURE_FILES.get(name, [])
                    if not os.path.exists(os.path.join(MERGE, name, f))]
        print(f"  {'OK     ' if not missing else 'MISSING'}  {name}")
        for p in missing:
            print(f"           -> no match for {p!r}")
        if missing:
            failed.append(name)

    print()
    if failed:
        print(f"FAILED ({len(failed)}): {', '.join(failed)}")
        return 1
    print(f"all {len(RULES) + len(STEP14_RULES) + len(FORBIDDEN) + len(FIXTURES)} loop-economy checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
