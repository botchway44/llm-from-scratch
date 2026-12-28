# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-practice-and-new-text
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

# Did the machine learn, or only remember? We keep the last 4,000 letters away from training.
# The page shows the lowest and highest of 5 random starts: set STARTS = 5 (5 times longer).
STARTS = 1

big = read_text("big.txt")                      # 20,018 letters
new = generate_questions(big[-4000:])                # never used for practice

for size in (400, 1600, 6400, 16000):
    practice = big[:size]
    questions = generate_questions(practice)
    known = {clue for clue, answer in questions}
    never = [(clue, answer) for clue, answer in new if clue not in known]     # nothing to remember here
    strict = Machine(Kinds.COUNTING, lookback=4)                              # needs all four letters
    helped = Machine(Kinds.COUNTING, lookback=4, shorter_clues=True)          # a new clue is cut shorter, until it has seen it
    strict.train(practice)
    helped.train(practice)
    print("practice on the first %d letters (%d of %d new clues never seen)" % (size, len(never), len(new)))
    machines = [("strict table", strict), ("helped table", helped)]
    for seed in range(1, STARTS + 1):
        machine = Machine(Kinds.JOINED, seed=seed, letters=COURSE_LETTERS)    # the machine of "Keep the order"
        machine.train(practice, rounds=400, show=False)
        machines.append(("machine, start %d" % seed, machine))
    for name, machine in machines:
        print("  %-17s practice %.1f, new text %.1f, never seen %.1f"
              % (name + ":", machine.percent_right(questions), machine.percent_right(new), machine.percent_right(never)), flush=True)
