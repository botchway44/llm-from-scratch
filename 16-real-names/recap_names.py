# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-real-names
# One question, with the usual name on every line. The library does the steps of one guess.
import math
from machine import *

# Two cards for every letter, 2 numbers on a card, at the random start.
machine = Machine(Kinds.AVERAGE, cards_per_letter=2, numbers_per_card=2, letters=COURSE_LETTERS)

cards = machine.pick_up_cards("the ")                # one clue card for each of the four letters
pool = machine.make_pool(cards)                      # their average
scores = machine.score_all(pool)                     # one score for each of the 24 letters
shares = machine.turn_into_shares(scores)
c = machine.letters.index("c")
t = cards[0]                                         # the clue card of 't'
old = list(machine.answer_card("c"))                 # keep the answer card of 'c' as it is now
loss = machine.how_wrong("the ", "c")
blame_c = machine.find_blame("the ", "c").of_answer("c")
machine.change_cards(machine.find_blame("the ", "c"))      # one step
new = machine.answer_card("c")
total = sum(math.exp(score) for score in scores)

def two(numbers):
    return "%.3f, %.3f" % tuple(numbers)

print("embedding of t            :", two(t))
print("output weights of c       :", two(old))
print("average of the embeddings :", two(pool))
print("logit of c                : %.3f" % scores[c])
print("softmax: e^logit of c     : %.3f" % math.exp(scores[c]))
print("         total of all 24  : %.3f" % total)
print("         probability of c : %.3f / %.3f = %.4f" % (math.exp(scores[c]), total, shares[c]))
print("cross-entropy loss        : -ln(%.4f) = %.3f" % (shares[c], loss))
print("gradient of c, number 1   : %.4f x %.3f = %.3f" % (shares[c] - 1, pool[0], blame_c[0]))
print("gradient descent, number 1: %.3f - %s x (%.3f) = %.3f" % (old[0], machine.step, blame_c[0], new[0]))

# Counting the parameters of our biggest machine: two cards, order, 8 numbers on a clue card.
print()
print("embeddings     : 24 x 8  =", 24 * 8)
print("output weights : 24 x 32 =", 24 * 32)
print("parameters     :", 24 * 8 + 24 * 32)
print("GPT-3 has 175 billion parameters: %.0f million times more" % (175e9 / (24 * 8 + 24 * 32) / 1e6))

# One epoch = every question read once. 405 questions.
print()
for batch in (405, 5):
    print("change the numbers after every %3d questions: %2d steps in one epoch" % (batch, math.ceil(405 / batch)))
