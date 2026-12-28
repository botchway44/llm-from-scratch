# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-more-text-or-two-cards
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

# Two cards for every letter, 2 numbers on each card.
machine = Machine(Kinds.AVERAGE, cards_per_letter=2, numbers_per_card=2, step=1.5, letters=COURSE_LETTERS)

def numbers(card):
    return ", ".join("%.3f" % x for x in card)

def show(title):
    shares = machine.shares("the ")
    print(title)
    print("  clue card of t:  ", numbers(machine.pick_up_cards("t")[0]))
    print("  answer card of t:", numbers(machine.answer_card("t")))
    print("  answer card of c:", numbers(machine.answer_card("c")))
    print("  pool:            ", numbers(machine.make_pool("the ")))
    print("  share of c %.2f%%, share of t %.2f%%, loss %.3f"
          % (100 * shares["c"], 100 * shares["t"], machine.how_wrong("the ", "c")))

show("before")

blame = machine.find_blame("the ", "c")
print("blame")
print("  Way 1, answer card of t:", numbers(blame.of_answer("t")))
print("  Way 1, answer card of c:", numbers(blame.of_answer("c")))
print("  Way 2, clue card of t:  ", numbers(blame.of("t")))     # h, e and space get the same
print("  Way 2, clue card of c:  ", numbers(blame.of("c")))     # c is not in the clue

machine.change_cards(blame)          # new number = old number - 1.5 x blame
show("after one step")
