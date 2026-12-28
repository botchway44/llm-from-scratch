"""Text in, practice questions out."""


import unicodedata
from pathlib import Path
from typing import List, Tuple
from .errors import MachineError

DATA = Path(__file__).resolve().parent / "data"         # the texts that come with the library

def read_text(name: str) -> str:
    """Read your own file, or one that comes with the library.

    Args:
        name: a path, or 'data.txt' (small) or 'big.txt'

    Returns:
        the whole text

    Example:
        ```python
        read_text("data.txt")[:14]        # → 'the little cat'
        ```
    """
    name = str(name)
    path = Path(name) if Path(name).is_file() else DATA / name
    if not path.is_file():
        raise MachineError('I cannot find "%s". Texts that come with the library: %s'
                           % (name, ", ".join(sorted(p.name for p in DATA.glob("*.txt")))))
    return path.read_text(encoding="utf-8")

def split_letters(text: str) -> List[str]:
    """Cut text into the symbols you see. Each is one letter to a machine, even when the computer
    stores it as several pieces: an accent on a letter, a skin colour on an emoji, a family, a flag.

    Args:
        text: any string

    Returns:
        a list of symbols

    Example:
        ```python
        from machine.text import split_letters
        split_letters("hi 👩🏾‍💻🇬🇭")        # → ['h', 'i', ' ', '👩🏾‍💻', '🇬🇭']
        ```
    """
    if isinstance(text, list):              # already cut: write hands over its letters one by one
        return text
    if text.isascii():
        return list(text)
    out, joining = [], False
    for ch in text:
        n = ord(ch)
        glue = bool(out) and (joining or unicodedata.category(ch)[0] == "M"       # accents and other marks
                              or n == 0x200D                                     # "join with the next one"
                              or 0x1F3FB <= n <= 0x1F3FF                         # skin colours
                              or 0xE0020 <= n <= 0xE007F                         # tags, used in some flags
                              or (0x1F1E6 <= n <= 0x1F1FF and len(out[-1]) == 1  # the second half of a flag
                                  and 0x1F1E6 <= ord(out[-1]) <= 0x1F1FF))
        if glue:
            out[-1] += ch
        else:
            out.append(ch)
        joining = n == 0x200D
    return out

def check_text(text: str) -> None:
    """Stop with a clear message if this is not text, or is a file name where the text should be.

    Args:
        text: what was given

    Example:
        ```python
        from machine.text import check_text
        check_text("the cat sat.")
        check_text("data.txt")
        # → error: "data.txt" looks like a file name. Use read_text("data.txt") first.
        ```
    """
    if not isinstance(text, str):
        raise MachineError("I need text, such as \"the cat sat.\"")
    if len(text) < 60 and text.count(" ") < 2 and "\n" not in text and text.endswith((".txt", ".md", ".csv", ".json")):
        raise MachineError('"%s" looks like a file name. Use read_text("%s") first.' % (text, text))

def generate_questions(text: str, lookback: int = 4) -> List[Tuple[str, str]]:
    """Take a few letters as the clue; the next letter is the answer. Then slide along by one.

    Args:
        text: any string
        lookback: how many letters in a clue

    Returns:
        a list of (clue, answer) pairs

    Example:
        ```python
        generate_questions("the cat", 4)    # → [('the ', 'c'), ('he c', 'a'), ('e ca', 't')]
        ```
    """
    check_text(text)
    symbols = split_letters(text)
    if len(symbols) <= lookback:
        raise MachineError("I need at least %d letters: %d for the clue, 1 for the answer."
                           % (lookback + 1, lookback))
    return [("".join(symbols[i:i + lookback]), symbols[i + lookback]) for i in range(len(symbols) - lookback)]
