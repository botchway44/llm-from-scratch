"""The counting machine."""

from typing import Dict, List, Sequence
from ..shapes import Question, SavedMachine, Vector
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..machine import Machine

import math
from ..errors import MachineError
from ..shares import turn_into_shares
from ..text import split_letters

class Brain:
    """The counting machine: no cards. It writes down which letter came after each clue.

    With shorter_clues=True it also writes the letter down after every shorter end of the clue, and
    looks those up when it has never seen the whole clue.

    Example:
        ```python
        m = Machine(Kinds.COUNTING)
        m.train("abab")
        m.brain.table                     # → {'a': {'b': 2}, 'b': {'a': 1}}
        ```
    """
    DEFAULTS = {"lookback": 1, "seed": 42}
    TRAIN_WORD = None

    def __init__(self, m: "Machine") -> None:
        """Start with an empty table of counts.

        Args:
            m: the Machine it belongs to

        Example:
            ```python
            Machine(Kinds.COUNTING).brain.table    # → {}
            ```
        """
        self.m = m
        self.table = {}                 # clue -> {next letter: how many times}

    def trained(self) -> bool:
        """Has it counted anything yet?

        Returns:
            True or False

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.brain.trained()                 # → False
            m.train("abab")
            m.brain.trained()                 # → True
            ```
        """
        return bool(self.table)

    def add_letters(self, new: Sequence[str]) -> None:
        """Remember new letters. There are no cards to make.

        Args:
            new: a list of letters

        Example:
            ```python
            m = Machine(Kinds.COUNTING, letters="ab")
            m.brain.add_letters(["c"])
            m.letters                         # → ['a', 'b', 'c']
            ```
        """
        self.m.letters += new

    def train(self, questions: List[Question]) -> None:
        """Count every answer under its clue (the last lookback letters of it).

        Args:
            questions: (clue, answer) pairs

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.brain.train([("a", "b"), ("a", "b"), ("a", "c")])
            m.brain.table                     # → {'a': {'b': 2, 'c': 1}}
            ```
        """
        for clue, answer in questions:
            symbols = split_letters(clue)[-self.m.lookback:]
            for start in range(len(symbols) if self.m.shorter_clues else 1):     # each end of the clue
                key = "".join(symbols[start:])
                row = self.table.setdefault(key, {})
                row[answer] = row.get(answer, 0) + 1

    def row(self, clue: str) -> Dict[str, int]:
        """The counts after one clue.

        Args:
            clue: some letters

        Returns:
            a dictionary: letter to count

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.train("the cat sat.")
            m.brain.row("a")                  # → {'t': 2}
            m.brain.row("t")                  # → {'h': 1, ' ': 1, '.': 1}
            ```
        """
        return self.table[self.seen(clue)]

    def seen(self, clue: str) -> str:
        """The part of a clue that is in the table: the last lookback letters of it, or, with
        shorter_clues, the longest end of those that was counted.

        Args:
            clue: some letters

        Returns:
            the letters to look up

        Example:
            ```python
            m = Machine(Kinds.COUNTING, lookback=3, shorter_clues=True)
            m.train("the cat")
            m.brain.seen("the ")              # → 'he '
            m.brain.seen("a ca")              # → ' ca'
            m.brain.seen("zzca")              # → 'ca'
            ```
        """
        symbols = split_letters(clue)[-self.m.lookback:]
        for start in range(len(symbols) if self.m.shorter_clues else 1):
            key = "".join(symbols[start:])
            if key in self.table:
                return key
        raise MachineError("I have never seen this clue: %r. A counting machine only knows what it read, so it cannot score new clues. count_right counts them as wrong." % "".join(symbols))

    def scores(self, clue: str) -> Vector:
        """A score for every letter: the log of its count. A letter never seen there gets minus infinity.

        Args:
            clue: some letters

        Returns:
            one score for each letter

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.train("abac")
            m.letters                         # → ['a', 'b', 'c']
            [round(s, 3) for s in m.brain.scores("a")]    # → [-inf, 0.0, 0.0]
            ```
        """
        row = self.row(clue)
        return [math.log(row[ch]) if ch in row else -math.inf for ch in self.m.letters]

    def shares(self, clue: str) -> Vector:
        """The counts as shares that add up to 1.

        Args:
            clue: some letters

        Returns:
            one share for each letter

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.train("ababac")
            [round(s, 3) for s in m.brain.shares("a")]    # → [0.0, 0.667, 0.333]
            ```
        """
        return turn_into_shares(self.scores(clue))

    def guess(self, clue: str) -> str:
        """The letter counted most often after this clue.

        Args:
            clue: some letters

        Returns:
            one letter

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.train("ababac")
            m.brain.guess("a")                # → 'b'
            ```
        """
        row = self.row(clue)
        return max(row, key=row.get)    # the first one seen wins a tie

    def size(self) -> int:
        """How many counts the table holds.

        Returns:
            a count

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.train("ababac")
            m.brain.size()                    # → 3
            ```
        """
        return sum(len(row) for row in self.table.values())

    def explain(self, clue: str) -> None:
        """Print what was counted after this clue, the most often first.

        Args:
            clue: some letters

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.train("ababac")
            m.brain.explain("a")              # → after 'a' I counted: 'b' 2, 'c' 1
            ```
        """
        row = self.row(clue)
        print("after %r I counted:" % self.seen(clue),
              ", ".join("%r %d" % (ch, n) for ch, n in sorted(row.items(), key=lambda kv: -kv[1])))

    def state(self) -> SavedMachine:
        """Everything needed to save the machine.

        Returns:
            a dictionary

        Example:
            ```python
            m = Machine(Kinds.COUNTING)
            m.train("abab")
            m.brain.state()
            # → {'kind': 'counting', 'context': 1, 'table': {'a': {'b': 2}, 'b': {'a': 1}}, 'seed': 42}
            ```
        """
        data = {"kind": "counting", "context": self.m.lookback, "table": self.table, "seed": self.m.seed}
        if self.m.shorter_clues:                 # only when set, so that other files stay as they were
            data["shorter_clues"] = True
        # JavaScript puts digit keys first, so write down the order for rows that have a digit
        order = {clue: list(row) for clue, row in self.table.items() if any(ch.isdigit() for ch in row)}
        if order:
            data["order"] = order
        return data

    def restore(self, data: SavedMachine) -> None:
        """Put a saved table back.

        Args:
            data: what state() gave

        Example:
            ```python
            m = Machine(Kinds.COUNTING, letters="ab")
            m.brain.restore({"table": {"a": {"b": 2}}})
            m.brain.guess("a")                # → 'b'
            ```
        """
        self.table = data["table"]
        for clue, letters in data.get("order", {}).items():
            self.table[clue] = {ch: self.table[clue][ch] for ch in letters}
