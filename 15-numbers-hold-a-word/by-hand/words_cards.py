# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-numbers-hold-a-word
import math, random
from collections import Counter

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}
text = open("data/data.txt").read()
total = len(text) - 4                       # 405 questions: 4 letters in, the next letter is the answer

def train(size, two_cards, order, rounds, step, seed=42):
    """Train one machine. size: numbers on a clue card. order=True: join the clue cards, False: average them."""
    groups = {}                             # questions with the same clue are worked out once (only to save time)
    for i in range(total):
        ids = [to_id[ch] for ch in text[i:i + 4]]
        ids = tuple(ids) if order else tuple(sorted(ids))
        groups.setdefault(ids, Counter())[to_id[text[i + 4]]] += 1
    width = 4 * size if order else size     # how many numbers the pool has
    random.seed(seed)
    clue_cards = [[random.uniform(-1, 1) for _ in range(size)] for _ in alphabet]
    answer_cards = [[random.uniform(-1, 1) for _ in range(width)] for _ in alphabet] if two_cards else clue_cards

    def make_pool(ids):
        if order:
            return [x for i in ids for x in clue_cards[i]]
        return [sum(clue_cards[i][d] for i in ids) / 4 for d in range(size)]

    def scores_of(pool):
        return [sum(map(float.__mul__, card, pool)) for card in answer_cards]

    for r in range(rounds):
        clue_blame = [[0.0] * size for _ in alphabet]
        answer_blame = [[0.0] * width for _ in alphabet] if two_cards else clue_blame
        for ids, answers in groups.items():
            n = sum(answers.values())
            pool = make_pool(ids)
            e = [math.exp(s) for s in scores_of(pool)]
            all_e = sum(e)
            blame = [x / all_e * n - answers[j] for j, x in enumerate(e)]
            pool_blame = [sum(map(float.__mul__, blame, column)) for column in zip(*answer_cards)]
            for j, b in enumerate(blame):   # Way 1: the answer cards
                answer_blame[j] = [x + b * y for x, y in zip(answer_blame[j], pool)]
            for position, i in enumerate(ids):   # Way 2: the clue cards
                if order:
                    mine = pool_blame[position * size:(position + 1) * size]
                else:
                    mine = [b / 4 for b in pool_blame]
                clue_blame[i] = [x + y for x, y in zip(clue_blame[i], mine)]
        for i in range(24):
            clue_cards[i] = [x - step * g / total for x, g in zip(clue_cards[i], clue_blame[i])]
            if two_cards:
                answer_cards[i] = [x - step * g / total for x, g in zip(answer_cards[i], answer_blame[i])]
        if not two_cards:
            answer_cards = clue_cards
    return clue_cards, answer_cards, make_pool, scores_of

def shares_of(scores, temperature=1):
    e = [math.exp(s / temperature) for s in scores]
    return [x / sum(e) for x in e]

def name(i):
    return {" ": "space", "\n": "new line"}.get(alphabet[i], alphabet[i])

def distance(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

def place(cards, first, second):
    """Line up all pairs of cards, closest pair first. At which place is this pair?"""
    pairs = sorted((distance(cards[i], cards[j]), i, j) for i in range(24) for j in range(i + 1, 24))
    wanted = sorted((to_id[first], to_id[second]))
    for number, (d, i, j) in enumerate(pairs, 1):
        if [i, j] == wanted:
            return number, d

# Our final machine (two cards, order, 8 numbers), trained five times from different random numbers.
for seed in (42, 1, 2, 3, 4):
    start_clue, start_answer, _, _ = train(8, True, True, rounds=0, step=0, seed=seed)     # before training
    clue_cards, answer_cards, _, _ = train(8, True, True, rounds=400, step=1.5, seed=seed)
    print("seed %d (276 pairs)" % seed)
    for kind, cards, first, second in (("clue cards", clue_cards, " ", "\n"),
                                       ("answer cards", answer_cards, "c", "m"),
                                       ("answer cards", answer_cards, "c", "d")):
        before, before_d = place(start_clue if kind == "clue cards" else start_answer, first, second)
        number, d = place(cards, first, second)
        print("  %-12s %s and %s: distance %.2f -> %.2f, place %d -> %d"
              % (kind, name(to_id[first]), name(to_id[second]), before_d, d, before, number))
    if seed == 42:
        for ch in " \n":
            print("  clue card of %-8s:" % name(to_id[ch]), ", ".join("%.3f" % x for x in clue_cards[to_id[ch]]))
        print("  squared differences:", ", ".join("%.3f" % (x - y) ** 2 for x, y in zip(clue_cards[0], clue_cards[23])))
