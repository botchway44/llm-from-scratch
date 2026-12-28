"""Change the numbers against their blame, so the loss goes down."""

from .shapes import Grid


def change_cards(cards: Grid, pile: Grid, step: float, count: int) -> None:
    """Move every number one step against its blame: new = old - step x blame / count.
    The cards are changed where they are.

    Args:
        cards: the cards
        pile: the blame, the same shape
        step: how big a step
        count: how many questions the blame was added over

    Example:
        ```python
        from machine.learn import change_cards
        cards = [[1.0, 1.0]]
        change_cards(cards, [[0.5, -0.5]], 0.5, 1)
        cards                             # → [[0.75, 1.25]]
        ```
    """
    for i, card in enumerate(cards):
        cards[i] = [x - step * g / count for x, g in zip(card, pile[i])]
