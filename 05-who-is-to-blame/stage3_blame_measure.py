# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-who-is-to-blame
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

machine = Machine(Kinds.AVERAGE, letters=COURSE_LETTERS)     # the same cards as before

# Change card number 1 of one letter, run the whole machine again, then put the old number back.
def try_change(letter, change):
    card = machine.pick_up_cards(letter)[0]
    old = card[0]
    before = machine.how_wrong("the ", "c")
    card[0] = old + change
    after = machine.how_wrong("the ", "c")
    card[0] = old
    word = "down" if after < before else "up"
    print("card number 1 of %r: %.3f -> %.3f" % (letter, old, old + change))
    print("  loss before: %.6f" % before)
    print("  loss after:  %.6f   the loss goes %s by %.6f" % (after, word, abs(after - before)))

try_change("c", 0.01)     # blame is negative: add
try_change("t", 0.01)     # blame is positive: adding is the wrong way
try_change("t", -0.01)    # blame is positive: take away
