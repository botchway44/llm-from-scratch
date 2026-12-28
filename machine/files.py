"""Saved machines are JSON files."""

from typing import List
from .shapes import SavedMachine

import json
from pathlib import Path
from .errors import MachineError

READY = Path(__file__).resolve().parent / "ready"            # ready-made machines
SAVED = Path("saved")                                           # yours go here, in the folder you run from

def ready_made() -> List[str]:
    """The names of the machines that come with the library, already trained or ready to train.

    Returns:
        a list of names, for Machine.load

    Example:
        ```python
        from machine.files import ready_made
        ready_made()                      # → ['no-order-8', 'one-card-2', 'sankofa-8', ...]
        ```
    """
    return sorted(p.stem for p in READY.glob("*.json"))

def read_machine(name: str) -> SavedMachine:
    """Find a saved machine file and read what is in it. It looks for the path you give,
    then in your "saved" folder, then among the ready-made machines.

    Args:
        name: a name or a path

    Returns:
        the file's contents, as a dictionary

    Example:
        ```python
        from machine.files import read_machine
        data = read_machine("sankofa-8")
        sorted(data)[:4]                  # → ['about', 'alphabet', 'answer', 'clue']
        data["context"], len(data["alphabet"])    # → (4, 24)
        ```
    """
    for path in (Path(name), SAVED / (name + ".json"), READY / (name + ".json")):
        if path.suffix == ".json" and path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise MachineError('There is no saved machine "%s". Ready-made ones: %s' % (name, ", ".join(ready_made())))

def write_machine(name: str, data: SavedMachine) -> Path:
    """Write a machine to a file. A name goes into the "saved" folder; a name ending in
    .json is used as the path itself.

    Args:
        name: where to save
        data: what to save

    Returns:
        the path it wrote

    Example:
        ```python
        import tempfile
        from machine.files import write_machine, read_machine
        folder = tempfile.mkdtemp()
        path = write_machine(folder + "/tiny.json", {"hello": "world"})
        path.name                         # → 'tiny.json'
        read_machine(str(path))           # → {'hello': 'world'}
        ```
    """
    path = Path(name) if name.endswith(".json") else SAVED / (name + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path

def kind_of(data: SavedMachine) -> str:
    """Which of the three machines a saved file holds.

    Args:
        data: the file's contents

    Returns:
        the kind's name

    Example:
        ```python
        from machine.files import kind_of
        kind_of({"pooling": "average"})    # → 'average'
        kind_of({"pooling": "join"})      # → 'joined'
        ```
    """
    if "kind" in data:
        return data["kind"]
    return "joined" if data["pooling"] == "join" else "average"
