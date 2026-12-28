# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-numbers
import sys
sys.path.insert(0, sys.path[0] + "/..")     # so that Python finds our library, the folder machine

from machine import *

# The machine keeps one list of letters. A letter's place in this list is its ID.
machine = Machine(letters=COURSE_LETTERS)

def encode(text):
    return [machine.letters.index(ch) for ch in text]

def decode(ids):
    return "".join(machine.letters[i] for i in ids)

ids = encode("the cat sat on the mat.")
print(ids[:20])       # text -> numbers
print(decode(ids))    # numbers -> text
print({ch: i for i, ch in enumerate(machine.letters)})    # the full map

print(encode(read_text("data.txt")))                 # the whole file as numbers
