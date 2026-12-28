"""Every letter has a card with a few numbers on it."""

from typing import Sequence
from .shapes import Grid, Vector

import operator, random

# The course's 24 letters, in the order the articles use. Pass letters=COURSE_LETTERS to get their exact numbers.
COURSE_LETTERS = " thecasonlidgrm.bfpuvwy\n"      # the letters in our files, one card each

def make_cards(r: random.Random, how_many: int, numbers_per_card: int) -> Grid:
    """Make new cards: each card is a short list of random numbers between -1 and 1.
    One card belongs to one letter. Training later changes these numbers.

    Args:
        r: a random number maker, random.Random(seed). The same seed gives the same cards
        how_many: how many cards, one for each letter
        numbers_per_card: how long each card is

    Returns:
        a list of cards

    Example:
        ```python
        import random
        from machine.cards import make_cards
        cards = make_cards(random.Random(42), 3, 2)
        len(cards), len(cards[0])         # → (3, 2)
        [[round(x, 3) for x in card] for card in cards]
        # → [[0.279, -0.95], [-0.45, -0.554], [0.473, 0.353]]
        ```
    """
    return [[r.uniform(-1, 1) for _ in range(numbers_per_card)] for _ in range(how_many)]

def pick_up_cards(cards: Grid, ids: Sequence[int]) -> Grid:
    """Take the cards with these numbers out of the pile, in this order.
    Every letter has a number: its place in the list of letters.

    Args:
        cards: all the cards
        ids: the places of the cards you want

    Returns:
        the picked cards

    Example:
        ```python
        from machine.cards import pick_up_cards
        letters = ["a", "b", "c"]
        cards = [[0.1, 0.2], [0.3, 0.4], [0.5, 0.6]]
        ids = [letters.index(ch) for ch in "cab"]
        ids                               # → [2, 0, 1]
        pick_up_cards(cards, ids)         # → [[0.5, 0.6], [0.1, 0.2], [0.3, 0.4]]
        ```
    """
    return [cards[i] for i in ids]

def new_card_random(seed: int, how_many_letters: int) -> random.Random:
    """A random number maker for cards that are added later, when a new letter turns up.
    It has its own start, made from the seed and how many letters there are already,
    so a new card is not a copy of an old one, and you get the same card every time.

    Args:
        seed: the machine's seed
        how_many_letters: how many letters have a card already

    Returns:
        a random.Random

    Example:
        ```python
        from machine.cards import new_card_random, make_cards
        r = new_card_random(42, 24)
        [round(x, 3) for x in make_cards(r, 1, 2)[0]]    # → [-0.55, -0.907]
        again = new_card_random(42, 24)
        [round(x, 3) for x in make_cards(again, 1, 2)[0]]    # → [-0.55, -0.907]
        one_more = new_card_random(42, 25)
        [round(x, 3) for x in make_cards(one_more, 1, 2)[0]]    # → [0.805, 0.008]
        ```
    """
    return random.Random((seed * 1009 + how_many_letters) % 2 ** 32)

def score_all(cards: Grid, pool: Vector) -> Vector:
    """Give every card a score against the pool: multiply the numbers in the same places, then add.
    A card that points the same way as the pool gets a high score.

    Args:
        cards: the answer cards, one for each letter
        pool: the clue boiled down to one list of numbers

    Returns:
        one score for each card

    Example:
        ```python
        from machine.cards import score_all
        cards = [[1.0, 0.0], [0.0, 1.0], [-1.0, -1.0]]
        score_all(cards, [2.0, 0.5])      # → [2.0, 0.5, -2.5]
        ```
    """
    return [sum(map(operator.mul, card, pool)) for card in cards]
