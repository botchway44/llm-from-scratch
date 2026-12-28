"""Scores become shares that add up to 1."""

from typing import Sequence
from .shapes import Vector

import math

def turn_into_shares(scores: Sequence[float]) -> Vector:
    """Turn scores into shares that are all above 0 and add up to 1, like slices of a cake.
    A higher score gets a bigger share. (The usual name is softmax.)

    Args:
        scores: any numbers

    Returns:
        one share for each score

    Example:
        ```python
        from machine.shares import turn_into_shares
        shares = turn_into_shares([2.0, 1.0, 0.0])
        [round(s, 3) for s in shares]     # → [0.665, 0.245, 0.09]
        round(sum(shares), 6)             # → 1.0
        turn_into_shares([5.0, 5.0])      # → [0.5, 0.5]
        ```
    """
    e = [math.exp(s) for s in scores]
    total = sum(e)
    return [x / total for x in e]

def biggest(values: Sequence[float]) -> int:
    """The place of the biggest number. If two are equally big, the first one.

    Args:
        values: a list of numbers

    Returns:
        a place, counting from 0

    Example:
        ```python
        from machine.shares import biggest
        biggest([0.2, 0.7, 0.1])          # → 1
        biggest([3, 9, 9])                # → 1
        ```
    """
    return values.index(max(values))
