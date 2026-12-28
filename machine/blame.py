"""How wrong were we, and which numbers are to blame?"""

from typing import List, Tuple
from .shapes import Grid, Group, Vector
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .kinds.card_machine import CardBrain

import math, operator
from .cards import score_all
from .shares import turn_into_shares, biggest

def how_wrong(shares: Vector, right: int) -> float:
    """How wrong one guess was (the loss). 0 is perfect; the less share the right answer got, the bigger.

    Args:
        shares: the share of every letter
        right: the place of the right letter

    Returns:
        the loss

    Example:
        ```python
        from machine.blame import how_wrong
        round(how_wrong([0.9, 0.1], 0), 3)    # → 0.105
        round(how_wrong([0.9, 0.1], 1), 3)    # → 2.303
        round(how_wrong([0.5, 0.5], 0), 3)    # → 0.693
        ```
    """
    return -math.log(shares[right] + 1e-300)

def empty_pile(cards: Grid) -> Grid:
    """A pile of zeros the same shape as the cards, ready to add blame into.

    Args:
        cards: a list of cards

    Returns:
        the same shape, all 0.0

    Example:
        ```python
        from machine.blame import empty_pile
        empty_pile([[0.3, -0.8], [0.5, 0.1]])    # → [[0.0, 0.0], [0.0, 0.0]]
        ```
    """
    return [[0.0] * len(card) for card in cards]

def add_up_blame(kind: "CardBrain", clue_cards: Grid, answer_cards: Grid, groups: List[Group]) -> Tuple[Grid, Grid, float, int]:
    """Ask every question, and add up how much each number on each card is to blame for the mistakes.
    It also adds up the loss and counts the right guesses. No card is changed here.

    Args:
        kind: the machine's inside (machine.brain), which knows how to make a pool
        clue_cards: the cards read for clues
        answer_cards: the cards scored for answers (the same list on a one-card machine)
        groups: what machine.brain.groups(questions) gives

    Returns:
        blame for the clue cards, blame for the answer cards, total loss, number right

    Example:
        ```python
        from machine.blame import add_up_blame
        m = Machine(letters=COURSE_LETTERS)
        groups = m.brain.groups([("the ", "c")])
        clue_pile, answer_pile, loss, right = add_up_blame(m.brain, m.brain.cards, m.brain.answers, groups)
        round(loss, 3), right             # → (2.926, 0)
        [round(x, 3) for x in clue_pile[COURSE_LETTERS.index("t")]]    # → [0.076, 0.123]
        ```
    """
    clue_pile = empty_pile(clue_cards)
    answer_pile = clue_pile if answer_cards is clue_cards else empty_pile(answer_cards)
    loss, right = 0.0, 0
    for ids, answers in groups:
        n = sum(answers.values())
        pool = kind.make_pool([clue_cards[i] for i in ids])
        shares = turn_into_shares(score_all(answer_cards, pool))
        for answer, count in answers.items():
            loss += count * how_wrong(shares, answer)
        right += answers.get(biggest(shares), 0)
        # each letter's share, and take away 1 for every time it was the right answer
        blame = [shares[j] * n - answers.get(j, 0) for j in range(len(shares))]
        pool_blame = [sum(map(operator.mul, blame, column)) for column in zip(*answer_cards)]
        for j, b in enumerate(blame):                   # Way 1: the card as an answer
            answer_pile[j] = [x + b * y for x, y in zip(answer_pile[j], pool)]
        for place, i in enumerate(ids):                 # Way 2: the card as part of the clue
            mine = kind.send_back(pool_blame, place, len(ids))
            clue_pile[i] = [x + y for x, y in zip(clue_pile[i], mine)]
    return clue_pile, answer_pile, loss, right
