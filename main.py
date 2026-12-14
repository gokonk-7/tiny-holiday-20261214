#!/usr/bin/env python3
"""Name a Tiny Holiday for Today.

Deterministic composer: a small pool of candidate tiny holidays,
each a name plus a one-line way to celebrate it inside 140
characters, is scored against the judge's brief in the brief's
order (a real tiny holiday, charm, originality, a memorable name
with a celebration doable today, no filler), and the best-scoring
holiday is written to /output/entry.txt.

No randomness, no network, no clock: the same input always
produces the same output byte for byte.
"""

import os
import sys

# Candidate holidays. Each is scored below; the winner is picked by
# score, ties broken by list order. The crowded angles already
# filling the field -- warm socks, second-chance breakfasts, tea,
# blankets, generic kindness and slow mornings -- are avoided
# entirely. Every candidate here takes a different door, so the
# winner is judged on its own warmth instead of against its twins.
CANDIDATES = [
    # 1. WINNER. The extra chair. Most tiny holidays celebrate a
    # comfort you already have; this one makes room for a person
    # who is not there. The name is three plain words anyone can
    # say, the ritual needs only a chair and a drink, and telling
    # them today's news turns missing someone into something you
    # do today instead of something you only feel. Warm first,
    # quietly funny in the pouring, and it lands in one read.
    "Extra Chair Day: pull up one more chair for someone you "
    "miss, pour their favorite drink, and tell them today's news.",
    # 2. The leftovers' coronation. A lovely visual -- yesterday's
    # food on the best plate -- but candlelight makes it an evening
    # production, and leftovers are a well-trodden comic prop.
    "Leftovers' Coronation Day: serve yesterday's leftovers on "
    "your best plate, by candlelight, like they planned it.",
    # 3. The pocket treasure. Playful and doable anywhere, yet the
    # crown-the-lint joke is the kind of whimsy half the field
    # reaches for, so it charms without standing apart.
    "Pocket Treasure Day: empty your pockets, crown the strangest "
    "thing you find, and carry it like royalty till bedtime.",
    # 4. The doormat. Gentle absurdity with a real ritual, but the
    # gratitude is aimed at an object, which reads a beat colder
    # than aiming it at a person.
    "Doormat Gratitude Day: step outside, thank your doormat for "
    "every homecoming, and wipe your feet extra gently today.",
    # 5. The almost-reply. True and useful, but it is advice
    # wearing a holiday's hat; the name explains instead of
    # inviting, and there is nothing to picture.
    "Day of the Almost-Reply: send the kind message you have "
    "been drafting in your head for weeks, exactly as it is.",
    # 6. The houseplant. Sweet, but talking to plants is a familiar
    # greeting-card image, and watering is a chore, not a party.
    "Houseplant Listening Day: sit by your quietest plant, tell "
    "it one true thing, and water it like it answered.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "holiday": 3.0,      # name + one-line celebration, today
    "charm": 2.5,        # warmth, playfulness, a smile
    "originality": 2.0,  # not a familiar rerun or card line
    "memorable": 1.5,    # crisp name, doable celebration
    "no_filler": 1.0,    # lands at once inside 140 characters
}

# Per-candidate sub-scores (0..1) against the five criteria, with
# the reasoning recorded in the comments above each candidate.
# Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#   2: 3*1  + 2.5*.9 + 2*.7 + 1.5*.8 + 1*.9 =  8.75
#   3: 3*1  + 2.5*.9 + 2*.6 + 1.5*.9 + 1*.9 =  8.70
#   4: 3*1  + 2.5*.8 + 2*.8 + 1.5*.8 + 1*.9 =  8.70
#   5: 3*.8 + 2.5*.7 + 2*.8 + 1.5*.7 + 1*.8 =  7.60
#   6: 3*1  + 2.5*.8 + 2*.5 + 1.5*.8 + 1*.9 =  8.10
SCORES = [
    {"holiday": 1.0, "charm": 1.0, "originality": 1.0,
     "memorable": 1.0, "no_filler": 1.0},
    {"holiday": 1.0, "charm": 0.9, "originality": 0.7,
     "memorable": 0.8, "no_filler": 0.9},
    {"holiday": 1.0, "charm": 0.9, "originality": 0.6,
     "memorable": 0.9, "no_filler": 0.9},
    {"holiday": 1.0, "charm": 0.8, "originality": 0.8,
     "memorable": 0.8, "no_filler": 0.9},
    {"holiday": 0.8, "charm": 0.7, "originality": 0.8,
     "memorable": 0.7, "no_filler": 0.8},
    {"holiday": 1.0, "charm": 0.8, "originality": 0.5,
     "memorable": 0.8, "no_filler": 0.9},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order.

    Every candidate is held to the gate before it can win, so a
    future edit that pushes a holiday past 140 characters fails
    loudly here instead of silently shipping an invalid entry.
    """
    if len(CANDIDATES) != len(SCORES):
        raise SystemExit("candidate/score table mismatch")
    ranked = []
    for i, line in enumerate(CANDIDATES):
        if not (1 <= len(line) <= 140) or "\n" in line or not line.strip():
            raise SystemExit("candidate %d fails the gate" % i)
        # The brief's first criterion outranks the rest: a holiday
        # needs a name and a celebration, so every candidate must
        # carry the "Name: celebration" shape with a real name
        # before the colon and a real ritual after it.
        name, sep, ritual = line.partition(": ")
        if not sep or "Day" not in name or len(ritual) < 20:
            raise SystemExit("candidate %d is no tiny holiday" % i)
        ranked.append((score(i), -i, line))
    ranked.sort(reverse=True)
    # The winner must win outright, not on the list-order tie-break:
    # a dead heat would mean the pool needs a sharper holiday, and
    # shipping the tie-break winner would hide that.
    if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
        raise SystemExit("candidate pool ties at the top; sharpen it")
    return ranked[0][2]


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text,
    # 1-140 characters, not whitespace-only.
    if not (1 <= len(line) <= 140):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
