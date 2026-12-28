# The kinds of machine. Each one is loaded only when you ask for it.
import importlib
from typing import Type
from ..errors import MachineError
from ..shapes import BrainKind

KINDS = ("counting", "average", "joined")

def load_kind(kind: str) -> "Type[BrainKind]":
    """Fetch the inside of one kind of machine. Machine() does this for you.

    Args:
        kind: "counting", "average" or "joined"

    Returns:
        the class that does that kind's work

    Example:
        ```python
        from machine.kinds import load_kind
        load_kind("joined").DEFAULTS
        # → {'lookback': 4, 'numbers_per_card': 8, 'cards_per_letter': 2, 'seed': 42}
        load_kind("counting").DEFAULTS    # → {'lookback': 1, 'seed': 42}
        ```
    """
    if kind not in KINDS:
        raise MachineError('There is no "%s" machine. Choose one of: %s' % (kind, ", ".join(KINDS)))
    try:
        return importlib.import_module("." + kind, __package__).Brain
    except ModuleNotFoundError:
        raise MachineError("This copy of the library does not have the %s machine." % kind)
