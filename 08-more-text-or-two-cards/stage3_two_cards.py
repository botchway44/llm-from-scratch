# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-more-text-or-two-cards
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from collections import Counter
from machine import *

small = read_text("data.txt")            # our file: 409 letters
big = read_text("big.txt")               # about 20,000 letters, made from the same words and letters

def train(text, cards, numbers, step=1.5):
    """Train one machine for 400 rounds. cards: 1 or 2 for every letter. numbers: how many on a card."""
    machine = Machine(Kinds.AVERAGE, cards_per_letter=cards, numbers_per_card=numbers, step=step, letters=COURSE_LETTERS)
    machine.train(text, rounds=400, show=False)
    return machine

def result(machine, questions):
    return "loss %.3f, right %.0f%%" % (machine.average_loss(questions), machine.percent_right(questions))

def counting(questions):
    """A table that counts which letter came next after each clue."""
    table = Machine(Kinds.COUNTING, lookback=4)
    table.train_on(questions)
    return result(table, questions)

for name, text in (("small file", small), ("big file", big)):
    questions = generate_questions(text)
    print(f"--- {name}: {len(text)} letters ---")
    print("counting letters only:    ", counting([("-", answer) for clue, answer in questions]))     # every clue the same
    for cards, numbers in ((1, 2), (1, 8), (1, 16), (2, 2), (2, 8)):
        print("%d card(s), %2d numbers:    " % (cards, numbers), result(train(text, cards, numbers), questions), flush=True)
    print("counting table, no order: ", counting([("".join(sorted(clue)), answer) for clue, answer in questions]))

print("--- the letters of 'the␣', small file ---")
questions = generate_questions(small)
for cards in (1, 2):
    print("%d card(s) of 8 numbers," % cards, end=" ")
    train(small, cards, 8).show_shares("the ")
for clue in ("the ", " the"):
    print("in the file, after %r:" % clue, Counter(a for c, a in questions if c == clue).most_common(4))

print("--- step sizes ---")
for step in (0.001, 0.5, 1.5, 2, 20):
    try:
        print("step %s:" % step, result(train(small, 2, 8, step), questions))
    except MachineError as problem:
        print("step %s:" % step, problem)
