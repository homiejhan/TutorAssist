"""What the app does by itself, without Claude: understand a typed request and act on it.

The parts, so another way of understanding (the local model, ``local.py``) can reuse the rest:

* ``understand.py`` turns a message into *actions*: plain dicts such as
  ``{"op": "cover", "student": "Ana", "ids": ["A1.9.4"]}``. It uses rules, not a model, and
  is strict: a request it can't read in full becomes ``{"op": "claude", ...}``, and one that
  could mean several things becomes a question. It never writes anything.
* ``topics.py`` turns words ("the first two", "2.4", "partial fractions", "everything before
  fluids") into topic ids on the student's own maps.
* ``request.py`` reads requests about documents; ``makers.py``, ``papers.py``, ``bank.py`` and
  ``drills.py`` make them from checked problems, and ``grading.py`` marks answers.
* ``actions.py`` carries actions out (one roster save per message, with an undo record) and
  writes the reply.

``handle()`` is the whole thing, for ``runs.py``.
"""
from .actions import Reply, undo
from .core import Context, handle

__all__ = ["Context", "Reply", "handle", "undo"]
