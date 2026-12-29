# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-real-names
# Does one extra number for every letter help? We train our final machine two times:
# without the bias numbers, and with one bias number for each of the 24 letters.
from machine import *

# The numbers on the page come from STARTS = (1, 2, 3, 4, 5). One start is quicker in a browser.
STARTS = (1,)
AT = (25, 100, 400)                                     # look after this many rounds

def train(seed, bias):
    # score = answer card . pool + bias, and the bias numbers start at 0
    machine = Machine(Kinds.JOINED, bias=bias, seed=seed, letters=COURSE_LETTERS)
    text = machine.read_text("data.txt")
    questions = machine.generate_questions(text)        # 405 questions: 4 letters, then the next one
    results, done = [], 0
    for rounds in AT:
        machine.train(text, rounds=rounds - done, show=False)
        done = rounds
        results.append("%d rounds: loss %.3f, right %.1f"
                       % (rounds, machine.average_loss(questions), machine.percent_right(questions)))
    return machine, "   ".join(results)

for seed in STARTS:
    print("random start %d" % seed)
    for bias in (False, True):
        machine, results = train(seed, bias)
        print("  with bias:   " if bias else "  without bias:", results)
    numbers = dict(zip(machine.letters, machine.brain.bias))      # the 24 bias numbers it learned
    order = sorted(numbers, key=lambda letter: -numbers[letter])
    name = {" ": "space", "\n": "new line"}
    print("  biggest bias:  ", ", ".join("%s %+.2f" % (name.get(x, x), numbers[x]) for x in order[:4]))
    print("  smallest bias: ", ", ".join("%s %+.2f" % (name.get(x, x), numbers[x]) for x in order[-4:]))
    print("  the bias of the space is %+.4f" % numbers[" "])
print("numbers that training changes: %d without bias, %d with bias" % (24 * 8 + 24 * 32, 24 * 8 + 24 * 32 + 24))
