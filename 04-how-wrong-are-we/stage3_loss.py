# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-how-wrong-are-we
# Measure how wrong the machine is. The number we get is called the loss.
# Smaller is better. The cards are still random, so the loss is large.
#
# What you will see when you run it:
#   average over all 405 questions: 3.162
#   a blind guess (24 equal shares): 3.178
#   A question is 4 letters and the letter after them.

import math, random
from pathlib import Path

# Find data/data.txt no matter where you run the script from.
DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "data.txt"

alphabet = " thecasonlidgrm.bfpuvwy\n"
to_id = {ch: i for i, ch in enumerate(alphabet)}

# Our file, cut into practice questions: 4 letters in, the next letter is the answer.
data = open(DATA_FILE).read()
questions = [(data[i:i + 4], data[i + 4]) for i in range(len(data) - 4)]

# The same cabinet as Stage 2: two random numbers on every card.
random.seed(42)
cards = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]

def predict(clue):
    ids = [to_id[ch] for ch in clue]
    pool = [sum(cards[i][d] for i in ids) / len(ids) for d in range(2)]
    scores = [sum(p * c for p, c in zip(pool, card)) for card in cards]
    e = [math.exp(s) for s in scores]
    return [x / sum(e) for x in e]

# The loss: how much share did the model give the right letter?
def loss(clue, answer):
    share = predict(clue)[to_id[answer]]
    return -math.log(share)

print("the␣ -> c:", round(loss("the ", "c"), 2))

average = sum(loss(c, a) for c, a in questions) / len(questions)
print(f"average over all {len(questions)} questions:", round(average, 3))
print("a blind guess (24 equal shares):", round(math.log(24), 3))
