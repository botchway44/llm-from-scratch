# Stage 0: the dumbest next-token predictor.
# We read the text once and count which letter comes after which.
# Then we use those counts to write new text.

from collections import Counter, defaultdict
from pathlib import Path

# Find data/data.txt no matter where you run the script from.
# __file__ is this script, and parents[2] is the repository folder.
DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "data.txt"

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

# Generate text: start with 't' and always pick the most common next letter.
letter = "t"
output = letter
for _ in range(30):
    letter = after[letter].most_common(1)[0][0]
    output += letter

print()
print(output)
