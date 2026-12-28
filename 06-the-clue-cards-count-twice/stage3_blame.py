# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-the-clue-cards
from machine import *

machine = Machine(Kinds.AVERAGE, lookback=4, letters=COURSE_LETTERS)     # the same cards as before
cards = machine.pick_up_cards("the ")
pool = machine.make_pool(cards)
shares = machine.shares("the ")
full = machine.find_blame("the ", "c")                       # Way 1 + Way 2, for every card

tiny = 0.0001      # a very small change to one card number, to see how much the loss really moves
for letter in "ct":
    blame = shares[letter] - (1 if letter == "c" else 0)
    for d in (0, 1):
        total = full.of(letter)[d]
        way1 = blame * pool[d]
        measured = machine.try_change([("the ", "c")], letter, d + 1, tiny) / tiny
        print("%r number %d: Way 1 %.3f + Way 2 %.3f = %.3f, measured %.3f"
              % (letter, d + 1, way1, total - way1 + 0.0, total, measured))
