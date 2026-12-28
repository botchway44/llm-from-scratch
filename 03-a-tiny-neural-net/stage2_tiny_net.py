# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-a-tiny-neural-net
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

# One card for each of the 24 letters, with 2 random numbers on each card.
machine = Machine(Kinds.AVERAGE, numbers_per_card=2, letters=COURSE_LETTERS)

cards = machine.pick_up_cards("the ")        # the four cards of the clue
pool = machine.make_pool("the ")             # move 1: average the cards
scores = machine.score_all(pool)             # move 2: score every letter
shares = machine.turn_into_shares(scores)    # move 3: turn the scores into shares

for letter, card in zip("the ", cards):
    print("card of %r:" % letter, [round(x, 3) for x in card])
print("pool:", [round(x, 3) for x in pool])
for letter in "cl":
    i = machine.letters.index(letter)
    print("%r: score %.3f, share %.2f%%" % (letter, scores[i], 100 * shares[i]))
print("guess:", repr(machine.guess("the ")))     # all three moves in one call

# How many different guesses can the machine make, with more numbers on a card?
text = read_text("data.txt")
clues = sorted({clue for clue, answer in generate_questions(text)})
for size in (1, 2, 3, 5):
    machine = Machine(Kinds.AVERAGE, numbers_per_card=size, letters=COURSE_LETTERS)
    guesses = {machine.guess(clue) for clue in clues}
    print(size, "number(s) per card:", len(guesses), "different guesses over", len(clues), "clues")
