# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-what-we-built
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

text = read_text("data.txt")
questions = generate_questions(text)

def show(name, machine):
    right = machine.count_right(questions)
    print("%-34s %3d of %d  =  %.0f of 100" % (name, right, len(questions), machine.percent_right(questions)))

def card_machine(kind, numbers, cards):
    machine = Machine(kind, numbers_per_card=numbers, cards_per_letter=cards, step=1.5, letters=COURSE_LETTERS)
    machine.train(text, rounds=400, show=False)
    return machine

counting = Machine(Kinds.COUNTING)
counting.train(text)

show("random numbers", Machine(Kinds.AVERAGE, letters=COURSE_LETTERS))
show("one card, 2 numbers, 400 rounds", card_machine(Kinds.AVERAGE, 2, 1))
show("one card, 16 numbers, 400 rounds", card_machine(Kinds.AVERAGE, 16, 1))
show("counting one letter back (Stage 0)", counting)
show("two cards, 8 numbers, 400 rounds", card_machine(Kinds.AVERAGE, 8, 2))
show("two cards and order, 400 rounds", card_machine(Kinds.JOINED, 8, 2))
