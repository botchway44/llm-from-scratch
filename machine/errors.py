"""The error that tells you how to put things right."""

class MachineError(ValueError):
    """The mistake this library raises. Its message says in plain words what to do.
    It is a kind of ValueError, so you can catch it.

    Returns:
        an error

    Example:
        ```python
        try:
            Machine("magic")
        except MachineError as problem:
            print(problem)
        # → There is no "magic" machine. Choose one of: counting, average, joined
        ```
    """
