# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-numbers-hold-a-word
# The machine writes. It loads Sankofa-8, our final machine with its saved numbers, so it does not train here.
from machine import *

machine = load(Models.SANKOFA_8)

# Temperature: divide every score by it, then make the shares.
scores = machine.score_all(machine.make_pool(machine.pick_up_cards("the ")))
top = sorted(range(24), key=lambda j: -scores[j])[:4]
letter = lambda j: {" ": "space", "\n": "new line"}.get(machine.letters[j], machine.letters[j])
print("after 'the␣'")
print("  scores:", ", ".join("%s %.3f" % (letter(j), scores[j]) for j in top))
for t in (0.5, 1, 2):
    shares = machine.turn_into_shares([score / t for score in scores])
    print("  temperature %-3s:" % t, ", ".join("%s %.1f%%" % (letter(j), 100 * shares[j]) for j in top))

# Writing: guess, pick, add the letter to the text, guess again. write() does this loop.
def write(temperature=None, length=120):
    # seed=7 freezes the random picks. Without a temperature it always takes the biggest share.
    return machine.write("the ", length, temperature=temperature, seed=7).replace("\n", " ")

print()
print("always the biggest share:", write())
for t in (0.5, 1, 2):
    print("temperature %s:" % t, write(t))
