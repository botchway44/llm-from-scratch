import math, random

# The same random start as in the articles: 24 cards with 2 numbers each. We use 6 of them.
alphabet = " thecasonlidgrm.bfpuvwy\n"
random.seed(42)
all_cards = [[random.uniform(-1, 1) for _ in range(2)] for _ in alphabet]
LETTERS = "the cd"
cards = {ch: all_cards[alphabet.index(ch)] for ch in LETTERS}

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

def guess(cards, clue):
    pool = [sum(cards[ch][i] for ch in clue) / len(clue) for i in (0, 1)]
    scores = [cards[ch][0] * pool[0] + cards[ch][1] * pool[1] for ch in LETTERS]
    e = [math.exp(s) for s in scores]
    shares = [x / sum(e) for x in e]
    return pool, scores, e, shares

def find_loss(cards):
    losses = [-math.log(guess(cards, clue)[3][LETTERS.index(right)]) for clue, right in QUESTIONS]
    return sum(losses) / len(losses)

def find_blame(cards, clue, right, talk):
    pool, scores, e, shares = guess(cards, clue)
    blame = [shares[k] - (1 if ch == right else 0) for k, ch in enumerate(LETTERS)]
    way1 = {ch: [blame[k] * pool[i] for i in (0, 1)] for k, ch in enumerate(LETTERS)}
    pool_blame = [sum(blame[k] * cards[ch][i] for k, ch in enumerate(LETTERS)) for i in (0, 1)]
    way2 = [pool_blame[i] / len(clue) for i in (0, 1)]
    # One card for each letter, so both ways go to the same card.
    both = {ch: [way1[ch][i] + (way2[i] if ch in clue else 0) for i in (0, 1)] for ch in LETTERS}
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
        print("  Way 1, then Way 1 + Way 2:")
        for ch in LETTERS:
            show(name(ch), way1[ch] + both[ch])
    return both

def one_round(cards, talk=False):
    # Every question first, with the same cards.
    blames = [find_blame(cards, clue, right, talk) for clue, right in QUESTIONS]
    # Then the average, and one change for every number.
    average = {ch: [(blames[0][ch][i] + blames[1][ch][i]) / 2 for i in (0, 1)] for ch in LETTERS}
    new = {ch: [cards[ch][i] - STEP * average[ch][i] for i in (0, 1)] for ch in LETTERS}
    return average, new

show_cards("starting cards", cards)
start = cards
for r in (1, 2):
    print("\n===== round", r, "=====   average loss before the change: %.3f" % find_loss(cards))
    average, cards = one_round(cards, talk=True)
    show_cards("\naverage blame", average)
    show_cards("\ncards after round %d" % r, cards)

print("\n===== check: guess again =====")
for clue, right in QUESTIONS:
    pool, scores, e, shares = guess(cards, clue)
    print("clue", name(clue), "  share of %s: %.1f%%" % (right, 100 * shares[LETTERS.index(right)]))
    show("shares", shares)
print("average loss %.3f" % find_loss(cards))

print("\n===== is the blame right? =====")
moved = {ch: list(start[ch]) for ch in LETTERS}
moved["t"][0] += 0.01
print("calculated: 0.01 x blame    = %.5f" % (0.01 * one_round(start)[0]["t"][0]))
print("measured: change of the loss = %.5f" % (find_loss(moved) - find_loss(start)))

print("\n===== writing =====")
printed = {ch: [round(x, 3) for x in cards[ch]] for ch in LETTERS}
for text in ("the ", "t"):
    random.seed(42)
    for step in range(5):
        shares = guess(printed, text[-4:])[3]
        number, end = random.random(), 0
        for ch, share in zip(LETTERS, shares):
            end += share
            if number < end:
                break
        text += ch
        print("random number %.3f -> %s   text: %s" % (number, name(ch), name(text)))

print("\n===== keep training =====")
print("round   c in question 1   t in question 2   average loss")
cards = start
last_wrong = 0
for r in range(401):
    shares = [guess(cards, clue)[3] for clue, right in QUESTIONS]
    of_c, of_t = [100 * s[LETTERS.index(right)] for s, (clue, right) in zip(shares, QUESTIONS)]
    if of_c < 100 * max(shares[0]) or of_t < 100 * max(shares[1]):
        last_wrong = r
    if r in (0, 1, 2, 10, 100, 400):
        print("%5d   %14.1f%%   %14.1f%%   %12.3f" % (r, of_c, of_t, find_loss(cards)))
    cards = one_round(cards)[1]
print("the right letter has the biggest share in both questions from round", last_wrong + 1)
