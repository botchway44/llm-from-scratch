# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-a-tiny-neural-net
# Stage 2: a tiny neural net. A cabinet of number cards, one card per letter.
#
# What you will see when you run it:
#   Every letter gets a card of random numbers, so the guesses are bad.
#   With 2 numbers on each card:   'the␣' -> 'l'     (␣ means a space)

import math
import random
from pathlib import Path

# Find data/data.txt no matter where you run the script from.
DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "data.txt"

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}
id_to = {i: ch for ch, i in to_id.items()}

# Every 4-letter clue that appears in our file.
data = open(DATA_FILE).read()
clues = sorted({data[i:i + 4] for i in range(len(data) - 4)})

# The cabinet: one card per letter, `size` random numbers on each card.
# The seed freezes the "random" numbers, so everyone gets the same cards.
def make_cards(size):
    random.seed(42)
    return [[random.uniform(-1, 1) for _ in range(size)] for _ in alphabet]

# The three moves: clue in, percentages for every letter out.
def predict(cards, clue):
    size = len(cards[0])
    ids = [to_id[ch] for ch in clue]

    # Move 1: average the clue's cards into one card (the pool).
    pool = [sum(cards[i][d] for i in ids) / len(ids) for d in range(size)]

    # Move 2: score every letter. Multiply the pool by its card, number by number, then add up.
    scores = [sum(p * c for p, c in zip(pool, card)) for card in cards]

    # Move 3: softmax. Turn the scores into percentages that add up to 100.
    e = [math.exp(s) for s in scores]
    return [x / sum(e) for x in e]

def guess(cards, clue):
    probs = predict(cards, clue)
    return id_to[probs.index(max(probs))]

for size in (1, 2):
    cards = make_cards(size)
    different = {guess(cards, clue) for clue in clues}
    print(f"{size} number(s) per card: {len(different)} different guesses over {len(clues)} clues")
    for clue in ("the ", "cat ", "dog ", "mat."):
        print(f"  {clue.replace(' ', '␣')!r} -> {guess(cards, clue).replace(' ', '␣')!r}")
