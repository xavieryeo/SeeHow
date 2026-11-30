---
name: agent-parity
description: Keep Claude Code and Codex in step in this repo. Use whenever you add, change, rename or delete agent rules or skills (CLAUDE.md, AGENTS.md, .claude/skills/ or .agents/skills/), so that whatever one tool reads, the other reads too.
---

# Keep Claude Code and Codex in step

Claude Code and Codex read different files. This repo keeps one copy of everything and points each tool at it.

| What   | Edit this                | Claude Code reads                                 | Codex reads              |
| ------ | ------------------------ | ------------------------------------------------- | ------------------------ |
| Rules  | `AGENTS.md`              | `CLAUDE.md`, which contains only `@AGENTS.md`     | `AGENTS.md`              |
| Skills | `.agents/skills/<name>/` | `.claude/skills/<name>`, a symlink to that folder | `.agents/skills/<name>/` |

## Rules

- Write rules in `AGENTS.md`, never in `CLAUDE.md`. If a `CLAUDE.md` holds anything besides `@AGENTS.md`, move that text into the `AGENTS.md` beside it.
- A rule for one directory goes in an `AGENTS.md` in that directory, with a `CLAUDE.md` beside it that contains only `@AGENTS.md`.
- Word rules so they hold for both tools. A rule that names one tool's feature also names the other tool's counterpart, or says which tool it applies to.

## Skills

**Add a skill:**

1. Create `.agents/skills/<name>/SKILL.md`. The folder name equals the `name` field: lowercase letters, digits and hyphens.
2. Give it `name` and `description` in the frontmatter; both tools require them. The description says when to use the skill, because both tools choose skills by it. Keep it on one line and under 500 characters.
3. Link it for Claude Code from the repository root:

   ```sh
   ln -s ../../.agents/skills/<name> .claude/skills/<name>
   ```

   Some agent sandboxes protect `.claude/`. If the command is refused, ask the user to run it.

4. If the skill must only run when someone calls it by name, set both switches: `disable-model-invocation: true` in the frontmatter for Claude Code, and in `agents/openai.yaml` for Codex:

   ```yaml
   policy:
     allow_implicit_invocation: false
   ```

**Change a skill:** edit the files under `.agents/skills/<name>/`. The symlink shows the change to Claude Code. If a skill was written as a real folder in `.claude/skills/`, move it to `.agents/skills/` and replace it with the symlink.

**Rename or delete a skill:** change the folder and the symlink together.

**Write the body for both tools:**

- Describe actions and shell commands, not one tool's own tools: write "ask the user", not the name of a question tool.
- Don't write a dollar sign directly before a digit or before the word ARGUMENTS, even in shell snippets or examples. Claude Code replaces those with the skill's arguments, and Codex leaves them as they are. Use named shell variables instead.
- Refer to bundled files by their path under `.agents/skills/<name>/`.

## Other agent configuration

Claude Code settings, hooks and subagents (`.claude/settings.json`, `.claude/agents/`) and Codex configuration (`.codex/config.toml`) have no exact counterpart in the other tool. When the content is instructions, write it as a rule in `AGENTS.md` or as a skill instead, so both tools read it. Otherwise tell the user what the other tool would get, or that it gets nothing, and ask how to proceed.

## Check

Run this from the repository root after every change:

```sh
python3 .agents/skills/agent-parity/check_parity.py
```

It reports:

- `CLAUDE.md` files that hold more than `@AGENTS.md`;
- an `AGENTS.md` without a `CLAUDE.md` beside it, or the reverse;
- skills without a Claude Code symlink, symlinks that point elsewhere, and real folders in `.claude/skills/`;
- a `name` that differs from its folder, and a missing, multi-line or overlong `description`;
- argument placeholders in a `SKILL.md`;
- skills whose two invocation switches disagree.
