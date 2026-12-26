import math, random

# The machine of "Keep the order": 24 letters. Every letter has a clue card with 8 numbers and
# an answer card with 32 numbers. The random start is the same as in the articles.
ALPHABET = " thecasonlidgrm.bfpuvwy\n"
random.seed(42)
start_clue = [[random.uniform(-1, 1) for _ in range(8)] for _ in ALPHABET]
start_answer = [[random.uniform(-1, 1) for _ in range(32)] for _ in ALPHABET]

QUESTIONS = [("the ", "c"), (" the", " ")]
HAND_STEP = 0.2    # for our two questions
REAL_STEP = 1.5    # for the real training with 405 questions

# Change False to True to print every small multiplication too. That is more than 10,000 numbers.
EVERYTHING = False

def name(text):
    return text.replace(" ", "␣").replace("\n", "↵")

def show(title, values, digits=3):
    print("  %-20s" % title, " ".join("%7.*f" % (digits, round(v, digits) + 0.0) for v in values))

def show_cards(title, table):
    print("\n" + title)
    for ch, card in zip(ALPHABET, table):
        show(name(ch), card)

def guess(clue_cards, answer_cards, clue):
    # Join the four clue cards: 8 + 8 + 8 + 8 = 32 numbers.
    pool = [x for ch in clue for x in clue_cards[ALPHABET.index(ch)]]
    scores = [sum(a * p for a, p in zip(card, pool)) for card in answer_cards]
    e = [math.exp(s) for s in scores]
    total = sum(e)
    return pool, scores, e, [x / total for x in e]

def find_loss(clue_cards, answer_cards):
    losses = [-math.log(guess(clue_cards, answer_cards, clue)[3][ALPHABET.index(right)])
              for clue, right in QUESTIONS]
    return sum(losses) / len(losses)

def show_guess(clue_cards, answer_cards, clue):
    pool, scores, e, shares = guess(clue_cards, answer_cards, clue)
    show("pool", pool)
    if EVERYTHING:
        for ch, card in zip(ALPHABET, answer_cards):
            show(name(ch) + " card x pool", [a * p for a, p in zip(card, pool)])
    print("  letter    score      e^score    share")
    for ch, s, x, share in zip(ALPHABET, scores, e, shares):
        print("  %-3s %11.4f %12.3f %8.4f" % (name(ch), s, x, share))
    print("  total of e^score: %.3f" % sum(e))

def find_blame(clue_cards, answer_cards, clue, right, talk=False):
    pool, scores, e, shares = guess(clue_cards, answer_cards, clue)
    blame = [share - (1 if ch == right else 0) for ch, share in zip(ALPHABET, shares)]
    # Way 1: the blame of the letter x the pool, for its answer card.
    way1 = [[b * p for p in pool] for b in blame]
    # The blame of every pool place: a part from each of the 24 letters, added.
    pool_blame = [sum(b * card[d] for b, card in zip(blame, answer_cards)) for d in range(32)]
    # Way 2: each clue card takes the pool blame of the 8 places that it filled.
    way2 = [[0.0] * 8 for _ in ALPHABET]
    for place, ch in enumerate(clue):
        i = ALPHABET.index(ch)
        way2[i] = [x + y for x, y in zip(way2[i], pool_blame[place * 8:place * 8 + 8])]
    if talk:
        print("\nclue %s -> right letter %s" % (name(clue), name(right)))
        show_guess(clue_cards, answer_cards, clue)
        print("  loss: %.3f" % -math.log(shares[ALPHABET.index(right)]))
        show("blame of 24 letters", blame, 4)
        if EVERYTHING:
            for ch, line in zip(ALPHABET, way1):
                show("Way 1, card of " + name(ch), line)
            for ch, b, card in zip(ALPHABET, blame, answer_cards):
                show("blame x card of " + name(ch), [b * x for x in card])
        show("pool blame", pool_blame)
    return way2, way1

def one_round(clue_cards, answer_cards, talk=False, step=HAND_STEP):
    # Both questions first, with the same cards. Then the average, and one change.
    first, second = [find_blame(clue_cards, answer_cards, clue, right, talk) for clue, right in QUESTIONS]
    result = []
    for k, table in enumerate((clue_cards, answer_cards)):
        average = [[(a + b) / 2 for a, b in zip(x, y)] for x, y in zip(first[k], second[k])]
        new = [[old - step * b for old, b in zip(card, line)] for card, line in zip(table, average)]
        result += [average, new]
    return result    # average blame and new cards: first for the clue cards, then for the answer cards

def write(clue_cards, answer_cards, text, steps=5):
    random.seed(42)
    for _ in range(steps):
        shares = guess(clue_cards, answer_cards, text[-4:])[3]
        number, end = random.random(), 0
        for ch, share in zip(ALPHABET, shares):
            end += share
            if number < end:
                break
        print("  %s   random number %.3f -> %s" % (name(text[-4:]), number, name(ch)))
        text += ch
    print("  text:", name(text))

