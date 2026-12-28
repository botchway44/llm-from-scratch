# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-who-is-to-blame
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

machine = Machine(Kinds.AVERAGE, letters=COURSE_LETTERS)     # the same cards as before
pool = machine.make_pool("the ")
shares = machine.shares("the ")
full = machine.find_blame("the ", "c")                       # the library finds the full blame

for letter in "cl":
    # Blame on a letter = the share it got - the share it should have got (1 for 'c', 0 for 'l').
    blame = shares[letter] - (1 if letter == "c" else 0)
    print("%r: blame on the score %.3f" % (letter, blame))
    for d in (0, 1):
        print("   card number %d: Way 1 %.3f, full blame %.3f" % (d + 1, blame * pool[d], full.of(letter)[d]))
