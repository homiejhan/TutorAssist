"""Where the database tools find the lessons, the maps, the textbook text and the PDF generator.

The lesson database ships with the app in ``tutorassist/template/database/`` (the app copies
it into every workspace as ``database/``). These tools live in the repo's
``scripts/database/`` and work on the shipped copy. Each location can be overridden with an
environment variable.

``BOOKTEXT`` is the per-page text of the tutor's textbooks (``pdftotext``, one file per
book). It is never part of the repo; by default it's read from the workspace's
``.work/other/booktext``.
"""
import os
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parents[2]


def _env(name, default):
    return Path(os.environ[name]).expanduser() if os.environ.get(name) else Path(default).expanduser()


DB = _env("DATABASE", REPO / "tutorassist" / "template" / "database")
MAPS = _env("MAPS", REPO / "tutorassist" / "template" / "maps")
GEN = _env("WORKSHEET_GEN", REPO / "tutorassist" / "studio" / "worksheet_gen.py")
BOOKTEXT = _env("BOOKTEXT", "~/TutorAssist/.work/other/booktext")
BUILD = _env("DATABASE_BUILD", REPO / "scripts" / "database" / "_build")
CED = TOOLS / "ced"
