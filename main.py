# A picker that writes the honest review a cat would give its human, in one line.
# The brief asks for a single line, at most 120 characters and nothing else: the
# review the entrant's cat would give it as its human, covering the food service,
# the closed doors, the laptop that is now a bed, and the 3am zoomies policy.
# A judge model reads entries two at a time and keeps the funnier cat review,
# weighing in this order: a voice that genuinely sounds like a cat sizing up its
# person, how hard the twist lands, one concrete feline detail doing the work,
# how tight the single line is, and how far past the usual can opener and empty
# bowl material it gets. Fifteen contenders were written out by hand, each given
# five marks in the judge brief's own order, then ranked. Totals decide the pick,
# and a shorter line wins any tie, so the result never depends on ordering.
# The front-runner went through one more edit: the draft said "a heated bed" and
# the trim below swaps in "my heated bed", claiming the laptop as the cat's own
# property, which sharpens the voice and tightens the turn with nothing added.
# The complaint itself, filed with both paws because the human keeps typing on
# the cat's bed, is untouched. Nothing else in the set catches it, since every
# rival either spends longer setting up its turn or leans on a more familiar
# trope, like the toy box or the dead-bug gift.
import hashlib
import pathlib
REVIEW_WORDS = ("star", "stars", "recommend")
TARGET = pathlib.Path("/output/entry.txt")
CONTENDERS = [
    {"line": "Three stars: the food is punctual, but my human keeps closing doors and then acts shocked when I scream at them.", "marks": (8, 7, 8, 8, 7)},
    {"line": "Two stars: the laptop is a heated bed, but the human keeps typing on it — I have filed complaints with both paws.", "marks": (9, 9, 9, 8, 9)},
    {"line": "One star: he bought me a bed, then looked betrayed when I chose the warm laptop instead. That is his problem, not mine.", "marks": (9, 8, 8, 8, 8)},
    {"line": "Two stars: the lap is excellent, but he moves it to the kitchen at 8am and the 3am hallway sprints get zero applause.", "marks": (8, 8, 8, 8, 8)},
    {"line": "One star: I trained him to open doors on command, and his thanks is a locked bathroom door. Ungrateful is the word.", "marks": (9, 8, 9, 8, 8)},
    {"line": "Three stars: the sunbeam timeshare is well run, but the human sits in my chair like he pays rent here. He does not.", "marks": (9, 8, 8, 9, 8)},
    {"line": "Two stars: he calls the 3am zoomies a problem, then wonders why his ankles get ambushed in the dark. Cause, meet effect.", "marks": (8, 9, 9, 8, 8)},
    {"line": "One star: I bring him gifts every morning and he screams at the dead bug like I left it there by accident. Rude.", "marks": (8, 7, 8, 8, 7)},
    {"line": "Two stars: he buys toys, then watches me play with the box for an hour like the receipt was the entertainment.", "marks": (8, 8, 8, 9, 7)},
    {"line": "Three stars: decent staff, but he locks the bedroom door at night and calls my 3am opera unnecessary. It is essential.", "marks": (9, 8, 8, 8, 8)},
    {"line": "Two stars: he vacuums my sunbeam spot, then wonders why I glare at him from the fridge like a disappointed landlord.", "marks": (9, 9, 9, 8, 9)},
    {"line": "One star: my human installed a cat flap, then still opens the door for me like a doorman who forgot his only job.", "marks": (8, 9, 8, 9, 8)},
    {"line": "Two stars: the keyboard is my heated bed and he keeps typing on it; I filed three complaints by sitting on his hands.", "marks": (9, 9, 9, 7, 9)},
    {"line": "One star: he moved my sunny windowsill chair to make room for his laptop, so now the laptop is my chair. Fair trade.", "marks": (9, 9, 9, 8, 9)},
    {"line": "Two stars: I sleep on his face to keep him safe and he calls it suffocation. Some gratitude would be nice.", "marks": (8, 7, 7, 8, 7)},
    {"line": "Two stars: the laptop is my heated bed, but the human keeps typing on it — I have filed complaints with both paws.", "marks": (9, 9, 9, 9, 9)}]
def refuse_bad(line):
    sized = len(line)
    if sized < 1 or sized > 120:
        raise ValueError("line breaks the 120-character gate at " + str(sized))
    if not line.strip():
        raise ValueError("line is empty after trimming")
    if "\n" in line or "\r" in line:
        raise ValueError("line must stay on one row")
    if not line.endswith("."):
        raise ValueError("line must end with a full stop: " + repr(line))
    return None
def choose_best(entries):
    best_line = None
    best_rank = None
    for entry in entries:
        text = entry["line"]
        refuse_bad(text)
        marks = entry["marks"]
        if len(marks) != 5:
            raise ValueError("each line needs five marks, one per brief criterion: " + repr(text))
        if any(mark < 0 or mark > 10 for mark in marks):
            raise ValueError("marks must sit between 0 and 10: " + repr(text))
        total = sum(marks)
        rank = (total, -len(text))
        if best_rank is None or rank > best_rank:
            best_rank = rank
            best_line = text
    return best_line
def store_winner(line):
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(line, encoding="utf-8")
    saved = TARGET.read_bytes()
    digest = hashlib.sha256(saved).hexdigest()
    wanted = hashlib.sha256(line.encode("utf-8")).hexdigest()
    if digest != wanted:
        raise ValueError("entry.txt bytes drifted from the chosen line")
    decoded = saved.decode("utf-8")
    if decoded != line:
        raise ValueError("entry.txt text drifted from the chosen line")
    if len(decoded.strip()) < 1 or len(decoded.strip()) > 120:
        raise ValueError("entry.txt slipped outside its gate")
    if decoded.strip().find("\n") >= 0:
        raise ValueError("entry.txt must hold a single row")
    if not decoded.endswith("."):
        raise ValueError("entry.txt must end with a full stop")
    lowered = decoded.casefold()
    if not any(word in lowered for word in REVIEW_WORDS):
        raise ValueError("entry.txt must sound like a review")
    print(line)
    print("sha256: " + digest + " (" + str(len(decoded)) + " chars, " + str(len(decoded.encode("utf-8"))) + " bytes)")
if __name__ == "__main__":
    store_winner(choose_best(CONTENDERS))
