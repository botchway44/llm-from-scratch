# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-numbers-hold-a-word
# Two dishes that are followed by the same thing. Do their cards become alike?
# Every word has its own card: a word machine. The order book is made up.
from machine import *

WORDS = ["taco", "curry", "salad", "burger", "sushi", "cola"]     # keep this order
BOOK = [("taco", "cola"), ("burger", "cola"),                      # (the order, the next order)
        ("curry", "salad"), ("sushi", "salad")]

# The numbers on the page come from random start 42. To check the others: SEEDS = (42, 1, 2, 3, 4)
SEEDS = (42,)

for seed in SEEDS:
    # 2 numbers on a card, and the clue is only the order before
    machine = Machine(Kinds.AVERAGE, letters=WORDS, lookback=1, cards_per_letter=2,
                      numbers_per_card=2, step=0.5, seed=seed)
    print("random start", seed)
    print("  before: taco and burger are %.2f apart" % machine.card_distance("taco", "burger"))
    for round_number in range(100):
        machine.change_cards(machine.add_up_blame(BOOK))           # one round
    print("  after 100 rounds, the clue cards:")
    for word in ("taco", "burger", "curry", "sushi"):
        print("    %-6s %6.3f %6.3f" % ((word,) + tuple(machine.pick_up_cards(word)[0])))
    print("  taco and burger are %.2f apart, taco and curry are %.2f apart"
          % (machine.card_distance("taco", "burger"), machine.card_distance("taco", "curry")))
    print("  the closest of the 15 pairs:")
    for first, second, distance in machine.closest_cards(2):
        print("    %s and %s: %.2f" % (first, second, distance))
