# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-changing-the-numbers
# Change the numbers against their blame, so the loss goes down. This is called training.
#
# What you will see when you run it:
#   round 0: average loss 3.162
#   round 100: average loss 2.737
#   The catch: the machine still guesses a space for 404 of the 405 questions.

import math, random
from collections import Counter
from pathlib import Path

# Find data/data.txt no matter where you run the script from.
DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "data.txt"

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}

# Our file, cut into practice questions: 4 letters in, the next letter is the answer.
data = open(DATA_FILE).read()
questions = [(data[i:i + 4], data[i + 4]) for i in range(len(data) - 4)]

# The same cabinet as before: two random numbers on every card.
random.seed(42)
cards = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]

def run(clue, answer):
    """Run the machine on one question. Return the loss, the share of every letter, and the blame on every card number."""
    ids = [to_id[ch] for ch in clue]
    y = to_id[answer]
    pool = [sum(cards[i][d] for i in ids) / len(ids) for d in range(2)]
    scores = [c[0] * pool[0] + c[1] * pool[1] for c in cards]
    e = [math.exp(s) for s in scores]
    shares = [x / sum(e) for x in e]
    blame = [shares[j] - (1 if j == y else 0) for j in range(24)]
    pool_blame = [sum(blame[j] * cards[j][d] for j in range(24)) for d in range(2)]
    # Way 1 (as an answer) + Way 2 (as part of the clue), for every card number.
    card_blame = [[blame[i] * pool[d] + ids.count(i) * pool_blame[d] / len(ids) for d in range(2)] for i in range(24)]
    return -math.log(shares[y]), shares, card_blame

def average_loss():
    return sum(run(c, a)[0] for c, a in questions) / len(questions)

# Part 1: one step, on one question.
STEP = 0.5   # how far we move a number for each unit of blame
loss, shares, blame = run("the ", "c")
# A second question from the file, "the mat". We look at it before and after the step.
loss_m, shares_m, blame_m = run("the ", "m")
print("before: loss", round(loss, 4), "| share of c", round(shares[to_id["c"]] * 100, 2), "%")
print("the 't' card, number 1 before:", round(cards[to_id["t"]][0], 3), "| blame:", round(blame[to_id["t"]][0], 3))
for i in range(24):
    for d in range(2):
        cards[i][d] -= STEP * blame[i][d]
loss, shares, _ = run("the ", "c")
print("the 't' card, number 1 after: ", round(cards[to_id["t"]][0], 3))
print("after:  loss", round(loss, 4), "| share of c", round(shares[to_id["c"]] * 100, 2), "%")

# The second question: the step was not made for it.
loss_m2, shares_m2, _ = run("the ", "m")
print("second question, answer 'm': blame on 't' number 1:", round(blame_m[to_id["t"]][0], 3))
print("second question before: loss", round(loss_m, 3), "| share of m", round(shares_m[to_id["m"]] * 100, 2), "%")
print("second question after:  loss", round(loss_m2, 3), "| share of m", round(shares_m2[to_id["m"]] * 100, 2), "%")

# Part 2: start again, and train on all questions. Each round:
# add up the blame from every question, then move every number one step against it.
random.seed(42)
cards = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]
print()
print("round 0: average loss", round(average_loss(), 3))
ROUNDS = 100   # we also ran 400 rounds on our own computer: the loss reached 2.692
for r in range(1, ROUNDS + 1):
    total = [[0.0, 0.0] for _ in range(24)]
    for clue, answer in questions:
        blame = run(clue, answer)[2]
        for i in range(24):
            total[i][0] += blame[i][0]
            total[i][1] += blame[i][1]
    if r == 1:
        for letter in "ct":
            k = to_id[letter]
            for d in range(2):
                avg = total[k][d] / len(questions)
                print("round 1,", letter, "card, number", d + 1, ": sum", round(total[k][d], 2), "| average", round(avg, 4), "| change", round(-STEP * avg, 4), "| old", round(cards[k][d], 4), "| new", round(cards[k][d] - STEP * avg, 4))
    for i in range(24):
        for d in range(2):
            cards[i][d] -= STEP * total[i][d] / len(questions)
    if r in (1, 10, 25, 50, 100):
        print("round", r, ": average loss", round(average_loss(), 3))

# Part 3: what did it learn?
counts = Counter(a for _, a in questions)
n = len(questions)
print()
print("loss of just counting letters:", round(-sum(v / n * math.log(v / n) for v in counts.values()), 3))
guesses = Counter()
right = 0
for clue, answer in questions:
    shares = run(clue, answer)[1]
    g = alphabet[shares.index(max(shares))]
    guesses[g] += 1
    right += g == answer
print("right guesses:", right, "of", n)
print("most common guesses:", [(("space" if g == " " else g), k) for g, k in guesses.most_common(3)])
shares = run("the ", "c")[1]
top = sorted(range(24), key=lambda i: -shares[i])[:3]
print("for 'the␣':", [(("space" if alphabet[i] == " " else alphabet[i]), round(shares[i] * 100, 1)) for i in top], "| c:", round(shares[to_id["c"]] * 100, 2), "%")
