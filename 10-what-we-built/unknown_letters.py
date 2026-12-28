# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-what-we-built
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

text = read_text("data.txt")
questions = generate_questions(text)

# The same machine, with cards for two letters the file does not have: k and z.
for start, seed in enumerate((42, 0, 1), 1):
    machine = Machine(Kinds.JOINED, letters=COURSE_LETTERS + "kz", seed=seed)
    machine.train(text, rounds=400, show=False)
    print("start %d: right %.0f%% on the file" % (start, machine.percent_right(questions)))
    for clue in ("the ", "kit ", "zoo "):
        shares = machine.shares(clue)
        guess = machine.guess(clue)
        print("     after %r: %r %.2f%%" % (clue, guess, 100 * shares[guess]))
    shares = machine.shares("the ")
    print("     after 'the ': k %.4f%%, z %.4f%%" % (100 * shares["k"], 100 * shares["z"]))
