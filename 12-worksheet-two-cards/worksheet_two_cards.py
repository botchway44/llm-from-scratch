import math, random

# The same random start as in the articles: 24 clue cards and 24 answer cards, with 2 numbers
# each. We use 6 letters.
alphabet = " thecasonlidgrm.bfpuvwy\n"
random.seed(42)
all_clue = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]
all_answer = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]
LETTERS = "the cd"
clue_cards = {ch: all_clue[alphabet.index(ch)] for ch in LETTERS}
answer_cards = {ch: all_answer[alphabet.index(ch)] for ch in LETTERS}

# The clue, and the missing letter. The place of the hidden letter is not given to the machine.
QUESTIONS = [("the ", "c"), ("he d", "t")]
STEP = 1.5

def name(text):
    return text.replace(" ", "␣")

def show(title, values):
    print("  %-22s" % title, "  ".join("%7.3f" % (round(v, 3) + 0.0) for v in values))

def show_cards(title, table):
    print(title)
    for ch in LETTERS:
        show(name(ch), table[ch])

def guess(clue_cards, answer_cards, clue):
    pool = [sum(clue_cards[ch][i] for ch in clue) / len(clue) for i in (0, 1)]
    scores = [answer_cards[ch][0] * pool[0] + answer_cards[ch][1] * pool[1] for ch in LETTERS]
    e = [math.exp(s) for s in scores]
    shares = [x / sum(e) for x in e]
    return pool, scores, e, shares

def find_loss(clue_cards, answer_cards):
    losses = [-math.log(guess(clue_cards, answer_cards, clue)[3][LETTERS.index(right)]) for clue, right in QUESTIONS]
    return sum(losses) / len(losses)

def find_blame(clue_cards, answer_cards, clue, right, talk):
    pool, scores, e, shares = guess(clue_cards, answer_cards, clue)
    blame = [shares[k] - (1 if ch == right else 0) for k, ch in enumerate(LETTERS)]
    way1 = {ch: [blame[k] * pool[i] for i in (0, 1)] for k, ch in enumerate(LETTERS)}
    pool_blame = [sum(blame[k] * answer_cards[ch][i] for k, ch in enumerate(LETTERS)) for i in (0, 1)]
    way2 = [pool_blame[i] / len(clue) for i in (0, 1)]
    # Two cards for each letter: Way 1 goes to the answer cards, Way 2 to the clue cards.
    way2_cards = {ch: [way2[i] if ch in clue else 0 for i in (0, 1)] for ch in LETTERS}
    if talk:
        print("\nclue", name(clue), "-> right letter", right, "   (columns: t h e ␣ c d)")
        show("pool", pool)
        show("scores", scores)
        show("e^score", e)
        show("shares", shares)
        print("  total of e^score %.3f, loss %.3f" % (sum(e), -math.log(shares[LETTERS.index(right)])))
        show("blame of the letters", blame)
        show("pool blame", pool_blame)
        show("Way 2", way2)
        print("  Way 2 to the clue card, then Way 1 to the answer card:")
        for ch in LETTERS:
            show(name(ch), way2_cards[ch] + way1[ch])
    return way2_cards, way1

def one_round(clue_cards, answer_cards, talk=False):
    # Every question first, with the same cards.
    blames = [find_blame(clue_cards, answer_cards, clue, right, talk)
              for clue, right in QUESTIONS]
    # Then the average, and one change for every number.
    result = []
    for k, table in enumerate((clue_cards, answer_cards)):
        average = {ch: [(blames[0][k][ch][i] + blames[1][k][ch][i]) / 2 for i in (0, 1)]
                   for ch in LETTERS}
        new = {ch: [table[ch][i] - STEP * average[ch][i] for i in (0, 1)] for ch in LETTERS}
        result += [average, new]
    return result   # average blame and new cards for the clue table, then for the answer table

show_cards("starting clue cards", clue_cards)
show_cards("\nstarting answer cards", answer_cards)
start = clue_cards, answer_cards
for r in (1, 2):
    loss = find_loss(clue_cards, answer_cards)
    print("\n===== round", r, "=====   average loss before the change: %.3f" % loss)
    clue_blame, clue_cards, answer_blame, answer_cards = one_round(clue_cards, answer_cards, talk=True)
    show_cards("\naverage blame, clue cards", clue_blame)
    show_cards("\naverage blame, answer cards", answer_blame)
    show_cards("\nclue cards after round %d" % r, clue_cards)
    show_cards("\nanswer cards after round %d" % r, answer_cards)

print("\n===== check: guess again =====")
for clue, right in QUESTIONS:
    pool, scores, e, shares = guess(clue_cards, answer_cards, clue)
    print("clue", name(clue), "  share of %s: %.1f%%" % (right, 100 * shares[LETTERS.index(right)]))
    show("shares", shares)
print("average loss %.3f" % find_loss(clue_cards, answer_cards))

print("\n===== is the blame right? =====")
moved = {ch: list(start[1][ch]) for ch in LETTERS}
moved["t"][0] += 0.01   # number 1 on the answer card of t
print("calculated: 0.01 x blame    = %.5f" % (0.01 * one_round(*start)[2]["t"][0]))
print("measured: change of the loss = %.5f" % (find_loss(start[0], moved) - find_loss(*start)))

print("\n===== writing =====")
printed = [{ch: [round(x, 3) for x in table[ch]] for ch in LETTERS}
           for table in (clue_cards, answer_cards)]
for text in ("the ", "t"):
    random.seed(42)
    for step in range(5):
        shares = guess(*printed, text[-4:])[3]
        number, end = random.random(), 0
        for ch, share in zip(LETTERS, shares):
            end += share
            if number < end:
                break
        text += ch
        print("random number %.3f -> %s   text: %s" % (number, name(ch), name(text)))

print("\n===== keep training =====")
print("round   c in question 1   t in question 2   average loss")
clue_cards, answer_cards = start
last_wrong = 0
for r in range(401):
    shares = [guess(clue_cards, answer_cards, clue)[3] for clue, right in QUESTIONS]
    of_c, of_t = [100 * s[LETTERS.index(right)] for s, (clue, right) in zip(shares, QUESTIONS)]
    if of_c < 100 * max(shares[0]) or of_t < 100 * max(shares[1]):
        last_wrong = r
    if r in (0, 1, 2, 10, 100, 400):
        print("%5d   %14.1f%%   %14.1f%%   %12.3f" % (r, of_c, of_t, find_loss(clue_cards, answer_cards)))
    _, clue_cards, _, answer_cards = one_round(clue_cards, answer_cards)
print("the right letter has the biggest share in both questions from round", last_wrong + 1)
