"""The Machine: everything is reached from here. Each kind of machine has its own file in kinds/."""

from .shapes import BrainKind, Grid

import copy, math, operator, random
from pathlib import Path
import functools
import os
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple

from .kind_names import Kinds
from . import files
from .blame import how_wrong
from .cards import COURSE_LETTERS
from .errors import MachineError
from .kinds import KINDS, load_kind
from .shares import turn_into_shares, biggest
from .text import read_text, generate_questions, check_text, split_letters

Questions = List[Tuple[str, str]]        # (clue, answer) pairs

if TYPE_CHECKING:
    _on_machine_or_class = staticmethod          # what editors should see: both ways take just a name
else:
    class _on_machine_or_class:
        """Lets load work both ways: Machine.load(name) makes a machine, machine.load(name) fills this one."""

        def __init__(self, function):
            self.function = function

        def __get__(self, machine, cls):
            @functools.wraps(self.function)
            def load(name=None):
                return cls._load(machine, name)
            return load


def _whole(name: str, value: object, least: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < least:
        raise MachineError("%s must be a whole number, %d or more, not %r." % (name, least, value))


def _a(kind: str) -> str:
    return ("an " if kind[0] in "aeiou" else "a ") + kind


def _rows(letters: List[str], cards: Grid, answers: Grid) -> None:
    """Print one row for every letter: its card, or its clue card and its answer card side by side.

    Answer cards that are longer than clue cards (the joined machine) do not fit on the same row, so
    each one goes on the line right under its clue card.
    """
    numbers = lambda card: " ".join("%7.3f" % (round(x, 3) + 0.0) for x in card)     # + 0.0: never "-0.000"
    for i, letter in enumerate(letters):
        name = "  %-6r" % letter
        if answers is cards:
            print(name, numbers(cards[i]))
        elif len(answers[i]) == len(cards[i]):
            print(name, "clue", numbers(cards[i]), "  answer", numbers(answers[i]))
        else:
            print(name, "clue  ", numbers(cards[i]))
            print(" " * len(name), "answer", numbers(answers[i]))


class Machine:
    """A small language model: it reads text and learns to guess the next letter.

    Everything in this library is reached from a Machine. There are three kinds:
      "counting"     counts which letter came after each clue
      "average"      a card for every letter, the clue's cards averaged
      "joined"       the clue's cards put side by side, so order counts

    How you use one:
      1. make it          machine = Machine(Kinds.AVERAGE)
      2. give it text     machine.train(text)
      3. ask it           machine.guess("the ")  or  machine.write("the ")

    A new machine knows nothing: its cards hold random numbers. Training changes the numbers so that
    the loss (how wrong it is) goes down. You can save a trained machine and load it later, or start
    from a ready-made one and skip the training.

    It learns whatever letters your text has: any language, capitals, digits and emojis. The course
    articles use their own 24 letters in a fixed order: pass letters=COURSE_LETTERS for their exact numbers.

    Args:
        kind: which of the three machines
        lookback: how many letters it looks back at
        numbers_per_card: how many numbers are on each card
        cards_per_letter: 1, or 2 (a clue card and an answer card)
        heads, blocks: not used by these three machines
        step: how big each change of the numbers is
        seed: a number that fixes this machine's random starting cards (42 unless you
            change it). Same seed, settings and text: the same machine every time, with the same loss.
            Change it to start from different cards and see how much of a result was luck.
        letters: the letters it has cards for
        shorter_clues: counting only. When it has never seen a clue, it drops letters from the front of
            the clue until it finds one it has seen (at least one letter)

    Example:
        ```python
        machine = Machine(Kinds.AVERAGE, lookback=4, numbers_per_card=2, letters=COURSE_LETTERS)
        text = machine.read_text("data.txt")
        machine.train(text, rounds=100, show=False)
        machine.count_right(machine.generate_questions(text))    # → 84
        ```

        Any text works, emojis included. The machine takes its letters from it:

        ```python
        fun = Machine(Kinds.COUNTING)
        fun.train("🐱🐶🎉🐱🐶🎉")
        fun.guess("🐶")                    # → '🎉'
        ```

        A counting machine that looks back 4 letters is stuck at a clue it never read, unless it may
        cut the clue shorter:

        ```python
        helped = Machine(Kinds.COUNTING, lookback=4, shorter_clues=True)
        helped.train("the cat sat.")
        helped.guess("my c")               # → 'a'
        ```

    About the seed: a new machine's cards are filled with random numbers, and seed fixes which ones:

        ```python
        first, again = Machine(letters="abc", seed=5), Machine(letters="abc", seed=5)
        first.pick_up_cards("a") == again.pick_up_cards("a")
        # → True
        Machine(letters="abc", seed=6).pick_up_cards("a") == first.pick_up_cards("a")
        # → False
        ```
    """
    _reading_file = False               # True while load is building a machine from a file
    _warned = False                     # the "not trained yet" note is printed once in a program

    def __init__(self, kind: Optional[str] = None, lookback: Optional[int] = None, numbers_per_card: Optional[int] = None,
                 cards_per_letter: Optional[int] = None, heads: Optional[int] = None, blocks: Optional[int] = None,
                 step: Optional[float] = None, seed: Optional[int] = None, letters: Optional[str] = None,
                 shorter_clues: Optional[bool] = None) -> None:
        # what you chose yourself, so that load can tell you if a saved machine does not fit it
        self._chosen = {name: value for name, value in (("kind", kind and str(kind)), ("lookback", lookback),
                        ("numbers_per_card", numbers_per_card), ("cards_per_letter", cards_per_letter),
                        ("heads", heads), ("blocks", blocks), ("step", step), ("seed", seed),
                        ("shorter_clues", shorter_clues)) if value is not None}
        kind = str(kind or Kinds.AVERAGE)    # Kinds.JOINED and "joined" are the same
        if kind.lower() in KINDS:
            kind = kind.lower()
            if "kind" in self._chosen:
                self._chosen["kind"] = kind
        given_seed, given_blocks = seed, blocks
        if Machine._reading_file:
            seed = blocks = None            # old files may hold values a new machine may not choose
        for name, value, least in (("lookback", lookback, 1), ("numbers_per_card", numbers_per_card, 1),
                                   ("cards_per_letter", cards_per_letter, 1), ("heads", heads, 1),
                                   ("blocks", blocks, 1), ("seed", seed, 0)):
            if value is not None:
                _whole(name, value, least)
        if cards_per_letter not in (None, 1, 2):
            raise MachineError("cards_per_letter is 1 or 2.")
        if seed is not None and seed >= 2 ** 32:
            raise MachineError("seed must be smaller than 2 ** 32.")
        if step is not None and (not isinstance(step, (int, float)) or not step > 0):
            raise MachineError("step must be a number above 0.")
        if kind == "counting" and step is not None:
            raise MachineError("A counting machine has no setting called step.")
        seed, blocks = given_seed, given_blocks
        if shorter_clues is not None:
            if kind != "counting" and kind in KINDS:
                raise MachineError("%s machine has no setting called shorter_clues." % _a(kind).capitalize())
            if not isinstance(shorter_clues, bool):
                raise MachineError("shorter_clues is True or False, not %r." % (shorter_clues,))
        self.shorter_clues = bool(shorter_clues)
        if kind in files.ready_made() and kind not in KINDS:
            raise MachineError('"%s" is a saved machine, not a kind. Use machine = Machine() and then '
                               'machine.load("%s").' % (kind, kind))
        Brain = load_kind(kind)
        self.kind = kind
        self.letters = list(dict.fromkeys(split_letters(letters or "") if isinstance(letters or "", str) else letters))
        self._Brain, self._given_letters = Brain, letters is not None
        self._chose_letters = letters is not None
        given = dict(lookback=lookback, numbers_per_card=numbers_per_card, cards_per_letter=cards_per_letter,
                     heads=heads, blocks=blocks, step=step, seed=seed)
        for name, value in given.items():
            if value is not None and name not in Brain.DEFAULTS and name != "step":
                raise MachineError("%s machine has no setting called %s." % (_a(kind).capitalize(), name))
            setattr(self, name, value if value is not None else Brain.DEFAULTS.get(name))
        if self.step is None and kind in ("average", "joined"):     # one card learns with small steps
            self.step = 0.5 if (kind == "average" and self.cards_per_letter == 1) else 1.5
        self.random = random.Random(self.seed)
        self.brain: "BrainKind" = Brain(self)

    def __repr__(self) -> str:
        """What you see when you print a machine: its kind, settings, size and whether it has learned.

        Returns:
            a line of text

        Example:
            ```python
            print(Machine.load(Models.SANKOFA_8))
            # → <joined machine: lookback=4, numbers_per_card=8, cards_per_letter=2, step=1.5 | 960 numbers | trained>
            ```
        """
        settings = ", ".join("%s=%s" % (n, getattr(self, n)) for n in self.brain.DEFAULTS if n != "seed")
        if self.step is not None and "step" not in self.brain.DEFAULTS:
            settings += ", step=%s" % self.step
        if self.shorter_clues:
            settings += ", shorter_clues=True"
        what = "counts" if self.kind == "counting" else "numbers"
        size = "%d %s" % (self.brain.size(), what) if self.letters else "no cards until it reads some text"
        return "<%s machine: %s | %s | %s>" % (self.kind, settings, size,
                                                  "trained" if self.brain.trained() else "not trained yet")

    # --- the text ---
    def read_text(self, name: str) -> str:
        """Read your own file, or one that comes with the library.

        Args:
            name: a path, or 'data.txt' (small) or 'big.txt'

        Returns:
            the whole text

        Example:
            ```python
            Machine().read_text("data.txt")[:14]    # → 'the little cat'
            ```
        """
        return read_text(name)

    def generate_questions(self, text: str) -> Questions:
        """Cut text into practice questions, using this machine's lookback. The next letter is the answer; then slide along by one.

        This is what train does for you before it learns. A text of 100 letters with lookback 4 gives 96
        questions. A new machine also takes its letters from the text here.

        Args:
            text: any string, at least lookback + 1 letters

        Returns:
            a list of (clue, answer) pairs

        Example:
            ```python
            Machine(lookback=4).generate_questions("the cat")
            # → [('the ', 'c'), ('he c', 'a'), ('e ca', 't')]
            ```

            A longer lookback means longer clues and fewer questions:

            ```python
            Machine(lookback=6).generate_questions("the cat.")    # → [('the ca', 't'), ('he cat', '.')]
            ```

            Too little text:

            ```python
            Machine(lookback=4).generate_questions("the")    # → error: I need at least 5 letters...
            ```
        """
        check_text(text)
        if not self.brain.trained():
            if not self.letters:
                self._take_letters(text)
            elif not self._given_letters:       # keep what it has, and add what is new
                new = list(dict.fromkeys(ch for ch in split_letters(text) if ch not in self.letters))
                if new:
                    self.brain.add_letters(new)
        return generate_questions(text, self.lookback)

    # --- guessing ---
    def check_clue(self, clue: str, guessing: bool = True) -> None:
        """Stop with a clear message if the machine cannot read this clue.

        Args:
            clue: some letters
            guessing: also warn that an untrained machine guesses at random

        Example:
            ```python
            machine = Machine(letters="abc")
            machine.check_clue("cab", guessing=False)
            machine.check_clue("cat", guessing=False)
            # → error: I have no card for 't'. Train on text that has it. I know these letters: 'abc'
            ```
        """
        if not isinstance(clue, str):
            raise MachineError("A clue is text, such as \"the \", not %r." % (clue,))
        if not clue:
            raise MachineError("Give me at least one letter.")
        if not self.letters:
            raise MachineError("I have not seen any text yet. Train me first, or give me letters=.")
        for ch in split_letters(clue):
            if guessing and self.shorter_clues:
                break                       # it cuts the clue shorter, past a letter it never saw
            if ch not in self.letters:
                raise self._no_card(ch)
        if guessing and not self.brain.trained() and not self._warned:
            if self.kind != "counting":
                print("(not trained yet, so these numbers are random)")
                Machine._warned = True

    def _no_card(self, letter: str) -> MachineError:
        """The mistake to raise for a letter that has no card."""
        return MachineError("I have no card for %r. Train on text that has it. I know these letters: %r" % (letter, "".join(self.letters)))

    def _place(self, letter: str) -> int:
        """The place of one letter's card. A clear message if it is not one letter, or has no card."""
        if not isinstance(letter, str) or len(split_letters(letter)) != 1:
            raise MachineError("I need one letter, not %r." % (letter,))
        self.check_clue(letter, guessing=False)
        return self.letters.index(letter)

    def cards_only(self, what: str) -> None:
        """Stop with a clear message if this needs cards of the average or joined kind.

        Args:
            what: the name of the thing that was asked for

        Example:
            ```python
            Machine(Kinds.AVERAGE).cards_only("find_blame")
            Machine(Kinds.COUNTING).cards_only("find_blame")
            # → error: find_blame works on the average and joined machines, not on the counting machine.
            ```
        """
        if self.kind not in ("average", "joined"):
            raise MachineError("%s works on the average and joined machines, not on the %s machine." % (what, self.kind))

    def answer_card(self, letter: str) -> List[float]:
        """The card a letter uses when it could be the answer. With one card per letter, it is the same card.

        Args:
            letter: one letter

        Returns:
            the card, a list of numbers

        Example:
            ```python
            len(Machine.load(Models.SANKOFA_8).answer_card("c"))    # → 32
            ```
        """
        self.cards_only("answer_card")
        return self.brain.answers[self._place(letter)]

    def pick_up_cards(self, clue: str) -> List[List[float]]:
        """The first step of a guess: one card for each letter of the clue.

        Args:
            clue: the letters to go on from, such as 'the '

        Returns:
            a list of cards, each a list of numbers

        Example:
            ```python
            len(Machine.load(Models.SANKOFA_8).pick_up_cards("the "))    # → 4
            ```
        """
        if self.kind == "counting":
            raise MachineError("A counting machine has no cards.")
        self.check_clue(clue)
        cards = self.brain.cards if self.kind in ("average", "joined") else self.brain.cards.v
        fit = self.brain.fit(clue) if self.kind in ("average", "joined") else split_letters(clue)[-self.lookback:]
        return [cards[self.letters.index(ch)] for ch in fit]

    def make_pool(self, clue: str) -> List[float]:
        """The second step: turn the clue's cards into one list of numbers. 'average' averages them, 'joined' puts them in a row.

        Args:
            clue: the letters to go on from, such as 'the '

        Returns:
            the pool

        Example:
            ```python
            len(Machine.load(Models.SANKOFA_8).make_pool("the "))    # → 32
            ```
        """
        if self.kind == "counting":
            raise MachineError("A counting machine has no cards, so no pool.")
        self.check_clue(clue)
        return self.brain.pool(clue)

    def score_all(self, pool: List[float]) -> List[float]:
        """The third step: give every letter a score against the pool.

        Args:
            pool: from make_pool

        Returns:
            one score for each letter

        Example:
            ```python
            machine = Machine.load(Models.SANKOFA_8)
            "%.3f" % max(machine.score_all(machine.make_pool("the ")))    # → '7.447'
            ```
        """
        if self.kind == "counting":
            raise MachineError("A counting machine has no cards, so no scores.")
        answers = self.brain.answers if self.kind in ("average", "joined") else self.brain.answers.v
        return [sum(map(operator.mul, card, pool)) for card in answers]

    def turn_into_shares(self, scores: List[float]) -> List[float]:
        """The fourth step: scores become shares that add up to 1. (Its real name is softmax.)

        Args:
            scores: any list of numbers

        Returns:
            the shares

        Example:
            ```python
            Machine().turn_into_shares([0.0, 0.0])    # → [0.5, 0.5]
            ```
        """
        return turn_into_shares(scores)

    def shares(self, clue: str) -> Dict[str, float]:
        """How sure the machine is about every letter.

        Use this to see how sure the machine is, not only what it would pick.

        Args:
            clue: the letters to go on from, such as 'the '

        Returns:
            a share for each letter; together they make 1

        Example:
            ```python
            "%.3f" % Machine.load(Models.SANKOFA_8).shares("the ")["c"]    # → '0.293'
            ```

            The three letters it finds most likely:

            ```python
            shares = Machine.load(Models.SANKOFA_8).shares("the ")
            sorted(shares, key=shares.get, reverse=True)[:3]    # → ['c', 'd', 'm']
            round(sum(shares.values()), 6)    # → 1.0
            ```
        """
        self.check_clue(clue)
        return dict(zip(self.letters, self.brain.shares(clue)))

    def guess(self, clue: str) -> str:
        """Guess the next letter: the one with the biggest share.

        Only the last few letters of the clue are read: as many as lookback. A guess never changes the
        machine. The same clue always gets the same guess. An untrained machine still answers, at random.

        Args:
            clue: the letters to go on from, such as 'the '

        Returns:
            one letter

        Example:
            ```python
            Machine.load(Models.SANKOFA_8).guess("the ")    # → 'c'
            ```

            Only the last 4 letters count for this machine, so a longer clue gives the same answer:

            ```python
            machine = Machine.load(Models.SANKOFA_8)
            machine.guess("i can see the ") == machine.guess("the ")    # → True
            ```

            A letter it has no card for:

            ```python
            machine.guess("THE ")                   # → error: I have no card for 'T'. Train on text that has it...
            ```
        """
        self.check_clue(clue)
        return self.brain.guess(clue)

    def write(self, start: str, length: int = 50, temperature: Optional[float] = None, seed: int = 7) -> str:
        """Write on: guess a letter, add it, guess again.

        It is guess, over and over. Without a temperature it always takes the biggest share, which often
        goes round in circles. A temperature picks by chance, using the shares: low values stay close to
        the biggest, high values take more risks. The same seed gives the same text again.

        Args:
            start: the letters to start from
            length: how many letters to add
            temperature: leave it out to always take the biggest share; 0.5 is careful, 2 is wild
            seed: only matters when you give a temperature. Picking by chance needs dice, and the seed
                says which rolls you get (7 unless you change it). Same seed: the same text every run.
                Another seed: another text from the same machine.

        Returns:
            the start and what was written

        Example:
            ```python
            Machine(Kinds.COUNTING, letters="the ").write("t", 0)    # → 't'
            ```

            The same seed, the same text:

            ```python
            machine = Machine.load(Models.SANKOFA_8)
            machine.write("the ", 30, temperature=0.5) == machine.write("the ", 30, temperature=0.5)    # → True
            len(machine.write("the ", 30, temperature=1.5, seed=2))    # → 34
            ```

            The seed picks the dice. The same seed repeats, another seed differs:

            ```python
            machine.write("the ", 40, temperature=1.5, seed=2) == machine.write("the ", 40, temperature=1.5, seed=2)
            # → True
            machine.write("the ", 40, temperature=1.5, seed=2) == machine.write("the ", 40, temperature=1.5, seed=3)
            # → False
            ```

            Without a temperature nothing is picked by chance, so the seed changes nothing:

            ```python
            machine.write("the ", 40, seed=2) == machine.write("the ", 40, seed=3)    # → True
            ```
        """
        _whole("length", length, 0)
        if temperature is not None and not (isinstance(temperature, (int, float)) and temperature >= 0):
            raise MachineError("temperature must be 0 or more, not %r." % (temperature,))
        if temperature is not None and temperature < 1e-6:
            temperature = None                  # so cold that it always takes the likeliest letter
        self.check_clue(start)
        r = random.Random(seed)             # writing has its own random numbers, so training is not disturbed
        symbols = list(split_letters(start))     # kept one by one: two halves of a flag must not join up
        for _ in range(length):
            try:
                if not temperature:
                    symbols.append(self.brain.guess(symbols))
                else:
                    scaled = [s / temperature for s in self.brain.scores(symbols)]
                    top = max(scaled)
                    if not -700 < top < 700:        # too big to raise e to: moving them all alike keeps the shares
                        scaled = [s - top for s in scaled]
                    weights = turn_into_shares(scaled)
                    symbols.append(self.letters[r.choices(range(len(self.letters)), weights=weights)[0]])
            except MachineError:
                if self.kind != "counting":
                    raise
                break                       # a counting machine reached a clue it never saw
        return "".join(symbols)

    # --- checking ---
    def _check_questions(self, questions: Questions, none_is_fine: bool = False) -> list:
        wrong = MachineError("I need a list of (clue, answer) questions. Make one with generate_questions(text).")
        if isinstance(questions, str) or not hasattr(questions, "__iter__"):
            raise wrong
        questions = list(questions)
        if not (questions or none_is_fine) or not all(isinstance(q, (list, tuple)) and len(q) == 2 for q in questions):
            raise wrong
        for clue, answer in questions:
            if not isinstance(clue, str):
                raise MachineError("A clue is text, such as \"the \", not %r." % (clue,))
            if not isinstance(answer, str) or len(split_letters(answer)) != 1:
                raise MachineError("The answer is one letter, not %r." % (answer,))
        return questions

    def how_wrong(self, clue: str, answer: str) -> float:
        """The loss for one question: small when the right letter got a big share.

        Args:
            clue: the letters to go on from, such as 'the '
            answer: the right next letter

        Returns:
            the loss

        Example:
            ```python
            "%.3f" % Machine.load(Models.SANKOFA_8).how_wrong("the ", "c")    # → '1.227'
            ```
        """
        if not isinstance(answer, str) or len(split_letters(answer)) != 1:
            raise MachineError("The answer is one letter, not %r." % (answer,))
        self.check_clue(clue)
        if answer not in self.letters:
            raise self._no_card(answer)
        return how_wrong(self.brain.shares(clue), self.letters.index(answer))

    def average_loss(self, questions: Questions) -> float:
        """The loss averaged over many questions. Training makes it go down.

        A counting machine stops at a clue it never read, and a letter it never saw after a clue gives a
        very large loss (about 690). Use count_right to check one on new text.

        Args:
            questions: pairs of (clue, answer), from generate_questions

        Returns:
            the average loss

        Example:
            ```python
            machine = Machine.load(Models.SANKOFA_8)
            "%.3f" % machine.average_loss(machine.generate_questions(machine.read_text("data.txt")))    # → '0.313'
            ```
        """
        questions = self._check_questions(questions)
        return sum(self.how_wrong(c, a) for c, a in questions) / len(questions)

    def count_right(self, questions: Questions) -> int:
        """How many questions the guess gets right. Test on text kept away from training too.

        Right on text it trained on can be memory, not learning. Keep some text away and test on that.

        Args:
            questions: pairs of (clue, answer), from generate_questions

        Returns:
            a whole number

        Example:
            ```python
            machine = Machine.load(Models.SANKOFA_8)
            machine.count_right(machine.generate_questions(machine.read_text("data.txt")))    # → 358
            ```

            Train on the first part, test on the rest:

            ```python
            machine = Machine()
            text = machine.read_text("data.txt")
            machine.train(text[:300], show=False)
            new = machine.generate_questions(text[300:])
            0 <= machine.count_right(new) <= len(new)    # → True
            ```
        """
        questions = self._check_questions(questions, none_is_fine=True)
        memory, right = {}, 0               # the same clue is worked out once. This only saves time.
        for clue, answer in questions:
            if clue not in memory:
                self.check_clue(clue)
                try:
                    memory[clue] = self.brain.guess(clue)
                except MachineError:
                    if self.kind != "counting":
                        raise
                    memory[clue] = None
            right += memory[clue] == answer
        return right

    def percent_right(self, questions: Questions) -> float:
        """The mark out of 100: right guesses divided by the number of questions, times 100.

        Args:
            questions: pairs of (clue, answer), from generate_questions

        Returns:
            a number from 0 to 100

        Example:
            ```python
            machine = Machine.load(Models.SANKOFA_8)
            "%.1f" % machine.percent_right(machine.generate_questions(machine.read_text("data.txt")))    # → '88.4'
            ```
        """
        questions = self._check_questions(questions)
        return 100 * self.count_right(questions) / len(questions)

    def show_shares(self, clue: str, how_many: int = 4) -> None:
        """Print the likeliest next letters and their shares, the biggest first.

        Args:
            clue: the letters to go on from, such as 'the '
            how_many: how many letters to print

        Example:
            ```python
            Machine.load(Models.SANKOFA_8).show_shares("the ", 3)
            # → after 'the ': 'c' 29.3%, 'd' 23.8%, 'm' 16.8%
            ```
        """
        _whole("how_many", how_many, 1)
        shares = self.shares(clue)
        top = sorted(shares, key=lambda letter: -shares[letter])[:how_many]
        print("after %r:" % clue, ", ".join("%r %.1f%%" % (letter, 100 * shares[letter]) for letter in top))

    def show_cards(self) -> None:
        """Print the numbers on every card, one row for each letter. (average and joined machines)

        With two cards for every letter, a row holds the clue card and then the answer card. On a joined
        machine the answer card is longer, so it goes on the line under the clue card.

        Example:
            ```python
            Machine(Kinds.AVERAGE, letters="ab").show_cards()
            # →   'a'      0.279  -0.950
            # →   'b'     -0.450  -0.554
            ```
        """
        self.cards_only("show_cards")
        if not self.letters:
            raise MachineError("I have no cards yet. Train me first, or give me letters=.")
        _rows(self.letters, self.brain.cards, self.brain.answers)

    def explain(self, clue: str, all_letters: bool = False) -> None:
        """Print the steps of one guess: the cards, the pool, the scores and shares.

        It prints the four letters with the biggest shares, or every letter with all_letters=True.
        Nothing is changed. It is the quickest way to see why the machine guesses what it does.

        Args:
            clue: the letters to go on from, such as 'the '
            all_letters: print the score and share of every letter, in the order of machine.letters,
                each with 4 decimals. A counting machine always shows all it counted

        Example:
            ```python
            Machine.load(Models.SANKOFA_8).explain("the ")
            ```

            Every letter of a small machine:

            ```python
            Machine(Kinds.AVERAGE, letters="ab", lookback=1).explain("a", all_letters=True)
            # → clue: 'a'
            # →   card of 'a': [0.279, -0.950]
            # → pool (the average of the cards): [0.279, -0.950]
            # → every letter, its score and its share:
            # →   'a'    score     0.9802   share 0.6410
            # →   'b'    score     0.4004   share 0.3590
            # → guess: 'a'
            ```

            A counting machine shows its counts:

            ```python
            machine = Machine(Kinds.COUNTING)
            machine.train("the cat sat.")
            machine.explain("a")
            # → after 'a' I counted: 't' 2
            # → guess: 't'
            ```
        """
        self.check_clue(clue)
        self.brain.explain(clue)
        if self.kind != "counting" and all_letters:
            print("every letter, its score and its share:")
            for letter, score, share in zip(self.letters, self.brain.scores(clue), self.brain.shares(clue)):
                print("  %-6r score %10.4f   share %.4f" % (letter, round(score, 4) + 0.0, share))
        elif self.kind != "counting":
            shares = self.brain.shares(clue)
            scores = self.brain.scores(clue)
            print("the biggest scores, and their shares:")
            for i in sorted(range(len(shares)), key=lambda i: -shares[i])[:4]:
                print("  %-6r score %7.3f   share %5.1f%%" % (self.letters[i], scores[i], 100 * shares[i]))
        print("guess:", repr(self.brain.guess(clue)))

    # --- learning ---
    def find_blame(self, clue: str, answer: str) -> "Blame":
        """Which numbers are to blame for a wrong guess? (average and joined machines)

        The blame says which way each number should move, and how much: a positive blame means make the
        number smaller. change_cards then moves them. A counting machine has no cards, so no blame.

        Args:
            clue: the letters to go on from, such as 'the '
            answer: the right next letter

        Returns:
            a Blame: the blame of every number on every card

        Example:
            ```python
            machine = Machine.load(Models.SANKOFA_8)
            len(machine.find_blame("the ", "c").of("t"))    # → 8
            ```

            One question, one step, and the loss before and after:

            ```python
            machine = Machine.load("sankofa-8-untrained")
            before = machine.how_wrong("the ", "c")
            blame = machine.find_blame("the ", "c")
            machine.change_cards(blame)
            machine.how_wrong("the ", "c") < before    # → True
            ```
        """
        self.cards_only("find_blame")
        self._check_questions([(clue, answer)])
        self.check_clue(clue, guessing=False)
        self.check_clue(answer, guessing=False)
        clue_pile, answer_pile, _, _ = self.brain.find_blame(self.brain.groups([(clue, answer)]))
        return Blame(self.letters, clue_pile, answer_pile, 1)

    def add_up_blame(self, questions: Questions) -> "Blame":
        """The blame of many questions, added up. (average and joined machines)

        Args:
            questions: pairs of (clue, answer), from generate_questions

        Returns:
            a Blame

        Example:
            ```python
            Machine.load(Models.SANKOFA_8).add_up_blame([("the ", "c"), ("he d", "t")]).count    # → 2
            ```
        """
        self.cards_only("add_up_blame")
        questions = self._check_questions(questions)
        clue_pile, answer_pile, _, _ = self.brain.find_blame(self.brain.groups(questions))
        return Blame(self.letters, clue_pile, answer_pile, len(questions))

    def change_cards(self, blame: "Blame") -> None:
        """Move every number one step against its average blame, so the loss goes down.

        Args:
            blame: from find_blame or add_up_blame

        Example:
            ```python
            machine = Machine.load("sankofa-8-untrained")
            before = machine.how_wrong("the ", "c")
            machine.change_cards(machine.find_blame("the ", "c"))
            machine.how_wrong("the ", "c") < before    # → True
            ```
        """
        self.cards_only("change_cards")
        self.brain.change(blame.cards, blame.answers, blame.count)
        self.brain.rounds_done += 1

    def try_change(self, questions: Questions, letter: str, number: int, change: float, card: str = "clue") -> float:
        """Add a little to one number on one card, see how far the average loss moves, and put the number back.

        This checks a blame by measuring: the answer should be close to blame x change. The machine is
        the same afterwards as it was before. (average and joined machines)

        Args:
            questions: pairs of (clue, answer), from generate_questions
            letter: whose card
            number: which number on the card, counting from 1 (1 is the first, as in card[0])
            change: how much to add, such as 0.01
            card: "clue" or "answer". With one card per letter they are the same card

        Returns:
            the average loss with the change, minus the average loss without it

        Example:
            ```python
            machine = Machine.load("worksheet-one-card")
            two = [("the ", "c"), ("he d", "t")]
            "%.5f" % machine.try_change(two, "t", 1, 0.01)        # → '-0.00076'
            "%.5f" % (0.01 * machine.add_up_blame(two).of("t")[0])    # → '-0.00076'
            ```
        """
        self.cards_only("try_change")
        questions = self._check_questions(questions)
        place = self._place(letter)
        if card not in ("clue", "answer"):
            raise MachineError('card is "clue" or "answer", not %r.' % (card,))
        if not isinstance(change, (int, float)) or isinstance(change, bool) or not math.isfinite(change):
            raise MachineError("change must be a number, not %r." % (change,))
        numbers = (self.brain.cards if card == "clue" else self.brain.answers)[place]
        _whole("number", number, 1)
        if number > len(numbers):
            raise MachineError("This card has %d numbers, so number goes from 1 to %d." % (len(numbers), len(numbers)))
        before, old = self.average_loss(questions), numbers[number - 1]
        try:
            numbers[number - 1] = old + change
            return self.average_loss(questions) - before
        except OverflowError:
            raise MachineError("The change is too large for this machine. Try a smaller one, such as 0.01.") from None
        finally:
            numbers[number - 1] = old

    def _rounds_to(self, rounds: Optional[int], until: Optional[int]) -> Optional[int]:
        """How many rounds to do, when the caller may have said until= in place of rounds=."""
        if until is None:
            return rounds
        _whole("until", until, 0)
        if rounds is not None:
            raise MachineError("Give rounds= or until=, not both.")
        done = self.brain.rounds_done
        if until < done:
            raise MachineError("This machine has done %d rounds already, more than until=%d. Use rounds= to train it more." % (done, until))
        return until - done

    def _take_letters(self, text: str) -> None:
        """A machine that has not learned yet takes its letters from the text, unless you gave it letters.

        Args:
            text: the text to read

        Example:
            ```python
            machine = Machine()
            machine._take_letters("banana")
            machine.letters                         # → ['b', 'a', 'n']
            ```
        """
        if self._given_letters:
            return
        wanted = list(dict.fromkeys(split_letters(text)))       # each symbol once, in the order it first appears
        wanted += [ch for ch in self.letters if ch not in wanted]     # never forget a letter it has
        if wanted != self.letters:
            self.letters, self.random = wanted, random.Random(self.seed)
            self.brain = self._Brain(self)                      # new random cards, one for each letter

    def add_letters(self, text: str) -> None:
        """Give any letter in the text that has no card yet a new one. train() does this for you.

        Args:
            text: the text to read

        Example:
            ```python
            machine = Machine(Kinds.AVERAGE)
            machine.train("the cat", rounds=1, show=False)
            machine.add_letters("a zoo")
            "".join(machine.letters)                # → 'the cazo'
            ```
        """
        if not self.brain.trained():
            self._take_letters(text)
        new = list(dict.fromkeys(ch for ch in split_letters(text) if ch not in self.letters))
        if new:
            self.brain.add_letters(new)
            if self.kind != "counting":
                print("(new letters, new random cards: %r)" % "".join(new))

    def train(self, text: str, rounds: Optional[int] = None, changes: Optional[int] = None, show: bool = True,
              until: Optional[int] = None) -> Optional[float]:
        """Learn from text: find the blame and change the numbers, many times. A counting machine just counts.

        What happens in one round (average and joined): every question is asked, the blame of every number
        is added up, then every number moves one step against its blame.

        Calling train again carries on from where it is. More training is not always better: check
        count_right on text the machine has not read.

        Args:
            text: the text to learn from
            rounds: average and joined: how often to read every question (100)
            changes: not used by these three machines
            show: print the loss as it goes
            until: average and joined, in place of rounds: train until this many rounds are done in total.
                Every round the machine ever did counts, from change_cards too, and a loaded machine
                starts from its saved count (Models.SANKOFA_8 has done 400)

        Returns:
            nothing

        Example:
            ```python
            machine = Machine(Kinds.JOINED)
            text = machine.read_text("data.txt")
            machine.train(text, rounds=100)
            machine.guess("the ")             # → 'c'
            ```

            Stop along the way, to see how it is doing after 1, 10 and 100 rounds in total:

            ```python
            machine = Machine(Kinds.JOINED)
            for rounds in (1, 10, 100):
                machine.train(text, until=rounds, show=False)
            machine.train(text, until=50)     # → error: This machine has done 100 rounds already...
            ```
        """
        check_text(text)
        word = self.brain.TRAIN_WORD
        if rounds is not None and word != "rounds":
            raise MachineError("%s machine has no rounds. %s" % (_a(self.kind).capitalize(),
                               "Use changes=: each change reads 32 pieces of the text." if word else "It counts the text once."))
        if changes is not None and word != "changes":
            raise MachineError("%s machine does not take changes=. %s" % (_a(self.kind).capitalize(),
                               "Use rounds=: each round reads every question." if word else "It counts the text once."))
        if until is not None:
            if word != "rounds":
                raise MachineError("%s machine has no rounds, so no until=." % _a(self.kind).capitalize())
            rounds = self._rounds_to(rounds, until)
        if rounds is not None:
            _whole("rounds", rounds, 0)
        if changes is not None:
            _whole("changes", changes, 1)
        if len(split_letters(text)) <= self.lookback:       # check before anything is touched
            generate_questions(text, self.lookback)
        before = self._remember() if word else None
        self.add_letters(text)
        questions = self.generate_questions(text)
        if word is None:
            self.brain.train(questions)
            return None
        def say(done: int, total: int, loss: float) -> None:
            if not math.isfinite(loss):
                raise MachineError("The numbers grew too large. Try a smaller step.")
            if show and (done == 1 or done == total or done % max(1, total // 10) == 0):
                print("  %s %4d of %d: loss %.3f" % (word[:-1], done, total, loss), flush=True)
        try:
            if word == "rounds":
                self.brain.train(questions, 100 if rounds is None else rounds, say)
                loss = None
            else:
                loss = self.brain.train(text, 500 if changes is None else changes, say)
            self._check_numbers(questions)
        except (OverflowError, ValueError, MachineError):
            self._go_back(before)
            raise MachineError("The numbers grew too large, so nothing was changed. Try a smaller step.") from None
        return loss

    def train_on(self, questions: Questions, rounds: Optional[int] = None, until: Optional[int] = None) -> None:
        """Learn from questions that you picked yourself, as on the worksheets.

        train cuts a text into questions for you. train_on takes the questions you give it, so you can
        follow one or two of them by hand.

        Args:
            questions: pairs of (clue, answer), from generate_questions
            rounds: average and joined: how many changes (1)
            until: average and joined, in place of rounds: train until this many rounds are done in
                total. A loaded machine starts from its saved count

        A counting machine counts the answer after each clue, once. It has no rounds.

        Example:
            ```python
            machine = Machine.load("worksheet-one-card")
            machine.train_on([("the ", "c"), ("he d", "t")], rounds=2)
            ```

            Watch the loss of two questions go down:

            ```python
            machine = Machine.load("worksheet-two-cards")
            two = [("the ", "c"), ("he d", "t")]
            start = machine.average_loss(two)
            machine.train_on(two, rounds=2)
            "%.3f then %.3f" % (start, machine.average_loss(two))    # → '1.741 then 1.351'
            ```

            The same, saying how many rounds are to be done in total:

            ```python
            machine = Machine.load("worksheet-two-cards")
            machine.train_on(two, until=1)
            machine.train_on(two, until=2)
            "%.3f" % machine.average_loss(two)    # → '1.351'
            ```

            A counting machine counts questions you chose:

            ```python
            table = Machine(Kinds.COUNTING, lookback=4)
            table.train_on([("the ", "c"), ("the ", "c"), ("the ", "d")])
            table.explain("the ")
            # → after 'the ' I counted: 'c' 2, 'd' 1
            # → guess: 'c'
            ```
        """
        if self.kind not in ("counting", "average", "joined"):
            raise MachineError("train_on works on the counting, average and joined machines, not on the %s machine." % self.kind)
        questions = self._check_questions(questions)
        if self.kind == "counting":
            if until is not None or rounds not in (None, 1):
                raise MachineError("A counting machine counts each question once. It has no rounds.")
        else:
            rounds = self._rounds_to(rounds, until)
            rounds = 1 if rounds is None else rounds
            _whole("rounds", rounds, 0)
        before = self._remember()
        try:
            self.add_letters([ch for clue, answer in questions for part in (clue, answer) for ch in split_letters(part)])
            for clue, answer in questions:
                self.check_clue(clue, guessing=False)
                self.check_clue(answer, guessing=False)
        except Exception:
            self._go_back(before)
            raise
        if self.kind == "counting":
            self.brain.train(questions)
            return
        try:
            self.brain.train(questions, rounds, lambda *_: None)
            self._check_numbers(questions)
        except (OverflowError, ValueError):
            self._go_back(before)
            raise MachineError("The numbers grew too large, so nothing was changed. Try a smaller step.") from None

    def _remember(self):
        """Everything training can change, so that a failed one can be undone."""
        return self.brain, list(self.letters), copy.deepcopy(self.brain.state())

    def _go_back(self, before) -> None:
        brain, letters, state = before
        self.brain, self.letters = brain, letters
        brain.restore(state)

    def _check_numbers(self, questions: Questions) -> None:
        state = self.brain.state()
        tables = state.get("tables") or [t for t in (state.get("clue"), state.get("answer")) if t]
        if not all(math.isfinite(x) for table in tables for row in table for x in row):
            raise OverflowError
        if self.kind in ("average", "joined"):   # finite, but a score too big to raise e to would break guess
            for key, _ in self.brain.groups(questions):
                pool = self.brain.make_pool([self.brain.cards[i] for i in key])
                if any(abs(sum(map(operator.mul, card, pool))) > 700 for card in self.brain.answers):
                    raise OverflowError

    # --- saving ---
    @staticmethod
    def ready_made() -> List[str]:
        """The names of the machines that come with the library.

        Returns:
            a list of names for Machine.load

        Example:
            ```python
            "sankofa-8" in Machine.ready_made()    # → True
            ```
        """
        return files.ready_made()

    def save(self, name: str, memory: bool = True, about: str = "") -> Path:
        """Save this machine, to load it later. Python and TypeScript read the same files.

        Args:
            name: a short name (goes into the saved/ folder) or a path ending in .json
            memory: not used by these three machines
            about: a note kept in the file

        Returns:
            where it was saved

        Example:
            ```python
            machine = Machine()
            machine.train("the cat sat. the dog ran.", rounds=5, show=False)
            machine.save("mine")
            ```
        """
        if str(name) in KINDS:
            raise MachineError('"%s" is the name of a kind of machine. Save it under another name, such as "my-%s".' % (name, name))
        name = os.fspath(name)
        if name in files.ready_made():
            raise MachineError('"%s" is a ready-made machine. Save yours under another name, such as "my-%s".' % (name, name))
        if not self.letters:
            raise MachineError("I have no cards to save yet. Train me on some text first.")
        state = self.brain.state()
        joined = "".join(self.letters)           # one string, unless cutting it again would not give the same symbols
        alphabet = joined if split_letters(joined) == self.letters else self.letters
        short = name.rsplit("/", 1)[-1].replace(".json", "")
        data = {"id": short, "name": short, "about": about, "alphabet": alphabet, **state}
        return files.write_machine(name, data)

    @_on_machine_or_class
    def load(name: Optional[str] = None) -> "Machine":
        """Load a saved or ready-made machine. No training is needed to use it.

        machine.load(name) fills the machine you already made. Machine.load(name), or just load(name),
        makes a new one. Both give the machine back.

        The file remembers the kind, the settings, the letters and the numbers. You can guess and write at
        once, and train to carry on.

        Args:
            name: a model from Models, a name you saved, or a path

        Returns:
            the Machine

        Example:
            ```python
            machine = Machine()
            machine.load(Models.SANKOFA_8)
            # → <joined machine: lookback=4, numbers_per_card=8, cards_per_letter=2, step=1.5 | 960 numbers | trained>
            machine.guess("the ")             # → 'c'
            ```

            In one line:

            ```python
            Machine.load(Models.SANKOFA_8)
            # → <joined machine: lookback=4, numbers_per_card=8, cards_per_letter=2, step=1.5 | 960 numbers | trained>
            ```

            Start from a ready-made machine and train it on your own words:

            ```python
            machine = Machine.load(Models.SANKOFA_8)
            machine.train("a zebra sat. " * 3, rounds=5, show=False)
            ```

            A name that does not exist lists the ones that do:

            ```python
            Machine.load("nope")              # → error: There is no saved machine "nope". Ready-made ones: ...
            ```
        """

    @classmethod
    def _load(cls, into: Optional["Machine"], name: Optional[str]) -> "Machine":
        if name is None:
            raise MachineError("Load which one? For example load(Models.SANKOFA_8). Ready-made ones: %s"
                               % ", ".join(files.ready_made()))
        if not isinstance(name, (str, os.PathLike)):
            raise MachineError("load needs the name of a saved machine, for example load(Models.SANKOFA_8).")
        kind_given, name = isinstance(name, Kinds), str(os.fspath(name)) if not isinstance(name, Kinds) else str(name)
        if kind_given or name in KINDS:
            raise MachineError('"%s" is a kind of machine, not a saved one. Make it with Machine("%s") and train it, '
                               'or load a model from Models.' % (name, name))
        data = files.read_machine(name)
        kind = files.kind_of(data)
        settings = {"lookback": data["context"], "letters": data["alphabet"]}
        if kind in ("average", "joined"):
            settings.update(numbers_per_card=len(data["clue"][0]), step=data.get("step"),
                            cards_per_letter=1 if data["answer"] is None else 2)
            if "seed" in data:
                settings.update(seed=data["seed"])
        elif kind == "counting":
            if data.get("shorter_clues"):
                settings.update(shorter_clues=True)
            if "seed" in data:
                settings.update(seed=data["seed"])
        else:
            settings.update(numbers_per_card=data["size"], heads=data["heads"], blocks=data["blocks"],
                            step=data["step"], seed=data["seed"])
        Machine._reading_file = True
        try:
            loaded = cls(kind, **settings)
        finally:
            Machine._reading_file = False
        alphabet = data["alphabet"]             # exactly as saved, even a letter written twice: each has a card
        exact = list(split_letters(alphabet) if isinstance(alphabet, str) else alphabet)
        if exact != loaded.letters:
            loaded.letters = exact
            loaded.brain = loaded._Brain(loaded)
        loaded.brain.restore(data)
        loaded._chose_letters = False
        loaded._chosen = {}                          # nobody chose these: they came from the file
        if into is None:
            return loaded
        for what, mine in into._chosen.items():
            if what == "seed" and "seed" not in data:
                continue                             # an older file does not say
            theirs = getattr(loaded, what)
            if mine != theirs:
                raise MachineError('You made a machine with %s %s, but "%s" has %s %s. Make it with Machine() '
                                   'and load again.' % (what, mine, name, what, theirs))     # nothing has changed yet
        if into._chose_letters and into.letters and into.letters != loaded.letters and not into.brain.trained():
            raise MachineError('You chose your own letters, and "%s" has others. Make it with Machine() and load again.' % name)
        chosen = into._chosen
        into.__dict__.update(loaded.__dict__)        # this machine now holds everything that was saved
        into._chosen, into.brain.m = chosen, into
        return into

class Blame:
    """The blame of every number on every card, as find_blame gives it.

    Example:
        ```python
        machine = Machine(Kinds.AVERAGE, letters=COURSE_LETTERS)
        blame = machine.find_blame("the ", "c")
        [round(x, 3) for x in blame.of("t")]    # → [0.076, 0.123]
        ```
    """
    def __init__(self, letters: List[str], cards: Grid, answers: Grid, count: int) -> None:
        """Keep the blame of the clue cards and the answer cards, and how many questions it came from.

        Args:
            letters: the machine's letters
            cards: blame for the clue cards
            answers: blame for the answer cards
            count: how many questions

        Example:
            ```python
            from machine.machine import Blame
            blame = Blame(["a", "b"], [[2.0, -4.0], [0.0, 1.0]], [[0.0, 0.0], [0.0, 0.0]], 2)
            blame.of("a")                     # → [1.0, -2.0]
            ```
        """
        self.letters, self.cards, self.answers, self.count = letters, cards, answers, count

    def __repr__(self) -> str:
        return "<blame for %d letters, from %d questions. Ask .of(letter)>" % (len(self.letters), self.count)

    def of(self, letter: str) -> List[float]:
        """The average blame of the numbers on one letter's clue card.

        Args:
            letter: one letter

        Returns:
            a list of numbers

        Example:
            ```python
            machine = Machine(letters=COURSE_LETTERS)
            machine._warned = True
            "%.3f" % machine.find_blame("the ", "c").of("t")[0]    # → '0.076'
            ```
        """
        return self._average(self.cards, letter)

    def of_answer(self, letter: str) -> List[float]:
        """The average blame of the numbers on one letter's answer card. With one card per letter, it equals of(letter).

        Args:
            letter: one letter

        Returns:
            one blame for each number on the card

        Example:
            ```python
            machine = Machine(Kinds.AVERAGE, cards_per_letter=2, letters=COURSE_LETTERS)
            [round(x, 3) for x in machine.find_blame("the ", "c").of_answer("c")]    # → [-0.264, 0.481]
            ```
        """
        return self._average(self.answers, letter)

    def show(self) -> None:
        """Print the average blame of every number, one row for each letter, as show_cards prints the cards.

        With two cards for every letter, a row holds the blame of the clue card and then of the answer card.

        Example:
            ```python
            Machine(Kinds.AVERAGE, letters="ab", lookback=1).find_blame("a", "b").show()
            # →   'a'      0.646  -0.863
            # →   'b'     -0.179   0.609
            ```
        """
        cards = [self.of(letter) for letter in self.letters]
        answers = cards if self.answers is self.cards else [self.of_answer(letter) for letter in self.letters]
        _rows(self.letters, cards, answers)

    def _average(self, pile: Grid, letter: str) -> List[float]:
        """One letter's row of a pile, divided by the number of questions."""
        if letter not in self.letters:
            raise MachineError("There is no blame for %r: the machine has no card for it. It has these letters: %r" % (letter, "".join(self.letters)))
        return [g / self.count for g in pile[self.letters.index(letter)]]
