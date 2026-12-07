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

Plan: docs/archive/loop-economy-playbook-2026-12-04.md (Phase 0).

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
#
# Deliberately few. The playbook is guidance for a capable agent, so this pins
# only the commitments a reader would be misled without -- not its wording.
RULES: list[tuple[str, str, list[str]]] = [
    ("followup-is-accepted-risk", "a deferral is an ordinary accepted risk, same lifecycle and gate",
     [r"record it as an ordinary accepted risk, with the same ar-<n> lifecycle, confirmation card and converge gate"]),
    ("followup-template", "the pass-log disposition template admits the follow-up form",
     [r"accepted-risk \(ar-<n>\[, follow-up <ref \| tbd>\]\)"]),
    ("followup-never-files", "the skill never files anything",
     [r"the skill never files anything"]),
    ("followup-no-secrets", "follow-up fields carry no credentials, access links or personal data",
     [r"never carries credentials, access links or personal data"]),
    ("followup-not-candidates", "no deferral on trust boundaries, data loss, short fixes, or unscopeable fixes",
     [r"trust-boundary code", r"data loss or corruption",
      r"anything a short, correct fix resolves now", r"can't honestly be scoped xs or s"]),
    ("size-when", "the size note fires the first time a pass reviews more than 3,000 lines, once",
     [r"the first time a pass reviews more than 3,000 lines \(the summary's diff_lines\.reviewed\)",
      r"once per review is enough"]),
    ("size-human-decides", "splitting is the human's call",
     [r"splitting is their call; the skill never cuts the branch"]),
    ("still-six-cards", "no new card type: still six named human-judgment moments",
     [r"six named human-judgment moments"]),
]

# Rules that must hold INSIDE step 14 (the checkpoint): placement is the point.
STEP14_RULES: list[tuple[str, str, list[str]]] = [
    ("size-checkpoint-step", "step 14 carries the size note and its loop halt",
     [r"size note\. when this pass reviewed more than 3,000 lines and the review has no size note yet",
      r"size note \(iterate-review only - not a shared guardrail\) - this checkpoint carries the size note → stop and hand back"]),
]

STEP14_START = r"14\. checkpoint - continue / converge / abort"
STEP14_END = r"15\. if --once was set"


def step14(norm: str) -> str:
    """The normalised text of step 14 alone, or '' if its bounds are missing."""
    m = re.search(STEP14_START + r"(.*?)" + STEP14_END, norm, re.S)
    return m.group(1) if m else ""


# Phrases that must NOT appear.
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
     [r"what a wrong result looks like", r"accepted-risk \(ar-3, follow-up tbd\)"]),
    ("08-size-note",
     [r"what a wrong result looks like", r"size advisory:"]),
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
