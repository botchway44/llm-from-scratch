"""Small language models you can open up. One line at the top is enough:

    ```python
    sankofa = load(Models.SANKOFA_8)
    sankofa.guess("the ")             # → 'c'
    ```

That gives you:
    Machine              make a new machine
    load                 load a saved or ready-made one
    Kinds                the three kinds of machine
    Models               the machines that come ready-made
    ready_made           their names
    read_text            read a file of your own, or data.txt
    generate_questions   cut a text into (clue, answer) pairs
    COURSE_LETTERS       the course's 24 letters
    MachineError         what the library raises, with a message that says what to do

"import machine" works too, and then you write machine.Machine(). The inner pieces are imported by name
when you want them:
    from machine.shares import turn_into_shares
"""

from .cards import COURSE_LETTERS
from .errors import MachineError
from .kind_names import Kinds
from .machine import Machine
from .models import Models
from .text import generate_questions, read_text

# People naturally write  machine = machine.Machine()  and from then on "machine" is their own machine,
# not the library. So a machine carries the simple things too, and the next line still works.
for _name, _thing in (("Machine", Machine), ("Kinds", Kinds), ("Models", Models),
                      ("COURSE_LETTERS", COURSE_LETTERS), ("MachineError", MachineError)):
    setattr(Machine, _name, _thing)

load = Machine.load
ready_made = Machine.ready_made

__all__ = ["Machine", "load", "Kinds", "Models", "ready_made", "read_text", "generate_questions", "COURSE_LETTERS", "MachineError"]
