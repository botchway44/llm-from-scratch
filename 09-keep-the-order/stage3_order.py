# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-keep-the-order
# Does the order of the four letters matter? We average the clue cards, then we join them in order.
#
# What you will see when you run it (about one minute):
#   average, 8 numbers:  57 right out of 100
#   joined,  8 numbers:  88 right out of 100
#   The catch: the machine is tested on the same text it learned from.

import math, random
from collections import Counter
from pathlib import Path

# Find the data folder no matter where you run the script from.
DATA = Path(__file__).resolve().parents[1] / "data"

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}

# Our file: 409 letters, cut into 405 questions (4 letters in, the next letter is the answer).
text = open(DATA / "data.txt").read()
total = len(text) - 4

# Questions with the same clue are worked out once. This only saves time.
def group(key):
    groups = {}
    for i in range(total):
        ids = key([to_id[ch] for ch in text[i:i + 4]])
        groups.setdefault(ids, Counter())[to_id[text[i + 4]]] += 1
    return list(groups.items())

def letter_name(i):
    return {" ": "space", "\n": "new line"}.get(alphabet[i], alphabet[i])

def train(size, order, rounds=400, step=1.5):
    """Two cards for every letter. order=False: average the clue cards. order=True: join them."""
    groups = group(tuple) if order else group(lambda ids: tuple(sorted(ids)))
    width = 4 * size if order else size        # how many numbers the pool has
    random.seed(42)
    clue_cards = [[random.uniform(-1, 1) for _ in range(size)] for _ in alphabet]
    answer_cards = [[random.uniform(-1, 1) for _ in range(width)] for _ in alphabet]

    def make_pool(ids):
        if order:                              # join: card 1, then card 2, then card 3, then card 4
            return [x for i in ids for x in clue_cards[i]]
        return [sum(clue_cards[i][d] for i in ids) / 4 for d in range(size)]   # average

    def guess(pool):
        e = [math.exp(sum(map(float.__mul__, card, pool))) for card in answer_cards]
        return [x / sum(e) for x in e]

    for r in range(rounds + 1):
        loss, right = 0.0, 0
        clue_blame = [[0.0] * size for _ in alphabet]
        answer_blame = [[0.0] * width for _ in alphabet]
        for ids, answers in groups:
            n = sum(answers.values())
            pool = make_pool(ids)
            shares = guess(pool)
            for a, count in answers.items():
                loss -= count * math.log(shares[a])
            right += answers[shares.index(max(shares))]
            blame = [shares[j] * n - answers[j] for j in range(24)]
            pool_blame = [sum(map(float.__mul__, blame, column)) for column in zip(*answer_cards)]
            for j, b in enumerate(blame):      # Way 1: the answer cards
                answer_blame[j] = [x + b * y for x, y in zip(answer_blame[j], pool)]
            for position, i in enumerate(ids): # Way 2: the clue cards
                if order:                      # this card filled its own places in the pool
                    mine = pool_blame[position * size:(position + 1) * size]
                else:                          # the card was one quarter of the average
                    mine = [b / 4 for b in pool_blame]
                clue_blame[i] = [x + y for x, y in zip(clue_blame[i], mine)]
        if r == rounds:
            break
        for i in range(24):
            clue_cards[i] = [x - step * g / total for x, g in zip(clue_cards[i], clue_blame[i])]
            answer_cards[i] = [x - step * g / total for x, g in zip(answer_cards[i], answer_blame[i])]

    def show(clue):
        shares = guess(make_pool([to_id[ch] for ch in clue]))
        top = sorted(range(24), key=lambda j: -shares[j])[:4]
        print("     after '%s':" % clue.replace(" ", "␣"),
              ", ".join("%s %.1f%%" % (letter_name(j), 100 * shares[j]) for j in top))

    return loss / total, 100 * right / total, show

for size, order, label in ((8, False, "average, 8 numbers"),
                           (32, False, "average, 32 numbers"),
                           (2, True, "joined,  2 numbers"),
                           (8, True, "joined,  8 numbers")):
    loss, right, show = train(size, order)
    print("%-21s loss %.3f, right %.0f%%" % (label + ":", loss, right))
    show("the ")
    show(" the")

table = {}
for i in range(total):
    table.setdefault(text[i:i + 4], Counter())[text[i + 4]] += 1
print("counting table, in order: right %.0f%%" % (100 * sum(max(row.values()) for row in table.values()) / total))

# Why the smaller step? With step 2 the joined machine jumps back and forth.
print()
print("joined, 8 numbers, step 2:")
for rounds in (399, 400):
    print("  after %d rounds:" % rounds)
    train(8, True, rounds=rounds, step=2.0)[2]("the ")

# The method of Stage 0: count which letter follows the one letter before.
table = {}
for i in range(total):
    table.setdefault(text[i + 3], Counter())[text[i + 4]] += 1
loss = -sum(n * math.log(n / sum(row.values())) for row in table.values() for n in row.values()) / total
print()
print("Stage 0, one letter back: loss %.3f, right %.0f%%" % (loss, 100 * sum(max(row.values()) for row in table.values()) / total))