def train_on_the_file(rounds=400):
    """The real training: all 405 questions of the cat file in every round."""
    text = open("data/data.txt").read()
    total = len(text) - 4
    # Questions with the same clue are worked out once. This only saves time.
    groups = {}
    for i in range(total):
        answers = groups.setdefault(text[i:i + 4], [0] * 24)
        answers[ALPHABET.index(text[i + 4])] += 1
    clue_cards, answer_cards = [list(c) for c in start_clue], [list(c) for c in start_answer]
    times = float.__mul__
    print("round    loss   right of 405   share of c after the␣   share of ␣ after ␣the")
    for r in range(rounds + 1):
        loss, right = 0.0, 0
        clue_blame = [[0.0] * 8 for _ in ALPHABET]
        answer_blame = [[0.0] * 32 for _ in ALPHABET]
        for clue, answers in groups.items():
            n = sum(answers)
            pool, scores, e, shares = guess(clue_cards, answer_cards, clue)
            loss -= sum(k * math.log(share) for k, share in zip(answers, shares) if k)
            right += answers[shares.index(max(shares))]
            blame = [share * n - k for share, k in zip(shares, answers)]
            pool_blame = [sum(map(times, blame, column)) for column in zip(*answer_cards)]
            for j, b in enumerate(blame):
                answer_blame[j] = [x + b * p for x, p in zip(answer_blame[j], pool)]
            for place, ch in enumerate(clue):
                i = ALPHABET.index(ch)
                clue_blame[i] = [x + y for x, y in zip(clue_blame[i], pool_blame[place * 8:place * 8 + 8])]
        if r in (0, 1, 2, 10, 50, 100, 200, 300, 400):
            shares = [guess(clue_cards, answer_cards, clue)[3][ALPHABET.index(ch)] for clue, ch in QUESTIONS]
            print("%5d  %6.3f  %4d (%3.0f%%)  %13.1f%%  %22.1f%%"
                  % (r, loss / total, right, 100 * right / total, 100 * shares[0], 100 * shares[1]))
        if r == rounds:
            return clue_cards, answer_cards
        for cards, blames in ((clue_cards, clue_blame), (answer_cards, answer_blame)):
            for i in range(24):
                cards[i] = [x - REAL_STEP * b / total for x, b in zip(cards[i], blames[i])]

if __name__ == "__main__":
    show_cards("starting clue cards", start_clue)
    show_cards("starting answer cards", start_answer)
    clue_cards, answer_cards = start_clue, start_answer
    for r in (1, 2):
        print("\n===== round %d =====   average loss before the change: %.3f" % (r, find_loss(clue_cards, answer_cards)))
        clue_blame, clue_cards, answer_blame, answer_cards = one_round(clue_cards, answer_cards, talk=True)
        if EVERYTHING:
            show_cards("average blame, clue cards", clue_blame)
            show_cards("average blame, answer cards", answer_blame)
        show_cards("clue cards after round %d" % r, clue_cards)
        show_cards("answer cards after round %d" % r, answer_cards)

    print("\n===== check: guess again =====")
    for clue, right in QUESTIONS:
        print("\nclue", name(clue), "  right letter", name(right))
        show_guess(clue_cards, answer_cards, clue)
    print("average loss %.3f" % find_loss(clue_cards, answer_cards))

    print("\n===== is the blame right? =====")
    c = ALPHABET.index("c")
    moved = [list(card) for card in start_answer]
    moved[c][0] += 0.01    # number 1 on the answer card of c
    print("calculated: blame x 0.01    = %.6f" % (one_round(start_clue, start_answer)[2][c][0] * 0.01))
    print("measured: change of the loss = %.6f" % (find_loss(start_clue, moved) - find_loss(start_clue, start_answer)))

    print("\n===== writing, with the cards after our two rounds =====")
    write(clue_cards, answer_cards, "the ")

    print("\n===== keep training, with the same two questions =====")
    print("round   c after the␣   ␣ after ␣the   average loss")
    more = start_clue, start_answer
    for r in range(101):
        if r in (0, 1, 2, 3, 10, 100):
            shares = [guess(*more, clue)[3][ALPHABET.index(right)] for clue, right in QUESTIONS]
            print("%5d  %11.1f%%  %12.1f%%  %13.3f" % (r, 100 * shares[0], 100 * shares[1], find_loss(*more)))
        _, clue2, _, answer2 = one_round(*more)
        more = clue2, answer2
    _, clue2, _, answer2 = one_round(start_clue, start_answer, step=REAL_STEP)
    shares = [guess(clue2, answer2, clue)[3][ALPHABET.index(right)] for clue, right in QUESTIONS]
    print("one round with step size 1.5: %.2f%% and %.2f%%" % (100 * shares[0], 100 * shares[1]))

    print("\n===== real training: 405 questions, 400 rounds =====")
    clue_cards, answer_cards = train_on_the_file()
    show_cards("trained clue cards", clue_cards)
    show_cards("trained answer cards", answer_cards)
    for clue, right in QUESTIONS:
        print("\nclue", name(clue))
        show_guess(clue_cards, answer_cards, clue)

    print("\n===== writing, with the trained cards =====")
    write(clue_cards, answer_cards, "the ")
