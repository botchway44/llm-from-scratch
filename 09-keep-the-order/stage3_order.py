# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-keep-the-order
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

text = read_text("data.txt")
questions = generate_questions(text)                     # 405 questions

def show(name, machine):
    print("%-22s loss %.3f, right %.0f%%" % (name + ":", machine.average_loss(questions), machine.percent_right(questions)))
    for clue in ("the ", " the"):
        machine.show_shares(clue)

for kind, numbers in ((Kinds.AVERAGE, 8), (Kinds.AVERAGE, 32), (Kinds.JOINED, 2), (Kinds.JOINED, 8)):
    machine = Machine(kind, numbers_per_card=numbers, cards_per_letter=2, step=1.5, letters=COURSE_LETTERS)
    machine.train(text, rounds=400, show=False)
    show("%s, %d numbers" % (kind, numbers), machine)

# With step 2 the joined machine jumps back and forth.
machine = Machine(Kinds.JOINED, step=2, letters=COURSE_LETTERS)
machine.train(text, until=399, show=False)
show("step 2, 399 rounds", machine)
machine.train(text, until=400, show=False)
show("step 2, 400 rounds", machine)

# Counting: one letter back (Stage 0), and four letters back.
for back in (1, 4):
    machine = Machine(Kinds.COUNTING, lookback=back)
    machine.train(text)
    same = questions if back == 4 else [(clue[-1], answer) for clue, answer in questions]
    print("counting, %d back:  loss %.3f, right %.0f%%" % (back, machine.average_loss(same), machine.percent_right(same)))
