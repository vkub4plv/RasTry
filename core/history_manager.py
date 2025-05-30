# core/history_manager.py

"""
HistoryManager: Command pattern for undo/redo, with memento-style stacks.

Patterns Used:
- Command: Encapsulates filter application as command objects.
- Memento (simplified): Enables undo/redo by storing command history.
"""

class HistoryManager:
    """
    Manages undo and redo stacks for command objects (typically image/filter operations).

    Patterns:
        - Command (stores and executes Command objects)
        - Memento (restores state by calling Command.undo)
    """

    def __init__(self):
        """Initialize with empty undo and redo stacks."""
        self._undo_stack = []
        self._redo_stack = []

    def do(self, command):
        """
        Execute a new command and add it to the undo stack.
        Clears redo stack.

        Args:
            command (Command): Command object with execute() and undo().
        """
        command.execute()
        self._undo_stack.append(command)
        self._redo_stack.clear()

    def undo(self):
        """
        Undo the most recent command, if possible.
        Moves it to the redo stack.
        """
        if not self._undo_stack:
            return
        command = self._undo_stack.pop()
        command.undo()
        self._redo_stack.append(command)

    def redo(self):
        """
        Redo the last undone command, if possible.
        Moves it back to the undo stack.
        """
        if not self._redo_stack:
            return
        command = self._redo_stack.pop()
        command.execute()
        self._undo_stack.append(command)

    def can_undo(self):
        """
        Check if there is anything to undo.

        Returns:
            bool: True if undo is possible.
        """
        return len(self._undo_stack) > 0

    def can_redo(self):
        """
        Check if there is anything to redo.

        Returns:
            bool: True if redo is possible.
        """
        return len(self._redo_stack) > 0
