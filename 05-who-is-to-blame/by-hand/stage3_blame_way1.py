# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-who-is-to-blame
# Work out the blame of a card number: how fast the loss changes when we change the number.
# For 'c' and 'l' the result agrees with the measured change. For 't' it does not.
# The next article (the clue cards count twice) finds the missing part.
#
# What you will see when you run it:
#   'c' number 1: Way 1 says -0.257  but the loss really moves -0.257
#   't' number 1: Way 1 says 0.011  but the loss really moves 0.076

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
    return ids, pool, scores, [x / sum(e) for x in e]

def loss(clue, answer):
    return -math.log(forward(clue)[3][to_id[answer]])

clue, answer = "the ", "c"
ids, pool, scores, shares = forward(clue)
y = to_id[answer]
blame = [shares[j] - (1 if j == y else 0) for j in range(24)]
print("blame on 'c':", round(blame[y], 3), "  blame on 't':", round(blame[to_id['t']], 3))
print("score of 'c':", round(scores[y], 3))

# What a blame number means: add a small change to the score of 'c', and watch the loss.
tiny = 0.0001
before = loss(clue, answer)
scores_up = scores[:]
scores_up[y] += tiny
e = [math.exp(s) for s in scores_up]
after = -math.log(e[y] / sum(e))
print("add a tiny change to the score of 'c': loss moves", round((after - before) / tiny, 3), "per unit")

# Way 1: the card as a candidate answer = blame on the letter x the pool number.
def wiggle(letter, d):
    i = to_id[letter]
    b = loss(clue, answer)
    cards[i][d] += tiny
    a = loss(clue, answer)
    cards[i][d] -= tiny
    return (a - b) / tiny

for letter in "clt":
    for d in range(2):
        way1 = blame[to_id[letter]] * pool[d]
        print(f"'{letter}' number {d + 1}: Way 1 says", round(way1, 3), " but the loss really moves", round(wiggle(letter, d), 3), "per unit")
