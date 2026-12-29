# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-numbers-hold-a-word
# Which cards are alike after training? We train our final machine, then line up all pairs of cards.
from machine import *

# The page's numbers: start 42 for the cards, and SEEDS = (42, 1, 2, 3, 4) for "five random starts".
# One start is quicker in a browser.
SEEDS = (42,)

def place(machine, first, second, kind):
    """Line up all 276 pairs, closest pair first. At which place is this pair, and how far apart?"""
    for number, (a, b, distance) in enumerate(machine.closest_cards(card=kind), 1):
        if {a, b} == {first, second}:
            return number, distance

name = lambda letter: {" ": "space", "\n": "new line"}.get(letter, letter)

for seed in SEEDS:
    machine = Machine(Kinds.JOINED, seed=seed, letters=COURSE_LETTERS)
    pairs = (("clue", " ", "\n"), ("answer", "c", "m"), ("answer", "c", "d"))
    before = [place(machine, first, second, kind) for kind, first, second in pairs]
    machine.train(machine.read_text("data.txt"), rounds=400, show=False)
    print("seed %d (276 pairs)" % seed)
    for (kind, first, second), (old_place, old_distance) in zip(pairs, before):
        number, distance = place(machine, first, second, kind)
        print("  %-12s %s and %s: distance %.2f -> %.2f, place %d -> %d"
              % (kind + " cards", name(first), name(second), old_distance, distance, old_place, number))
    if seed == 42:
        # a joined machine reads 4 letters, so we give it 4: space and new line are the last two
        space, new_line = machine.pick_up_cards("   \n")[-2:]
        for letter, card in ((" ", space), ("\n", new_line)):
            print("  clue card of %-8s:" % name(letter), ", ".join("%.3f" % x for x in card))
        print("  squared differences:", ", ".join("%.3f" % (x - y) ** 2 for x, y in zip(space, new_line)))
