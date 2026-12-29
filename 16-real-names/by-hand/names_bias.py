# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-real-names
import math, random
from collections import Counter

# The joined machine: 4 letters in the clue, 8 numbers on a clue card, 32 on an answer card.
# We train it two times: without the bias numbers, and with one bias number for each of the 24 letters.
alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}
text = open("data/data.txt").read()
total = len(text) - 4                          # 405 questions
SIZE, STEP = 8, 1.5

# The numbers on the page come from STARTS = (1, 2, 3, 4, 5). One start is quicker in a browser.
STARTS = (1,)

groups = {}                                    # the same clue is worked out once, to save time
for i in range(total):
    clue = tuple(to_id[ch] for ch in text[i:i + 4])
    groups.setdefault(clue, Counter())[to_id[text[i + 4]]] += 1

def dot(a, b):
    return sum(map(float.__mul__, a, b))

def train(seed, use_bias, report_at):
    r = random.Random(seed)
    clue_cards = [[r.uniform(-1, 1) for _ in range(SIZE)] for _ in alphabet]
    answer_cards = [[r.uniform(-1, 1) for _ in range(4 * SIZE)] for _ in alphabet]
    bias = [0.0] * 24                          # the bias numbers start at 0
    results = {}
    for rounds in range(max(report_at) + 1):
        loss, right = 0.0, 0
        clue_blame = [[0.0] * SIZE for _ in alphabet]
        answer_blame = [[0.0] * (4 * SIZE) for _ in alphabet]
        bias_blame = [0.0] * 24
        for clue, answers in groups.items():
            n = sum(answers.values())
            pool = [x for i in clue for x in clue_cards[i]]
            e = [math.exp(dot(card, pool) + b) for card, b in zip(answer_cards, bias)]   # score = answer card . pool + bias
            t = sum(e)
            shares = [x / t for x in e]
            for a, count in answers.items():
                loss -= count * math.log(shares[a])
            right += answers[shares.index(max(shares))]
            blame = [shares[j] * n - answers[j] for j in range(24)]
            pool_blame = [dot(blame, column) for column in zip(*answer_cards)]
            for j, b in enumerate(blame):
                answer_blame[j] = [x + b * y for x, y in zip(answer_blame[j], pool)]
                bias_blame[j] += b             # the bias is added to the score, so it gets the same blame as the score
            for place, i in enumerate(clue):
                mine = pool_blame[place * SIZE:(place + 1) * SIZE]
                clue_blame[i] = [x + y for x, y in zip(clue_blame[i], mine)]
        if rounds in report_at:
            results[rounds] = (loss / total, 100 * right / total)
        if rounds == max(report_at):
            break
        for i in range(24):
            clue_cards[i] = [x - STEP * g / total for x, g in zip(clue_cards[i], clue_blame[i])]
            answer_cards[i] = [x - STEP * g / total for x, g in zip(answer_cards[i], answer_blame[i])]
            if use_bias:
                bias[i] -= STEP * bias_blame[i] / total
    return results, bias

AT = (25, 100, 400)
for seed in STARTS:
    print("random start %d" % seed)
    for use_bias in (False, True):
        results, bias = train(seed, use_bias, AT)
        print("  with bias:   " if use_bias else "  without bias:",
              "   ".join("%d rounds: loss %.3f, right %.1f" % ((k,) + results[k]) for k in AT))
    order = sorted(range(24), key=lambda j: -bias[j])
    name = {0: "space", 23: "new line"}
    print("  biggest bias:  ", ", ".join("%s %+.2f" % (name.get(j, alphabet[j]), bias[j]) for j in order[:4]))
    print("  smallest bias: ", ", ".join("%s %+.2f" % (name.get(j, alphabet[j]), bias[j]) for j in order[-4:]))
    print("  the bias of the space is %+.4f" % bias[0])
print("numbers that training changes: %d without bias, %d with bias" % (24 * 8 + 24 * 32, 24 * 8 + 24 * 32 + 24))
