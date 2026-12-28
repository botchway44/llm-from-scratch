"""The machines that come with the library, ready to load. Type Models. to see them all."""

from enum import Enum


class Models(str, Enum):
    """A trained machine that comes with the library. Type Models. and pick one to load.

    Example:
        ```python
        machine = Machine()
        machine.load(Models.SANKOFA_8)
        # → <joined machine: lookback=4, numbers_per_card=8, cards_per_letter=2, step=1.5 | 960 numbers | trained>
        machine.write("the ", 30, temperature=0.5)    # → 'the cat is soft and the ball to th'
        ```
    """

    SANKOFA_8 = "sankofa-8"
    """The trained model to start with. Joined machine, 8 numbers per card, 400 rounds.
    Right on 358 of the 405 questions in data.txt."""

    SANKOFA_8_UNTRAINED = "sankofa-8-untrained"
    """Sankofa-8 before any training: random numbers. Train it yourself and compare."""

    NO_ORDER_8 = "no-order-8"
    """Average machine, 8 numbers per card, 400 rounds. It cannot see the order of letters,
    so it gets 230 of 405 right. Compare it with Sankofa-8."""

    ONE_CARD_2 = "one-card-2"
    """The smallest trained model: one card per letter, 2 numbers, 100 rounds. 84 of 405 right."""

    WORKSHEET_ONE_CARD = "worksheet-one-card"
    """Tiny and untrained, for working out by hand: letters 'the cd' only, one card each."""

    WORKSHEET_TWO_CARDS = "worksheet-two-cards"
    """Tiny and untrained, for working out by hand: letters 'the cd' only, two cards each."""

    def __str__(self) -> str:
        return self.value
