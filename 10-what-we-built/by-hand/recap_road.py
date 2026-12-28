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

def right_answers(machine):
    _, _, make_pool, scores_of = machine
    right = 0
    for i in range(total):
        scores = scores_of(make_pool([to_id[ch] for ch in text[i:i + 4]]))
        right += scores.index(max(scores)) == to_id[text[i + 4]]
    return right

def show(label, right):
    print("%-34s %3d of %d  =  %.0f of 100" % (label, right, total, 100 * right / total))

# What each change gave us.
show("random numbers", right_answers(train(2, False, False, rounds=0, step=0)))
show("one card, 2 numbers, 400 rounds", right_answers(train(2, False, False, rounds=400, step=1.5)))
show("one card, 16 numbers, 400 rounds", right_answers(train(16, False, False, rounds=400, step=1.5)))
one_back = {}
for i in range(total):
    one_back.setdefault(text[i + 3], Counter())[text[i + 4]] += 1
show("counting one letter back (Stage 0)", sum(max(row.values()) for row in one_back.values()))
show("two cards, 8 numbers, 400 rounds", right_answers(train(8, True, False, rounds=400, step=1.5)))
final = train(8, True, True, rounds=400, step=1.5)
show("two cards and order, 400 rounds", right_answers(final))
