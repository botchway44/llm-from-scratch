"""The names of the shapes of data used inside the library, so the type hints read like sentences."""
from typing import TYPE_CHECKING, Callable, List, Mapping, Tuple, Union

try:
    from typing import TypedDict
except ImportError:                                  # Python before 3.8 does not have it
    TypedDict = lambda name, fields, total=True: dict

if TYPE_CHECKING:
    from .kinds.card_machine import CardBrain
    from .kinds.counting import Brain as CountingBrain

Vector = List[float]                                 # one card, or one word: a list of numbers
Grid = List[Vector]                                  # a pile of cards, or a row of words
Question = Tuple[str, str]                           # (clue, the letter that came next)
Group = Tuple[Tuple[int, ...], Mapping[int, int]]    # (card places of a clue, how often each answer came)
Say = Callable[[int, int, float], object]            # told how training goes: (done, out of, loss)
BrainKind = Union["CardBrain", "CountingBrain"]      # the inside of a machine


# what is written in a machine's file; which entries are there depends on the kind
SavedMachine = TypedDict("SavedMachine", {
    "id": str, "name": str, "about": str, "alphabet": Union[str, List[str]], "kind": str, "context": int,
    "pooling": str, "step": float, "clue": Grid, "answer": Grid, "rounds": int, "table": Mapping[str, Mapping[str, int]],
    "shorter_clues": bool, "seed": int,
}, total=False)
