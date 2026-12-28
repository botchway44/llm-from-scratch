# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-more-text-or-two-cards
# One question, with two cards for every letter: guess, measure, blame, change. You can check each number by hand.
#
# What you will see when you run it: the numbers from the article, before and after one change.

import math, random

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}

# Two tables of numbers: one card per letter in each. 2 numbers on a card.
random.seed(42)
clue_cards = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]     # the cards we already know
answer_cards = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]   # 24 new cards

clue, answer, STEP = "the ", "c", 1.5

def forward():
    pool = [sum(clue_cards[to_id[ch]][d] for ch in clue) / 4 for d in range(2)]
    scores = [card[0] * pool[0] + card[1] * pool[1] for card in answer_cards]
    e = [math.exp(s) for s in scores]
    shares = [x / sum(e) for x in e]
    return pool, scores, shares, -math.log(shares[to_id[answer]])

def show(name, values):
    print("%-24s" % name, ", ".join("%.3f" % v for v in values))

t, c = to_id["t"], to_id["c"]
pool, scores, shares, loss = forward()
print("--- forward ---")
show("clue card of t", clue_cards[t])
show("answer card of t", answer_cards[t])
show("answer card of c", answer_cards[c])
show("pool (clue cards)", pool)
show("score of t, of c", [scores[t], scores[c]])
print("share of c %.2f%%, share of t %.2f%%, loss %.3f" % (100 * shares[c], 100 * shares[t], loss))

blame = [shares[j] - (1 if j == c else 0) for j in range(24)]
pool_blame = [sum(blame[j] * answer_cards[j][d] for j in range(24)) for d in range(2)]
way1_t = [blame[t] * pool[d] for d in range(2)]
way1_c = [blame[c] * pool[d] for d in range(2)]
way2 = [pool_blame[d] / 4 for d in range(2)]
print()
print("--- blame ---")
show("on the letters t, c", [blame[t], blame[c]])
show("Way 1: answer card of t", way1_t)
show("Way 1: answer card of c", way1_c)
show("on the pool", pool_blame)
show("Way 2: each clue card", way2)

# Change every number once.
for j in range(24):
    for d in range(2):
        answer_cards[j][d] -= STEP * blame[j] * pool[d]
for ch in clue:
    for d in range(2):
        clue_cards[to_id[ch]][d] -= STEP * way2[d]
pool, scores, shares, loss = forward()
print()
print("--- after one step of size", STEP, "---")
show("clue card of t", clue_cards[t])
show("answer card of t", answer_cards[t])
show("answer card of c", answer_cards[c])
show("pool", pool)
print("share of c %.2f%%, loss %.3f" % (100 * shares[c], loss))
