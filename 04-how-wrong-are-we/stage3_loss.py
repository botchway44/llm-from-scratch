# The article that explains this code: https://ebotwe.dev/writing/llm-from-scratch-how-wrong-are-we
import math
from machine import *

machine = Machine(Kinds.AVERAGE, lookback=4, letters=COURSE_LETTERS)     # the cards of Stage 2; lookback=4: a clue is 4 letters
questions = machine.generate_questions(read_text("data.txt"))

# how_wrong is the loss of one question: -ln(share of the right letter)
print("the␣ -> c:", round(machine.how_wrong("the ", "c"), 2))

# average_loss does the same for every question, and takes the average
print("average over all", len(questions), "questions:", round(machine.average_loss(questions), 3))

print("a blind guess (24 equal shares):", round(-math.log(1 / 24), 3))
