"""The three kinds of machine you can make. Type Kinds. to see them all."""

from enum import Enum


class Kinds(str, Enum):
    """The kind of machine you want to make. Type Kinds. and pick one.

    Example:
        ```python
        machine = Machine(Kinds.JOINED)
        text = machine.read_text("data.txt")
        machine.train(text, rounds=100)
        machine.guess("the ")             # → 'c'
        ```
    """

    COUNTING = "counting"
    """Counts which letter came after each clue. No cards: the simplest one. Looks back 1 letter."""

    AVERAGE = "average"
    """A card of numbers for every letter; the clue's cards are averaged, so order does not count.
    The default."""

    JOINED = "joined"
    """The clue's cards put end to end, so order counts. This is the kind Sankofa-8 is."""

    def __str__(self) -> str:
        return self.value
