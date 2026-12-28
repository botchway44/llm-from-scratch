"""The joined machine."""

from typing import List, Sequence, Tuple
from ..errors import MachineError
from ..shapes import Grid, Vector

from ..text import split_letters
from .card_machine import CardBrain

class Brain(CardBrain):
    """The joined machine: the clue's cards are placed end to end, so their order counts.

    Example:
        ```python
        m = Machine(Kinds.JOINED, letters=COURSE_LETTERS)
        m.brain.pool("eht ") == m.brain.pool("the ")    # → False
        ```
    """
    DEFAULTS = {"lookback": 4, "numbers_per_card": 8, "cards_per_letter": 2, "seed": 42}
    POOLING, POOLED = "join", "the cards joined in order"

    def width(self) -> int:
        """How many numbers an answer card has: enough to face all the clue's cards at once.

        Returns:
            a count

        Example:
            ```python
            Machine(Kinds.JOINED, lookback=4, numbers_per_card=8, letters="ab").brain.width()    # → 32
            ```
        """
        return self.m.numbers_per_card * self.m.lookback

    def fit(self, clue: str) -> List[str]:                            # a short clue gets spaces in front
        """The last few letters, as many as lookback. A short clue gets spaces in front, so every place is filled.

        Args:
            clue: some letters

        Returns:
            exactly lookback letters

        Example:
            ```python
            m = Machine(Kinds.JOINED, letters=COURSE_LETTERS)
            m.brain.fit("at the ")            # → ['t', 'h', 'e', ' ']
            m.brain.fit("a")                  # → [' ', ' ', ' ', 'a']
            ```
        """
        last = split_letters(clue)[-self.m.lookback:]
        if len(last) < self.m.lookback and " " not in self.m.letters:
            raise MachineError("Give me at least %d letters. I have no space card to fill in a shorter clue." % self.m.lookback)
        return [" "] * (self.m.lookback - len(last)) + last

    def key(self, ids: Sequence[int]) -> Tuple[int, ...]:
        """What makes two clues the same to this machine: the same cards in the same order.

        Args:
            ids: card places

        Returns:
            a key

        Example:
            ```python
            m = Machine(Kinds.JOINED, letters="abc")
            m.brain.key([2, 0, 1])            # → (2, 0, 1)
            m.brain.key([2, 0, 1]) == m.brain.key([0, 1, 2])    # → False
            ```
        """
        return tuple(ids)

    def make_pool(self, picked: Grid) -> Vector:
        """Put the cards end to end.

        Args:
            picked: the clue's cards

        Returns:
            one long list

        Example:
            ```python
            m = Machine(Kinds.JOINED, letters="ab")
            m.brain.make_pool([[1.0, 10.0], [3.0, 20.0]])    # → [1.0, 10.0, 3.0, 20.0]
            ```
        """
        return [x for card in picked for x in card]

    def send_back(self, pool_blame: Vector, place: int, how_many: int) -> Vector:
        """Hand one card its part of the pool's blame: the stretch that came from that card.

        Args:
            pool_blame: the blame of the pool
            place: which card of the clue
            how_many: how many cards were joined

        Returns:
            the blame for that card

        Example:
            ```python
            m = Machine(Kinds.JOINED, numbers_per_card=2, letters="ab")
            m.brain.send_back([1, 2, 3, 4, 5, 6, 7, 8], 1, 4)    # → [3, 4]
            ```
        """
        size = self.m.numbers_per_card
        return pool_blame[place * size:(place + 1) * size]      # this card filled its own places
