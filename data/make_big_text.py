# This made data/big.txt. Run it only if you want to make that file again.
import random
from pathlib import Path

# A bigger file, about 20,000 letters. We make it ourselves, from the same words and letters.
def make_big_text(size=20000):
    r = random.Random(1)
    who = ["the cat", "the dog", "a cat", "a dog", "the little cat", "the little dog",
           "the big dog", "the small cat", "the happy cat", "the old dog"]
    thing = ["the ball", "the red ball", "the mat", "the soft mat", "the hat", "the old hat",
             "the cup", "the pot", "a ball", "a hat"]
    place = ["on the mat", "by the door", "in the sun", "on the bed", "under the bed",
             "in the garden", "by the fire", "near the pond"]
    did = ["sat", "slept", "played", "stayed", "rested", "waited"]
    act = ["found", "saw", "wanted", "carried", "pushed", "dropped", "chased"]

    def sentence():
        k = r.randrange(6)
        if k == 0: return f"{r.choice(who)} {r.choice(did)} {r.choice(place)}."
        if k == 1: return f"{r.choice(who)} {r.choice(act)} {r.choice(thing)}."
        if k == 2: return f"{r.choice(who)} {r.choice(['ran', 'came', 'went'])} to {r.choice(who)}."
        if k == 3: return f"{r.choice(who)} and {r.choice(who)} are friends."
        if k == 4: return f"{r.choice(thing)} is {r.choice(['red', 'soft', 'old', 'small', 'big', 'round', 'new', 'warm'])}."
        return f"{r.choice(who)} gave {r.choice(thing)} to {r.choice(who)}."

    lines, line = [], ""
    while sum(map(len, lines)) + len(lines) < size:
        for word in sentence().split():
            if len(line) + len(word) + 1 > 62:
                lines.append(line)
                line = word
            else:
                line = (line + " " + word).strip()
    return "\n".join(lines) + "\n"

open(Path(__file__).resolve().parent / "big.txt", "w").write(make_big_text())
