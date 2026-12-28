# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-worksheet-eight-numbers
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

import random
from machine import *

QUESTIONS = [("the ", "c"), (" the", " ")]
text = read_text("data.txt")

def start(step):
    """The machine of "Keep the order", before training: 24 letters, 8 numbers on a clue card, 32 on an answer card."""
    return Machine(Kinds.JOINED, step=step, letters=COURSE_LETTERS)

def show_round(rounds, machine):
    print("round %3d: 'c' after 'the ' %.1f%%, ' ' after ' the' %.1f%%, average loss %.3f"
          % (rounds, 100 * machine.shares("the ")["c"], 100 * machine.shares(" the")[" "], machine.average_loss(QUESTIONS)))

machine = start(0.2)                           # a small step, for our two questions
print("starting cards")
machine.show_cards()
for r in (1, 2):
    print("\n===== round %d =====   average loss before the change: %.3f" % (r, machine.average_loss(QUESTIONS)))
    for clue, right in QUESTIONS:
        machine.explain(clue, all_letters=True)      # cards, pool, scores, shares, guess
        print("  loss %.3f" % machine.how_wrong(clue, right))
        blame = machine.find_blame(clue, right)
        for letter in dict.fromkeys(clue):
            print("  Way 2, %r:" % letter, [round(x, 3) for x in blame.of(letter)])      # the pool blame of its 8 places
    machine.change_cards(machine.add_up_blame(QUESTIONS))              # new = old - 0.2 x average blame
    print("\ncards after round %d" % r)
    machine.show_cards()

print("\n===== check: guess again =====")
for clue, right in QUESTIONS:
    machine.explain(clue, all_letters=True)
print("average loss %.3f" % machine.average_loss(QUESTIONS))

print("\n===== is the blame right? =====")
test = start(0.2)                              # add 0.01 to number 1 on the answer card of c
print("calculated: blame x 0.01     = %.6f" % (0.01 * test.add_up_blame(QUESTIONS).of_answer("c")[0]))
print("measured: change of the loss = %.6f" % test.try_change(QUESTIONS, "c", 1, 0.01, card="answer"))

print("\n===== writing, with the cards after our two rounds =====")
dice = random.Random(42)                       # the five random numbers, the same in every run
print("random numbers:", ", ".join("%.3f" % dice.random() for _ in range(5)))
print(repr(machine.write("the ", 5, temperature=1, seed=42)))          # temperature 1: pick by the shares

print("\n===== keep training, with the same two questions =====")
machine = start(0.2)
for rounds in (0, 1, 2, 3, 10, 100):
    machine.train_on(QUESTIONS, until=rounds)
    show_round(rounds, machine)
big_step = start(1.5)
big_step.train_on(QUESTIONS, 1)
print("one round with step size 1.5: %.2f%% and %.2f%%" % (100 * big_step.shares("the ")["c"], 100 * big_step.shares(" the")[" "]))

print("\n===== real training: 405 questions, 400 rounds =====")
machine = start(1.5)
questions = machine.generate_questions(text)
for rounds in (0, 1, 2, 10, 50, 100, 200, 300, 400):
    machine.train(text, until=rounds, show=False)
    print("round %3d: loss %.3f, right %d of 405, 'c' after 'the ' %.1f%%, ' ' after ' the' %.1f%%"
          % (rounds, machine.average_loss(questions), machine.count_right(questions),
             100 * machine.shares("the ")["c"], 100 * machine.shares(" the")[" "]))
print("\ntrained cards")
machine.show_cards()
for clue, right in QUESTIONS:
    machine.explain(clue, all_letters=True)

print("\n===== writing, with the trained cards =====")
print(repr(machine.write("the ", 5, temperature=1, seed=42)))
