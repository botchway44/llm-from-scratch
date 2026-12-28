# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-introduction
from machine import *

text = read_text("data.txt")

machine = Machine(Kinds.COUNTING)     # it looks at one letter
machine.train(text)                   # read the text once, and count which letter came next

machine.explain("t")                  # the counts after 't', the biggest first

# Three ways to choose the next letter. Each one starts at 't' and adds 30 letters.
print("most common:", repr(machine.write("t", 30)))
print("weighted:   ", repr(machine.write("t", 30, temperature=1)))
print("pure random:", repr(machine.write("t", 30, temperature=1000)))
