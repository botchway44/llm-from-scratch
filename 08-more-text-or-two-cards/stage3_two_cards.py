# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-more-text-or-two-cards
# Three things that might help the machine: more text, bigger cards, or a second card for every letter.
#
# What you will see when you run it (about one minute):
#   small file, one card, 2 numbers each:  21 right out of 100
#   small file, two cards, 8 numbers each: 57 right out of 100
#   The catch: the machine is tested on the same text it learned from.

import math, random
from collections import Counter
from pathlib import Path

# Find the data folder no matter where you run the script from.
DATA = Path(__file__).resolve().parents[1] / "data"

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}

# Our file: 409 letters.
small_text = open(DATA / "data.txt").read()

# A bigger file, about 20,000 letters, made from the same words and letters.
big_text = open(DATA / "big.txt").read()


def letter_name(i):
    return {" ": "space", "\n": "new line"}.get(alphabet[i], alphabet[i])

def questions_from(text):
    # The order of the clue does not change the pool, so clues with the same letters
    # can be worked out once. This only saves time.
    groups = {}
    for i in range(len(text) - 4):
        ids = tuple(sorted(to_id[ch] for ch in text[i:i + 4]))
        groups.setdefault(ids, Counter())[to_id[text[i + 4]]] += 1
    return list(groups.items())

def train(text, size, two_cards, show=None, rounds=400, step=1.5):
    """Train one machine. Return its average loss and the percent of right guesses."""
    groups = questions_from(text)
    total = len(text) - 4
    random.seed(42)
    clue_cards = [[random.uniform(-1, 1) for _ in range(size)] for _ in alphabet]
    if two_cards:
        answer_cards = [[random.uniform(-1, 1) for _ in range(size)] for _ in alphabet]
    else:
        answer_cards = clue_cards          # one card does both jobs

    for r in range(rounds + 1):
        loss, right = 0.0, 0
        clue_blame = [[0.0] * size for _ in alphabet]
        answer_blame = [[0.0] * size for _ in alphabet] if two_cards else clue_blame
        for ids, answers in groups:
            n = sum(answers.values())      # how many questions have these clue letters
            pool = [(clue_cards[ids[0]][d] + clue_cards[ids[1]][d] + clue_cards[ids[2]][d] + clue_cards[ids[3]][d]) / 4 for d in range(size)]
            scores = [sum(map(float.__mul__, card, pool)) for card in answer_cards]
            e = [math.exp(s) for s in scores]
            shares = [x / sum(e) for x in e]
            for a, count in answers.items():
                loss -= count * math.log(shares[a])
            right += answers[shares.index(max(shares))]
            blame = [shares[j] * n - answers[j] for j in range(24)]
            pool_blame = [sum(map(float.__mul__, blame, column)) for column in zip(*answer_cards)]
            for j, b in enumerate(blame):  # Way 1: the card of the letter as an answer
                answer_blame[j] = [x + b * y for x, y in zip(answer_blame[j], pool)]
            for i in ids:                  # Way 2: the cards of the clue letters
                clue_blame[i] = [x + y / 4 for x, y in zip(clue_blame[i], pool_blame)]
        if r == rounds:
            if show:                      # what does it guess after this clue?
                pool = [sum(clue_cards[to_id[ch]][d] for ch in show) / 4 for d in range(size)]
                e = [math.exp(sum(map(float.__mul__, card, pool))) for card in answer_cards]
                top = sorted(range(24), key=lambda j: -e[j])[:4]
                print("   after '%s':" % show.replace(" ", "␣"),
                      ", ".join("%s %.1f%%" % (letter_name(j), 100 * e[j] / sum(e)) for j in top))
            return loss / total, 100 * right / total
        for i in range(24):
            for d in range(size):
                clue_cards[i][d] -= step * clue_blame[i][d] / total
                if two_cards:
                    answer_cards[i][d] -= step * answer_blame[i][d] / total

def counting(text, key):
    """A table that counts which letter came next, for each value of key(clue). Loss and percent right."""
    table = {}
    for i in range(len(text) - 4):
        table.setdefault(key(text[i:i + 4]), Counter())[text[i + 4]] += 1
    total = len(text) - 4
    loss = -sum(n * math.log(n / sum(row.values())) for row in table.values() for n in row.values()) / total
    return loss, 100 * sum(max(row.values()) for row in table.values()) / total

for name, text in (("small file", small_text), ("big file", big_text)):
    print(f"--- {name}: {len(text)} letters ---")
    print("counting letters only:     loss %.3f, right %.0f%%" % counting(text, lambda clue: ""))
    for size, two, label in ((2, False, "one card,  2 numbers"),
                             (8, False, "one card,  8 numbers"),
                             (16, False, "one card, 16 numbers"),
                             (2, True, "two cards, 2 numbers"),
                             (8, True, "two cards, 8 numbers")):
        print("%-26s loss %.3f, right %.0f%%" % ((label + ":",) + train(text, size, two)), flush=True)
    print("counting table, no order:  loss %.3f, right %.0f%%" % counting(text, lambda clue: "".join(sorted(clue))))
    print()
# The same four letters, in different orders (small file).
print("--- the letters of 'the␣' ---")
print("one card, 8 numbers:")
train(small_text, 8, False, show="the ")
print("two cards, 8 numbers:")
train(small_text, 8, True, show="the ")
for clue in ("the ", " the"):
    after = Counter(small_text[i + 4] for i in range(len(small_text) - 4) if small_text[i:i + 4] == clue)
    print("in the file, after '%s':" % clue.replace(" ", "␣"),
          ", ".join("%s %d" % (letter_name(to_id[ch]), n) for ch, n in after.most_common(4)))

# Other step sizes, with two cards of 8 numbers (small file).
print()
print("--- step sizes ---")
for step in (0.001, 0.5, 1.5, 2, 20):
    try:
        print("step %s:" % step, "right %.0f%%" % train(small_text, 8, True, step=step)[1])
    except OverflowError:
        print("step %s:" % step, "the numbers grew too large")
