"""The average machine."""

from typing import List, Sequence, Tuple
from ..shapes import Grid, Vector

from ..text import split_letters
from .card_machine import CardBrain

class Brain(CardBrain):
    """The average machine: the clue's cards are averaged, so their order does not count.

    Example:
        ```python
        m = Machine(Kinds.AVERAGE, letters=COURSE_LETTERS)
        m.brain.pool("eht ") == m.brain.pool("the ")    # → True
        ```
    """
    DEFAULTS = {"lookback": 4, "numbers_per_card": 2, "cards_per_letter": 1, "seed": 42}
    POOLING, POOLED = "average", "the average of the cards"

    def width(self) -> int:                                # how many numbers the pool has
        """How many numbers an answer card has: the same as a clue card.

        Returns:
            a count

        Example:
            ```python
            Machine(Kinds.AVERAGE, numbers_per_card=2, letters="ab").brain.width()    # → 2
            ```
        """
        return self.m.numbers_per_card

    def fit(self, clue: str) -> List[str]:
        """The letters the machine reads: the last few, as many as lookback.

        Args:
            clue: some letters

        Returns:
            a list of letters

        Example:
            ```python
            m = Machine(Kinds.AVERAGE, letters="abcdefgh")
            m.brain.fit("abcdefgh")           # → ['e', 'f', 'g', 'h']
            m.brain.fit("ab")                 # → ['a', 'b']
            ```
        """
        return split_letters(clue)[-self.m.lookback:]

    def key(self, ids: Sequence[int]) -> Tuple[int, ...]:                             # the order makes no difference here
        """What makes two clues the same to this machine: the same cards, in any order.

        Args:
            ids: card places

        Returns:
            a key

        Example:
            ```python
            m = Machine(Kinds.AVERAGE, letters="abc")
            m.brain.key([2, 0, 1])            # → (0, 1, 2)
            m.brain.key([2, 0, 1]) == m.brain.key([0, 1, 2])    # → True
            ```
        """
        return tuple(sorted(ids))

    def make_pool(self, picked: Grid) -> Vector:
        """Average the cards, place by place.

        Args:
            picked: the clue's cards

        Returns:
            the pool

        Example:
            ```python
            m = Machine(Kinds.AVERAGE, letters="ab")
            m.brain.make_pool([[1.0, 10.0], [3.0, 20.0]])    # → [2.0, 15.0]
            ```
        """
        return [sum(numbers) / len(picked) for numbers in zip(*picked)]

    def send_back(self, pool_blame: Vector, place: int, how_many: int) -> Vector:
        """Hand one card its part of the pool's blame: an equal slice, because it was one of several averaged.

        Args:
            pool_blame: the blame of the pool
            place: which card of the clue
            how_many: how many cards were averaged

        Returns:
            the blame for that card

        Example:
            ```python
            m = Machine(Kinds.AVERAGE, letters="ab")
            m.brain.send_back([0.8, -0.4], 0, 4)    # → [0.2, -0.1]
            ```
        """
        return [b / how_many for b in pool_blame]   # each card was one part of the average
