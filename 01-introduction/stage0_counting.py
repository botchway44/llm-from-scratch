# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-introduction
# Stage 0: the simplest way to guess the next letter.
# We read the text once and count which letter comes after which.
# Then we use those counts to write new text.
#
# What you will see when you run it:
#   letter -> most common next letter, then text that gets stuck:
#     the the the the the the the the

import random
from collections import Counter, defaultdict
from pathlib import Path

# Freeze the random choices, so you get the same text as the article.
random.seed(42)

# How to choose the next letter. Change this line, run the script, and compare the text:
#   "most_common"  always the top letter (it gets stuck in a loop)
#   "weighted"     random, but common letters are picked more often
#   "random"       any letter that ever followed, all equally likely
STRATEGY = "most_common"

# Find data/data.txt no matter where you run the script from.
# __file__ is this script, and parents[1] is the repository folder.
DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "data.txt"

# Read our tiny training text.
with open(DATA_FILE) as f:
    text = f.read()

# For every letter, keep a tally of the letters that followed it.
# after["t"] might end up as {"h": 7, " ": 4, ".": 3}
after = defaultdict(Counter)

# zip(text, text[1:]) walks through the text two letters at a time:
# (first, second), (second, third), and so on.
for current, following in zip(text, text[1:]):
    after[current][following] += 1

# Show the table: for each letter, the letter that usually comes next.
print("letter -> most common next letter")
for letter in "the ":
    best = after[letter].most_common(1)[0][0]
    print(f"{letter!r} -> {best!r}")

# Generate text: start with 't' and pick each next letter with the chosen strategy.
letter = "t"
output = letter
for _ in range(30):
    options = after[letter]
    if STRATEGY == "most_common":
        letter = options.most_common(1)[0][0]
    elif STRATEGY == "weighted":
        letter = random.choices(list(options), weights=options.values())[0]
    else:
        letter = random.choice(list(options))
    output += letter

print()
print(output)
