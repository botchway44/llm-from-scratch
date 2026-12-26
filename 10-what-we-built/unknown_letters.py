import math, random
from collections import Counter

# The same machine, with cards for two letters the file does not have: k and z.
alphabet = " thecasonlidgrm.bfpuvwy\nkz"
to_id = {ch: i for i, ch in enumerate(alphabet)}

# Our file: 409 letters, cut into 405 questions (4 letters in, the next letter is the answer).
text = open("data/data.txt").read()
total = len(text) - 4

# Questions with the same clue are worked out once. This only saves time.
def group(key):
    groups = {}
    for i in range(total):
        ids = key([to_id[ch] for ch in text[i:i + 4]])
        groups.setdefault(ids, Counter())[to_id[text[i + 4]]] += 1
    return list(groups.items())

def letter_name(i):
    return {" ": "space", "\n": "new line"}.get(alphabet[i], alphabet[i])

def train(size, order, seed, rounds=400, step=1.5):
    """Two cards for every letter. order=False: average the clue cards. order=True: join them."""
    groups = group(tuple) if order else group(lambda ids: tuple(sorted(ids)))
    width = 4 * size if order else size        # how many numbers the pool has
    random.seed(seed)
    clue_cards = [[random.uniform(-1, 1) for _ in range(size)] for _ in alphabet]
    answer_cards = [[random.uniform(-1, 1) for _ in range(width)] for _ in alphabet]

    def make_pool(ids):
        if order:                              # join: card 1, then card 2, then card 3, then card 4
            return [x for i in ids for x in clue_cards[i]]
        return [sum(clue_cards[i][d] for i in ids) / 4 for d in range(size)]   # average

    def guess(pool):
        e = [math.exp(sum(map(float.__mul__, card, pool))) for card in answer_cards]
        return [x / sum(e) for x in e]

    for r in range(rounds + 1):
        loss, right = 0.0, 0
        clue_blame = [[0.0] * size for _ in alphabet]
        answer_blame = [[0.0] * width for _ in alphabet]
        for ids, answers in groups:
            n = sum(answers.values())
            pool = make_pool(ids)
            shares = guess(pool)
            for a, count in answers.items():
                loss -= count * math.log(shares[a])
            right += answers[shares.index(max(shares))]
            blame = [shares[j] * n - answers[j] for j in range(len(alphabet))]
            pool_blame = [sum(map(float.__mul__, blame, column)) for column in zip(*answer_cards)]
            for j, b in enumerate(blame):      # Way 1: the answer cards
                answer_blame[j] = [x + b * y for x, y in zip(answer_blame[j], pool)]
            for position, i in enumerate(ids): # Way 2: the clue cards
                if order:                      # this card filled its own places in the pool
                    mine = pool_blame[position * size:(position + 1) * size]
                else:                          # the card was one quarter of the average
                    mine = [b / 4 for b in pool_blame]
                clue_blame[i] = [x + y for x, y in zip(clue_blame[i], mine)]
        if r == rounds:
            break
        for i in range(len(alphabet)):
            clue_cards[i] = [x - step * g / total for x, g in zip(clue_cards[i], clue_blame[i])]
            answer_cards[i] = [x - step * g / total for x, g in zip(answer_cards[i], answer_blame[i])]

    def shares_after(clue):
        return guess(make_pool([to_id[ch] for ch in clue]))

    return loss / total, 100 * right / total, shares_after

for start, seed in enumerate((42, 0, 1), 1):
    loss, right, shares_after = train(8, True, seed)
    print("start %d: right %.0f%% on the file" % (start, right))
    s = shares_after("the ")
    print("     after 'the␣': %s %.1f%%" % (letter_name(s.index(max(s))), 100 * max(s)))
    print("     after 'the␣': k %.4f%%, z %.4f%%" % (100 * s[to_id["k"]], 100 * s[to_id["z"]]))
    for clue in ("kit ", "zoo "):
        s = shares_after(clue)
        top = s.index(max(s))
        print("     after '%s': %s %.2f%%" % (clue.replace(" ", "␣"), letter_name(top), 100 * s[top]))
