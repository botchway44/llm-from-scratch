# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-numbers
# Stage 1: turn text into numbers, and numbers back into text.
#
# What you will see when you run it:
#   Each character gets a number, and the numbers turn back into the same text:
#     the cat   ->   1, 2, 3, 0, 4, 5, 1

from pathlib import Path

# Find data/data.txt no matter where you run the script from.
# __file__ is this script, and parents[1] is the repository folder.
DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "data.txt"

# Step 1: our alphabet, written as one string of characters.
# The first character is a space, so the space gets ID 0.
# The next character, 't', gets ID 1, then 'h' gets ID 2, and so on.
# The position of a character in this string is its ID.
# The last character, \n, is the 'new line' (what Enter types).
# Our data file uses 24 different characters in total.
alphabet = " thecasonlidgrm.bfpuvwy\n"

# Step 2: build a dictionary that goes from a character to its ID.
# A dictionary is a lookup table: give it a key, get back a value.
# enumerate(alphabet) walks through the string and hands us two things
# at a time: the position (i) and the character (ch).
# So this line builds: {' ': 0, 't': 1, 'h': 2, ...}
to_id = {ch: i for i, ch in enumerate(alphabet)}

# Step 3: build the same table the other way round, from ID to character.
# We flip every pair, so {' ': 0, 't': 1, ...} becomes {0: ' ', 1: 't', ...}
id_to = {i: ch for ch, i in to_id.items()}

# encode: turn text into a list of numbers.
def encode(text):
    # Go through the text one character at a time and look up each
    # character's ID. The lower() makes everything small letters first,
    # so 'The' and 'the' give the same numbers.
    return [to_id[ch] for ch in text.lower()]

# decode: turn a list of numbers back into text.
def decode(ids):
    # Look up the character for each number, then join them all
    # together into one piece of text.
    return "".join(id_to[i] for i in ids)

# Try it on a short sentence.
text = "the cat sat on the mat."
ids = encode(text)      # text -> numbers
print(ids[:20])         # show the first 20 numbers
print(decode(ids))      # numbers -> text, which gives our sentence back
print(to_id)            # the full map: every character and its ID

# The first 50 characters of our real data file, as numbers.
with open(DATA_FILE) as f:
    data = f.read()
print()
print(repr(data[:50]))
print(encode(data[:50]))

# Our alphabet only has 24 characters, so the data file must only use those.
# This check tells you which characters are missing, instead of crashing.
missing = sorted(set(data) - set(alphabet))
if missing:
    print("These characters are not in our alphabet yet:", missing)
else:
    # Every character is in the alphabet, so the WHOLE file becomes numbers.
    print()
    print("The whole file as numbers:")
    print(encode(data))
