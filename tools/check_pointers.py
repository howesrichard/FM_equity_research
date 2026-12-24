"""Check that pointers such as "notebook 3, section G2" lead to a real heading.

For maintainers only: participants do not need to run this. It reads the
notebooks, the Markdown files, the modules, the tests and the tools, and checks:

1. "notebook N, section M" and "notebook N, exercise M" (also with several
   sections, as in "sections 1 to 3" or "sections 5 and 6"), and the same the other way
   round, "section M of notebook N";
2. "section M" and "exercise M" on their own, inside a notebook, and "task sheet (section M)";
3. links to files in Markdown text.

Pointers to another day ("Day 3 notebook 2, section 8") are listed at the end and
not checked, because their targets are in other repositories. CONTENT_REVIEW.md is
left out: it quotes the old notebooks. Run it from anywhere, with no extra library:

    python3 tools/check_pointers.py
"""

import json
import re
import sys
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parent.parent
LABEL = r"G?\d+"
LIST = rf"{LABEL}(?:(?:, | and | to |, and ){LABEL})*"
WITH_NOTEBOOK = re.compile(
    rf"(?P<day>Day \d,? )?[Nn]otebook (?P<notebook>\d)(?: of today)?,? "
    rf"(?P<kind>section|exercise)s? (?P<labels>{LIST})"
)
OF_NOTEBOOK = re.compile(
    rf"\b(?P<kind>[Ss]ection|[Ee]xercise)s? (?P<labels>{LIST}) (?:of|in) notebook (?P<notebook>\d)"
)
TASK_SHEET = re.compile(rf"task sheet \((?P<kind>section) (?P<labels>{LIST})\)")
ALONE = re.compile(rf"\b(?P<kind>[Ss]ection|[Ee]xercise)s? (?P<labels>{LIST})")
OTHER_DAY = re.compile(r"Day [13456]\b[^.;|\n]{0,60}")
LINK = re.compile(r"\]\((?!https?:|#|mailto:)([^)#\s]+)")


def read_cells(path):
    """Return a list of (place, text, is_markdown) for one file."""
    if path.suffix != ".ipynb":
        return [("", path.read_text(encoding="utf-8"), path.suffix == ".md")]
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
    return [
        (f" cell {position}", "".join(cell["source"]), cell["cell_type"] == "markdown")
        for position, cell in enumerate(cells)
    ]


def headings(path):
    """Return the section labels and the exercise labels of one notebook."""
    text = "\n".join(text for _, text, is_markdown in read_cells(path) if is_markdown)
    sections = set(re.findall(rf"^## ({LABEL})\. ", text, flags=re.MULTILINE))
    exercises = set(re.findall(r"^### Exercise (\d+)", text, flags=re.MULTILINE))
    return {"section": sections, "exercise": exercises}


def expand(labels):
    """Turn "1 to 3" into ["1", "2", "3"] and "5 and G2" into ["5", "G2"]."""
    wanted = re.findall(LABEL, labels)
    for start, end in re.findall(rf"({LABEL}) to ({LABEL})", labels):
        prefix = "G" if start.startswith("G") else ""
        numbers = range(int(start.lstrip("G")), int(end.lstrip("G")) + 1)
        wanted += [f"{prefix}{number}" for number in numbers]
    return sorted(set(wanted))


def main():
    """Print every pointer that does not resolve and return how many there are."""
    numbered = {path.name[0]: path for path in REPOSITORY.glob("[0-9]_*.ipynb")}
    known = {number: headings(path) for number, path in numbered.items()}
    task_sheet = REPOSITORY / "task_sheet.ipynb"
    known["task sheet"] = headings(task_sheet)
    files = sorted(numbered.values()) + [task_sheet] + sorted(REPOSITORY.glob("ai_session/*.ipynb"))
    for pattern in ("*.md", "*.py", "data/*.md", "tests/*.py", "tools/*.py", "ai_session/*.md"):
        files += sorted(REPOSITORY.glob(pattern))
    checked, broken, other_days = 0, [], []

    for path in files:
        if path.name == "CONTENT_REVIEW.md":
            continue
        own = headings(path) if path.suffix == ".ipynb" else None
        name = path.relative_to(REPOSITORY)
        for place, text, is_markdown in read_cells(path):
            for match in OTHER_DAY.finditer(text):
                other_days.append(f"{name}{place}: {match.group().strip()}")
            named = [(match, match["notebook"]) for match in WITH_NOTEBOOK.finditer(text)
                     if not match["day"] or match["day"][4] == "2"]
            named += [(match, match["notebook"]) for match in OF_NOTEBOOK.finditer(text)]
            named += [(match, "task sheet") for match in TASK_SHEET.finditer(text)]
            for match, target in named:
                for label in expand(match["labels"]):
                    checked += 1
                    if label not in known.get(target, {}).get(match["kind"].lower(), ()):
                        broken.append(f"{name}{place}: {match.group()} ({label})")
            if own is not None:
                rest = TASK_SHEET.sub("", OF_NOTEBOOK.sub("", WITH_NOTEBOOK.sub("", text)))
                rest = re.sub(r"Day \d[^.\n]*?sections? [^.\n]*", "", rest)
                for match in ALONE.finditer(rest):
                    for label in expand(match["labels"]):
                        checked += 1
                        if label not in own[match["kind"].lower()]:
                            broken.append(f"{name}{place}: {match.group()} ({label})")
            if is_markdown:
                for target in LINK.findall(text):
                    checked += 1
                    if not (path.parent / target).exists():
                        broken.append(f"{name}{place}: link to {target}")

    print("Pointers to other days (not checked):")
    for line in other_days:
        print(f"  {line}")
    print(f"\n{checked} pointers checked, {len(broken)} to look at:")
    for line in broken:
        print(f"  {line}")
    return len(broken)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
