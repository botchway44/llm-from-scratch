# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-who-is-to-blame
# Check the blame by really changing one card number a little, then measuring the loss again.
#
# What you will see when you run it:
#   card number 1 of 'c': -0.156 -> -0.146
#   the loss goes down by 0.002570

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
step = 0.01

# Change card number 1 of one letter, run the whole machine again, then put it back.
def try_change(letter, change):
    i = to_id[letter]
    old = cards[i][0]
    before = loss(clue, answer)
    cards[i][0] = old + change
    after = loss(clue, answer)
    cards[i][0] = old
    word = "goes down" if after < before else "goes up"
    print(f"card number 1 of '{letter}': {old:.3f} -> {old + change:.3f}")
    print(f"  loss before: {before:.6f}")
    print(f"  loss after:  {after:.6f}   the loss {word} by {abs(after - before):.6f}")

try_change("c", step)     # blame is negative: add
try_change("t", step)     # blame is positive: adding is the wrong way
try_change("t", -step)    # blame is positive: take away
