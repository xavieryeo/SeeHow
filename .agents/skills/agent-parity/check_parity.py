"""Check that Claude Code and Codex read the same rules and skills.

Run from the repository root. Prints one line per problem and exits 1 if
there are any.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys

IMPORT = "@AGENTS.md"
SOURCE = pathlib.Path(".agents/skills")
CLAUDE = pathlib.Path(".claude/skills")
DESCRIPTION_LIMIT = 500
# Claude Code substitutes these in a skill's text; Codex does not.
PLACEHOLDER = re.compile(r"\$(ARGUMENTS|\d)")


def repo_files() -> list[pathlib.Path]:
    """Tracked and untracked files, without ignored ones such as node_modules."""
    listing = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [pathlib.Path(line) for line in listing.splitlines()]


def frontmatter(path: pathlib.Path) -> dict[str, str] | None:
    """Top-level keys of the YAML frontmatter. Indented lines continue a value."""
    match = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    if not match:
        return None
    fields: dict[str, str] = {}
    key = None
    for line in match.group(1).splitlines():
        if line[:1] in (" ", "\t") and key:
            fields[key] = f"{fields[key]} {line.strip()}".strip()
            fields[f"{key}#lines"] = "many"
            continue
        key, sep, value = line.partition(":")
        if not sep:
            key = None
            continue
        key = key.strip()
        fields[key] = value.strip().strip("\"'")
    return fields


def check_rules(problems: list[str]) -> None:
    files = set(repo_files())
    for path in sorted(files):
        if path.name == "CLAUDE.md":
            if path.read_text(encoding="utf-8").strip() != IMPORT:
                problems.append(f"{path}: holds more than {IMPORT}; move the text to {path.parent / 'AGENTS.md'}")
            if path.parent / "AGENTS.md" not in files:
                problems.append(f"{path}: no AGENTS.md beside it")
        elif path.name == "AGENTS.md" and path.parent / "CLAUDE.md" not in files:
            problems.append(f"{path}: no CLAUDE.md beside it containing only {IMPORT}")


def check_skill(skill: pathlib.Path, problems: list[str]) -> None:
    name = skill.name
    manifest = skill / "SKILL.md"
    if not manifest.is_file():
        problems.append(f"{skill}: no SKILL.md")
        return
    fields = frontmatter(manifest)
    if fields is None:
        problems.append(f"{manifest}: no frontmatter")
        return
    if fields.get("name") != name:
        problems.append(f"{manifest}: name is {fields.get('name')!r}, folder is {name!r}")
    description = fields.get("description", "")
    if not description or description in (">", "|", ">-", "|-"):
        problems.append(f"{manifest}: no one-line description")
    elif "description#lines" in fields:
        problems.append(f"{manifest}: description spans several lines; keep it on one")
    elif len(description) > DESCRIPTION_LIMIT:
        problems.append(f"{manifest}: description is {len(description)} characters; keep it under {DESCRIPTION_LIMIT}")
    for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        if PLACEHOLDER.search(line):
            problems.append(f"{manifest}:{number}: Claude Code replaces this argument placeholder; Codex doesn't")

    claude_explicit = fields.get("disable-model-invocation", "").lower() == "true"
    policy = skill / "agents" / "openai.yaml"
    codex_explicit = policy.is_file() and bool(
        re.search(r"^\s*allow_implicit_invocation:\s*false\b", policy.read_text(encoding="utf-8"), re.M)
    )
    if claude_explicit != codex_explicit:
        problems.append(
            f"{skill}: invocation differs: Claude Code {'explicit only' if claude_explicit else 'implicit allowed'}, "
            f"Codex {'explicit only' if codex_explicit else 'implicit allowed'}"
        )

    link = CLAUDE / name
    if not link.is_symlink():
        problems.append(f"{skill}: Claude Code can't see it; run: ln -s ../../{SOURCE}/{name} {link}")
    elif link.resolve() != skill.resolve():
        problems.append(f"{link}: points to {link.resolve()}, not {skill}")


def check_skills(problems: list[str]) -> None:
    if SOURCE.is_dir():
        for skill in sorted(p for p in SOURCE.iterdir() if p.is_dir()):
            check_skill(skill, problems)
    if CLAUDE.is_dir():
        for entry in sorted(CLAUDE.iterdir()):
            if not entry.is_symlink():
                problems.append(f"{entry}: a real folder; move it to {SOURCE / entry.name} and link it")
            elif not (SOURCE / entry.name).is_dir():
                problems.append(f"{entry}: no matching skill in {SOURCE}")


def main() -> int:
    problems: list[str] = []
    check_rules(problems)
    check_skills(problems)
    print("\n".join(problems) or "Claude Code and Codex are in step.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
