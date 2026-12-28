# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-changing-the-numbers
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from collections import Counter
from machine import *

text = read_text("data.txt")

def start():
    return Machine(Kinds.AVERAGE, step=0.5, letters=COURSE_LETTERS)     # always the same random cards

def show(when, machine):
    for answer in "cm":
        print("%s: the␣ -> %s: loss %.3f, share %.2f%%"
              % (when, answer, machine.how_wrong("the ", answer), 100 * machine.shares("the ")[answer]))

# Part 1: one small step, on one question.
machine = start()
show("before", machine)
print("'t' number 1: old %.3f" % machine.pick_up_cards("t")[0][0])
print("'t' number 1: blame from 'the mat' %.3f" % machine.find_blame("the ", "m").of("t")[0])
blame = machine.find_blame("the ", "c")
print("'t' number 1: blame from 'the cat' %.3f" % blame.of("t")[0])
machine.change_cards(blame)            # new number = old number - step size x blame, for all 48 numbers
print("'t' number 1: new %.3f" % machine.pick_up_cards("t")[0][0])
show("after", machine)

# Part 2: start again. One round = the average blame of all 405 questions, then one change.
machine = start()
questions = machine.generate_questions(text)
print("\nround 0: average loss %.3f" % machine.average_loss(questions))
blame = machine.add_up_blame(questions)
old = {letter: list(machine.pick_up_cards(letter)[0]) for letter in "ct"}
machine.change_cards(blame)
for letter in "ct":
    for d in (0, 1):
        average = blame.of(letter)[d]
        print("round 1, %s card, number %d: sum %.2f | average %.4f | old %.4f | new %.4f"
              % (letter, d + 1, average * len(questions), average, old[letter][d], machine.pick_up_cards(letter)[0][d]))
print("round 1: average loss %.3f" % machine.average_loss(questions))

for rounds in (10, 25, 50, 100):
    machine.train(text, until=rounds, show=False)      # the same round, again and again
    print("round %d: average loss %.3f" % (rounds, machine.average_loss(questions)))

# Part 3: what did it learn?
print("\nright guesses:", machine.count_right(questions), "of", len(questions))
print("most common guesses:", Counter(machine.guess(clue) for clue, answer in questions).most_common(2))
shares = machine.shares("the ")
print("after 'the␣':", ", ".join("%r %.2f%%" % (letter, 100 * shares[letter]) for letter in " tec"))
