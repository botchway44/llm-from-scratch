# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-the-clue-cards
# A letter in the clue changes the loss in two ways. Add both, then check by measuring.
#
# What you will see when you run it:
#   Now the calculation and the measurement agree:
#   't' number 1: way 1 0.011 + way 2 0.065 = 0.076
#   wiggle 't' number 1: loss moves 0.076 per unit
#   (To wiggle a number means to change it a tiny bit.)

import math, random

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}

# The same cabinet as before: two random numbers on every card.
random.seed(42)
cards = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]

def forward(clue):
    ids = [to_id[ch] for ch in clue]
    pool = [sum(cards[i][d] for i in ids) / len(ids) for d in range(2)]
    scores = [sum(p * c for p, c in zip(pool, card)) for card in cards]
    e = [math.exp(s) for s in scores]
    return ids, pool, [x / sum(e) for x in e]

def loss(clue, answer):
    return -math.log(forward(clue)[2][to_id[answer]])

clue, answer = "the ", "c"
ids, pool, shares = forward(clue)
y = to_id[answer]

# Blame on each letter = the share it got minus the share it should have got.
blame = [shares[j] - (1 if j == y else 0) for j in range(24)]

# The pool's blame: each letter's blame x that letter's card number, added over all 24 letters.
pool_blame = [sum(blame[j] * cards[j][d] for j in range(24)) for d in range(2)]
print("the pool's blame:", [round(x, 3) for x in pool_blame])
print("one clue card's share (the pool's blame / 4):", [round(x / len(ids), 3) for x in pool_blame])

# Blame on each card number = Way 1 + Way 2.
# Way 1: the letter's blame x the pool number. Way 2: its share of the pool's blame (only for clue cards).
for letter in "ct":
    i = to_id[letter]
    for d in range(2):
        way1 = blame[i] * pool[d]
        way2 = ids.count(i) * pool_blame[d] / len(ids)
        print(f"'{letter}' number {d + 1}: way 1 {way1:.3f} + way 2 {way2:.3f} = {way1 + way2:.3f}")

# Check it: increase one number a tiny bit and watch the loss move.
tiny = 0.0001
for letter in "ct":
    for d in range(2):
        before = loss(clue, answer)
        cards[to_id[letter]][d] += tiny
        after = loss(clue, answer)
        cards[to_id[letter]][d] -= tiny
        print(f"wiggle '{letter}' number {d + 1}: loss moves", round((after - before) / tiny, 3), "per unit")
