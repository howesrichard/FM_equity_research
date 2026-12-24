"""Check that every notebook runs whole, and that its Part A runs without Part B.

For maintainers only: participants do not need to run this. For each notebook it
executes two copies in a temporary folder, each from a fresh kernel:

1. the whole notebook;
2. the notebook cut off at its "# Part B" heading. A notebook with no Part A (its Part B
   heading comes before any numbered section, as in notebook 5) is checked whole only.

No error is allowed except in cells tagged "raises-exception", which fail on
purpose. The notebooks in the repository are not changed. Run it from anywhere:

    python3 tools/check_in_class_path.py            # every notebook
    python3 tools/check_in_class_path.py 4_*.ipynb  # only the ones named

It needs nbconvert, which is not in requirements.txt: "pip install nbconvert".
It takes a minute or two, so it is not part of the test suite.
"""

import re
import shutil
import sys
import tempfile
from pathlib import Path

import nbformat
from nbconvert.preprocessors import CellExecutionError, ExecutePreprocessor

REPOSITORY = Path(__file__).resolve().parent.parent
PART_B = "# Part B: Going further (after class)"
LEFT_OUT = shutil.ignore_patterns(".git", "output", "__pycache__", ".pytest_cache")


def find_notebooks():
    """Return the paths of all course notebooks, relative to the repository."""
    paths = sorted(REPOSITORY.glob("[0-9]_*.ipynb"))
    paths += sorted(REPOSITORY.glob("ai_session/*.ipynb"))
    return [path.relative_to(REPOSITORY) for path in paths]


def part_a_only(notebook):
    """Return a copy of a notebook that stops before its Part B heading."""
    for position, cell in enumerate(notebook.cells):
        if cell.cell_type == "markdown" and cell.source.startswith(PART_B):
            shorter = notebook.copy()
            shorter.cells = notebook.cells[:position]
            return shorter
    raise ValueError(f'no cell starts with "{PART_B}"')


def has_part_a(notebook):
    """Say whether a numbered section comes before the Part B heading."""
    for cell in notebook.cells:
        if cell.cell_type != "markdown":
            continue
        if cell.source.startswith(PART_B):
            return False
        if re.search(r"^## \d+\. ", cell.source, flags=re.MULTILINE):
            return True
    raise ValueError(f'no numbered section and no cell that starts with "{PART_B}"')


def run(notebook, relative_path):
    """Execute a notebook in a fresh copy of the repository. Raises on an error."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "FM_equity_research"
        shutil.copytree(REPOSITORY, copy, ignore=LEFT_OUT)
        start_folder = str((copy / relative_path).parent)
        executor = ExecutePreprocessor(timeout=900, kernel_name="python3")
        executor.preprocess(notebook, {"metadata": {"path": start_folder}})


def main(paths):
    """Check each notebook, whole and Part A alone, and return the number of failures."""
    failures = 0
    for path in paths:
        for label in ("whole notebook", "Part A alone"):
            notebook = nbformat.read(REPOSITORY / path, as_version=4)
            try:
                if label == "Part A alone":
                    if not has_part_a(notebook):
                        print(f"--      {path}: no Part A, checked whole only")
                        continue
                    notebook = part_a_only(notebook)
                run(notebook, path)
                print(f"ok      {path}: {label}")
            except (CellExecutionError, ValueError) as error:
                failures += 1
                print(f"FAILED  {path}: {label}\n{error}")
    return failures


if __name__ == "__main__":
    named = [Path(name).resolve().relative_to(REPOSITORY) for name in sys.argv[1:]]
    sys.exit(1 if main(named or find_notebooks()) else 0)
