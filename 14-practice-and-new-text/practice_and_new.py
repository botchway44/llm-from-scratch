import math, random
from collections import Counter
from operator import mul

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}

# Did the machine learn, or only remember? We keep the last 4,000 letters away from training.
# STARTS = 1 takes about 1 minute on a computer, and a few minutes in a browser.
# The page shows the lowest and highest of 5 random starts: set STARTS = 5 (5 times longer).
STARTS = 1

big = open("data/big.txt").read()                 # 20,018 letters
new_text = big[-4000:]                # never used for practice

def train(text, seed, rounds=400, step=1.5):
    """The machine of "Keep the order": 4 letters, 8 numbers on a clue card, two cards, order."""
    groups = {}                       # the same clue is worked out once (only to save time)
    for i in range(len(text) - 4):
        ids = tuple(to_id[ch] for ch in text[i:i + 4])
        groups.setdefault(ids, Counter())[to_id[text[i + 4]]] += 1
    total = len(text) - 4
    r = random.Random(seed)
    clue_cards = [[r.uniform(-1, 1) for _ in range(8)] for _ in alphabet]
    answer_cards = [[r.uniform(-1, 1) for _ in range(32)] for _ in alphabet]
    for _ in range(rounds):
        clue_blame = [[0.0] * 8 for _ in alphabet]
        answer_blame = [[0.0] * 32 for _ in alphabet]
        for ids, answers in groups.items():
            n = sum(answers.values())
            pool = clue_cards[ids[0]] + clue_cards[ids[1]] + clue_cards[ids[2]] + clue_cards[ids[3]]
            scores = [sum(map(mul, card, pool)) for card in answer_cards]
            m = max(scores)           # taking away the biggest changes no share
            e = [math.exp(s - m) for s in scores]
            t = sum(e)
            blame = [x / t * n - answers[j] for j, x in enumerate(e)]
            pool_blame = [sum(map(mul, blame, column)) for column in zip(*answer_cards)]
            for j, b in enumerate(blame):
                answer_blame[j] = [x + b * y for x, y in zip(answer_blame[j], pool)]
            for place, i in enumerate(ids):
                clue_blame[i] = [x + y for x, y in zip(clue_blame[i], pool_blame[place * 8:place * 8 + 8])]
        for i in range(24):
            clue_cards[i] = [x - step * g / total for x, g in zip(clue_cards[i], clue_blame[i])]
            answer_cards[i] = [x - step * g / total for x, g in zip(answer_cards[i], answer_blame[i])]

    def guess(clue):
        pool = [x for ch in clue for x in clue_cards[to_id[ch]]]
        scores = [sum(map(mul, card, pool)) for card in answer_cards]
        return alphabet[scores.index(max(scores))]
    return guess

def counting_table(text):
    """What came after each clue. A clue that was never seen is cut shorter: 3 letters, then 2, 1, none."""
    tables = [{} for _ in range(5)]
    for i in range(len(text) - 4):
        for k in range(5):
            tables[k].setdefault(text[i + 4 - k:i + 4], Counter())[text[i + 4]] += 1

    def guess(clue):
        for k in (4, 3, 2, 1, 0):
            if clue[4 - k:] in tables[k]:
                return tables[k][clue[4 - k:]].most_common(1)[0][0]
    guess.seen = tables[4]
    guess.four_only = lambda clue: tables[4][clue].most_common(1)[0][0] if clue in tables[4] else None
    return guess

def right(guess, text):
    """Right answers out of 100."""
    memory, count = {}, 0
    for i in range(len(text) - 4):
        clue = text[i:i + 4]
        if clue not in memory:
            memory[clue] = guess(clue)
        count += memory[clue] == text[i + 4]
    return 100 * count / (len(text) - 4)

for size in (400, 1600, 6400, 16000):
    practice = big[:size]
    table = counting_table(practice)
    unseen = sum(new_text[i:i + 4] not in table.seen for i in range(len(new_text) - 4))
    print("practice on the first %d letters" % size)
    print("  counting table: practice %.1f, new text %.1f  (%d of %d new clues never seen)"
          % (right(table, practice), right(table, new_text), unseen, len(new_text) - 4))
    print("  table that needs all 4 letters, new text: %.1f" % right(table.four_only, new_text), flush=True)
    # Only the clues that never appear in the practice text. Here nothing can be remembered.
    never = [i for i in range(len(new_text) - 4) if new_text[i:i + 4] not in table.seen]
    def right_on_never(guess):
        return 100 * sum(guess(new_text[i:i + 4]) == new_text[i + 4] for i in never) / len(never)
    print("  only the %d new clues never seen: helped table %.1f, table that needs all 4 letters %.1f"
          % (len(never), right_on_never(table), right_on_never(table.four_only)))
    for seed in range(1, STARTS + 1):
        machine = train(practice, seed)
        print("  machine, random start %d: practice %.1f, new text %.1f, on the never seen clues %.1f"
              % (seed, right(machine, practice), right(machine, new_text), right_on_never(machine)), flush=True)
