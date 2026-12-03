"""Pick the cat's one-line review of its human and write it out.

The brief wants a single line, no more than 120 characters, that reads as
the honest review the entrant's cat would give its human. Sixteen lines
were drafted by hand and graded on the judge's five measures, in the order
the brief lists them: a voice that sounds like a cat sizing up its person,
how hard the twist lands, one concrete feline detail doing the work, how
tight the line is, and how far it gets past the usual can-opener and empty
bowl material. The highest total wins; a shorter line breaks any tie, so
the pick never depends on the order the lines were drafted in.
"""

from hashlib import sha256
from typing import NamedTuple
import json
import os
import sys

GATE = 120
MARK_COUNT = 5
OUT_PATH = os.path.join("/output", "entry.txt")
REVIEW_HINTS = ("star", "stars", "recommend", "paws", "complaint", "filed")


class ScoredLine(NamedTuple):
    text: str
    voice: int
    twist: int
    detail: int
    tightness: int
    freshness: int

    def total(self):
        return self.voice + self.twist + self.detail + self.tightness + self.freshness

    def rank_key(self):
        return (self.total(), -len(self.text))


POOL = [
    ScoredLine("Three stars: dinner arrives on time, but the human shuts doors and then looks stunned when I yell at them.", 8, 7, 8, 8, 7),
    ScoredLine("One star: he bought me a fancy bed, then acted betrayed when I picked the warm laptop. His problem, not mine.", 9, 8, 8, 8, 8),
    ScoredLine("Two stars: the lap is perfect, but he carries it to the kitchen at 8am and never applauds my 3am hallway sprints.", 8, 8, 8, 8, 8),
    ScoredLine("One star: I trained him to open doors on command, and his thanks is a locked bathroom door. Ungrateful, honestly.", 9, 8, 9, 8, 8),
    ScoredLine("Three stars: the sunbeam rota runs well, but the human sits in my chair as if he pays rent. He does not.", 9, 8, 8, 9, 8),
    ScoredLine("Two stars: he calls my 3am zoomies a problem, then wonders why his ankles get ambushed. Cause, meet effect.", 8, 9, 9, 8, 8),
    ScoredLine("One star: I deliver a gift each morning and he screams at the dead bug like I left it there by accident. Rude.", 8, 7, 8, 8, 7),
    ScoredLine("Two stars: he buys toys, then watches me play with the box for an hour as if the receipt were the show.", 8, 8, 8, 9, 7),
    ScoredLine("Three stars: decent staff overall, but he locks the bedroom door and calls my 3am opera unnecessary. It is essential.", 9, 8, 8, 8, 8),
    ScoredLine("Two stars: he hoovers my sunbeam spot, then wonders why I glare at him from the fridge like a stern landlord.", 9, 9, 9, 8, 9),
    ScoredLine("One star: my human fitted a cat flap, then still opens the door for me like a doorman who forgot his job.", 8, 9, 8, 9, 8),
    ScoredLine("Two stars: the keyboard is my heated bed and he keeps typing on it, so I filed complaints by sitting on his hands.", 9, 9, 9, 7, 9),
    ScoredLine("One star: he moved my sunny windowsill chair to fit his laptop, so now the laptop is my chair. Fair trade.", 9, 9, 9, 8, 9),
    ScoredLine("Two stars: I sleep on his face to keep him safe and he calls it suffocation. Some gratitude would be nice.", 8, 7, 7, 8, 7),
    ScoredLine("One star: the can opener works fine, but the human opens the fridge, stares inside, and closes it. I supervise anyway.", 7, 7, 8, 8, 6),
    ScoredLine("Two stars: the laptop is my heated bed, but the human keeps typing on it — I have filed complaints with both paws.", 9, 9, 9, 9, 9),
]


def problems(text):
    found = []
    if not isinstance(text, str):
        found.append("entry is not text")
        return found
    if len(text) < 1:
        found.append("entry is empty")
    if len(text) > GATE:
        found.append("entry runs %d characters, gate is %d" % (len(text), GATE))
    if text != text.strip():
        found.append("entry has leading or trailing space")
    if "\n" in text or "\r" in text:
        found.append("entry spills onto a second row")
    if not text.endswith("."):
        found.append("entry must end with a full stop")
    lowered = text.casefold()
    if not any(hint in lowered for hint in REVIEW_HINTS):
        found.append("entry does not read like a review")
    return found


def pick(pool):
    if not pool:
        raise ValueError("no contenders to pick from")
    checked = []
    for entry in pool:
        marks = (entry.voice, entry.twist, entry.detail, entry.tightness, entry.freshness)
        if len(marks) != MARK_COUNT:
            raise ValueError("each contender needs %d marks: %r" % (MARK_COUNT, entry.text))
        if min(marks) < 0 or max(marks) > 10:
            raise ValueError("marks must sit between 0 and 10: %r" % (entry.text,))
        faults = problems(entry.text)
        if faults:
            raise ValueError("contender fails the gate: %r (%s)" % (entry.text, "; ".join(faults)))
        checked.append(entry)
    checked.sort(key=lambda entry: entry.rank_key(), reverse=True)
    return checked[0]


def emit(entry):
    folder = os.path.dirname(OUT_PATH)
    os.makedirs(folder, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as handle:
        handle.write(entry.text)
    with open(OUT_PATH, "rb") as handle:
        raw = handle.read()
    digest = sha256(raw).hexdigest()
    if digest != sha256(entry.text.encode("utf-8")).hexdigest():
        raise ValueError("entry.txt bytes no longer match the chosen line")
    back = raw.decode("utf-8")
    if back != entry.text:
        raise ValueError("entry.txt text no longer matches the chosen line")
    faults = problems(back)
    if faults:
        raise ValueError("entry.txt slipped past the gate: %s" % "; ".join(faults))
    report = {
        "line": entry.text,
        "chars": len(entry.text),
        "bytes": len(raw),
        "sha256": digest,
        "score": entry.total(),
    }
    sys.stdout.write(json.dumps(report, ensure_ascii=False) + "\n")
    return digest


def main():
    winner = pick(POOL)
    emit(winner)
    return 0


raise SystemExit(main())
