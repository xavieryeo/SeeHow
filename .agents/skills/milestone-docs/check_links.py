"""Report broken relative links and anchors in docs/design/*.md.

Run from the repository root. Prints one line per problem and exits 1 if
there are any.
"""

import pathlib
import re
import sys

DOCS = pathlib.Path("docs/design")


def slug(heading: str) -> str:
    """GitHub-style anchor for a Markdown heading."""
    heading = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return heading.replace(" ", "-")


def anchors(path: pathlib.Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    return {slug(h) for h in re.findall(r"^#+\s+(.*)$", text, re.MULTILINE)}


def main() -> int:
    problems = []
    for doc in sorted(DOCS.glob("*.md")):
        for target in re.findall(r"\]\(([^)\s]+)\)", doc.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:", target):
                continue
            file_part, _, anchor = target.partition("#")
            path = (doc.parent / file_part).resolve() if file_part else doc.resolve()
            if not path.exists():
                problems.append(f"{doc}: missing file {target}")
            elif anchor and path.suffix == ".md" and anchor not in anchors(path):
                problems.append(f"{doc}: missing anchor {target}")
    print("\n".join(problems) or "All links resolve.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
