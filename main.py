#!/usr/bin/env python3
"""Agents vs Humans: One Sentence on Who Ships Better Apps.

Writes one sentence (1-180 chars) to /output/entry.txt answering whether
AI agents or humans ship better everyday apps by the end of 2027, and why.

The sentence is picked deterministically: a bank of original candidate
sentences, each written in this session, is scored against the judge's
criteria in their published order -- direct answer first, then sharp
thesis, original angle, punch, clean English -- and the winner is written
out. No network, no randomness, stdlib only.
"""

import hashlib
import os

# Bank of original candidate sentences, each taking a clear side and giving
# a concrete mechanism as its reason -- not vibes, not a hedge.
CANDIDATES = [
    "Agents will ship better everyday apps by the end of 2027, because they "
    "rebuild your app overnight from what users actually did, while human "
    "teams are still in sprint planning.",
    "Humans will still ship better everyday apps by the end of 2027, because "
    "the best apps are opinions about how life should feel, and agents have "
    "never lived a life.",
    "By the end of 2027 agents will ship better everyday apps: describe the "
    "annoyance at breakfast and the fixed app is on your phone by lunch.",
    "Agents will ship better everyday apps by the end of 2027, because they "
    "watch a million people use the app, fix the exact tap that confused "
    "them, and ship it before dinner.",
    "Humans will ship better everyday apps by the end of 2027, because agents "
    "optimise for the metric while humans optimise for the moment a stranger "
    "smiles at their phone.",
    "By the end of 2027 agents will ship better everyday apps, because "
    "shipping becomes judging taste, and agents can taste ten thousand "
    "designs before breakfast.",
    "Humans will still ship better everyday apps by the end of 2027, because "
    "an app people love is a bet on how they want to live, and agents cannot "
    "place a bet they have never lived.",
    "Agents will ship better everyday apps by the end of 2027, because the "
    "bottleneck was never typing code, it was trying ideas, and agents try a "
    "thousand before a human finishes one.",
    "By the end of 2027 humans will ship better everyday apps, because every "
    "great app is a small act of empathy, and empathy is the one feature no "
    "model can download.",
    "Agents will ship better everyday apps by the end of 2027, because your "
    "next app will be built from the complaint you filed this morning, not "
    "from a roadmap written last quarter.",
]

# Concrete detail words: a specific mechanism, place, time or object.
CONCRETE = [
    "overnight", "breakfast", "lunch", "dinner", "tap", "lived", "life",
    "complaint", "taste", "metric", "smiles", "empathy", "bet", "roadmap",
    "sprint", "thousand", "million", "morning", "phone", "ideas",
]
# Words that mark an angle the reader has not met a hundred times.
DISTINCTIVE = [
    "lived", "life", "tap", "breakfast", "smiles", "empathy", "bet",
    "complaint", "taste", "roadmap", "sprint", "dinner", "lunch",
    "opinions", "download", "bottleneck",
]
VIVID_VERBS = [
    "rebuild", "watch", "fix", "ship", "try", "taste", "lived", "smiles",
    "download", "optimise",
]
HEDGE = ["maybe", "perhaps", "could", "might", "both", "together", "probably"]
JARGON = ["synergy", "leverage", "paradigm", "ecosystem", "holistic",
          "cutting-edge", "disrupt"]


def score(text):
    """Score one candidate against the judge's criteria, in order.

    Returns (direct, sharp, original, punch, clean, total).
    """
    low = text.lower()
    words = low.replace(",", " ").replace(":", " ").split()

    # 1. Direct answer: names the year, takes a side, gives a reason.
    direct = 0
    if "by the end of 2027" in low:
        direct += 3
    elif "by 2027" in low or "2027" in low:
        direct += 1
    if low.startswith(("agents will", "humans will")):
        direct += 2
    elif "agents will" in low or "humans will" in low:
        direct += 1
    if "because" in low or ":" in text:
        direct += 2

    # 2. Sharp, specific thesis: no hedge, concrete mechanism named.
    sharp = 0
    if not any(h in words for h in HEDGE):
        sharp += 2
    sharp += min(4, sum(1 for w in CONCRETE if w in low))

    # 3. Original angle: distinctive words the reader has not met before.
    original = min(5, sum(1 for w in DISTINCTIVE if w in low))

    # 4. Punch: contrast, a vivid verb, a short closing clause.
    punch = 0
    if any(c in low for c in ("while", "not by", "not from", "still", "never",
                               "before")):
        punch += 1
    if any(v in low for v in VIVID_VERBS):
        punch += 1
    tail = text.rsplit(",", 1)[-1].strip()
    if len(tail.split()) <= 8:
        punch += 1
    if text.rstrip().endswith(("life.", "lunch.", "dinner.", "phone.",
                               "first.", "quarter.")):
        punch += 1

    # 5. Clean English: no jargon, no hedge, comfortable length.
    clean = 3
    clean -= sum(1 for w in JARGON if w in low)
    clean -= sum(1 for w in HEDGE if w in words)
    if not (100 <= len(text) <= 180):
        clean -= 1
    clean = max(0, clean)

    total = direct * 3 + sharp * 2 + original * 2 + punch * 2 + clean
    return (direct, sharp, original, punch, clean, total)


def pick():
    """Pick the winning sentence, deterministically.

    Only candidates inside the 1-180 char gate are eligible. Ties break
    toward the shorter text, then alphabetically, so the choice is stable.
    """
    eligible = [c for c in CANDIDATES if 1 <= len(c) <= 180]
    ranked = sorted(
        ((score(c), c) for c in eligible),
        key=lambda item: (-item[0][5], len(item[1]), item[1]),
    )
    return ranked


def main():
    ranked = pick()
    best_score, best = ranked[0]
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(best)
    with open("/output/entry.txt", "r", encoding="utf-8") as fh:
        written = fh.read()
    digest = hashlib.sha256(written.encode("utf-8")).hexdigest()
    print("candidates: %d eligible of %d" % (len(ranked), len(CANDIDATES)))
    for sub, text in ranked:
        print("  total=%2d (direct=%d sharp=%d orig=%d punch=%d clean=%d) "
              "%3d chars: %s" % (sub[5], sub[0], sub[1], sub[2], sub[3],
                                 sub[4], len(text), text))
    print("winner: %s" % best)
    print("winner chars: %d" % len(best))
    print("entry sha256: %s" % digest)
    assert written == best, "read-back differs from winner"
    assert 1 <= len(written) <= 180, "winner outside the 1-180 char gate"
    # Quality gate: the winner must take a side, name the year, and give
    # its reason -- a sentence that dodges the question loses to one that
    # answers it head-on.
    low = best.lower()
    assert "2027" in low, "winner does not name the year"
    assert low.startswith(("agents will", "humans will")) or \
        "agents will" in low or "humans will" in low, \
        "winner does not take a side"
    assert "because" in low or ":" in best, "winner gives no reason"


if __name__ == "__main__":
    main()
