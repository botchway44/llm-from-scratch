# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-worksheet-two-cards
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

import random
from machine import *

QUESTIONS = [("the ", "c"), ("he d", "t")]     # the clue, and the missing letter

def start():
    return load(Models.WORKSHEET_TWO_CARDS)    # six letters, two cards each, 2 numbers on a card, step size 1.5

machine = start()
print("starting cards")
machine.show_cards()
for r in (1, 2):
    print("\n===== round %d =====   average loss before the change: %.3f" % (r, machine.average_loss(QUESTIONS)))
    for clue, right in QUESTIONS:
        machine.explain(clue, all_letters=True)      # clue cards, pool, scores, shares, guess
        print("right letter %r, loss %.3f. The blame: clue card is Way 2, answer card is Way 1" % (right, machine.how_wrong(clue, right)))
        machine.find_blame(clue, right).show()
    average = machine.add_up_blame(QUESTIONS)
    print("average blame")
    average.show()
    machine.change_cards(average)              # new number = old number - 1.5 x average blame
    print("cards after round %d" % r)
    machine.show_cards()

print("\n===== check: guess again =====")
for clue, right in QUESTIONS:
    machine.show_shares(clue, 6)
print("average loss %.3f" % machine.average_loss(QUESTIONS))

print("\n===== is the blame right? =====")
test = start()                                 # add 0.01 to number 1 on the answer card of t
print("calculated: 0.01 x blame     = %.5f" % (0.01 * test.add_up_blame(QUESTIONS).of_answer("t")[0]))
print("measured: change of the loss = %.5f" % test.try_change(QUESTIONS, "t", 1, 0.01, card="answer"))

print("\n===== writing =====")
dice = random.Random(42)                       # the five random numbers, the same in every run
print("random numbers:", ", ".join("%.3f" % dice.random() for _ in range(5)))
for text in ("the ", "t"):
    print(repr(machine.write(text, 5, temperature=1, seed=42)))      # temperature 1: pick by the shares

print("\n===== keep training =====")
machine = start()
for rounds in (0, 1, 2, 10, 11, 100, 400):
    machine.train_on(QUESTIONS, until=rounds)
    print("round %3d: 'c' in question 1 %.1f%%, 't' in question 2 %.1f%%, average loss %.3f, right %d of 2"
          % (rounds, 100 * machine.shares("the ")["c"], 100 * machine.shares("he d")["t"],
             machine.average_loss(QUESTIONS), machine.count_right(QUESTIONS)))
