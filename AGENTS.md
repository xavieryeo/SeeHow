# Working in this repository

- Keep persistent guidance in this repository: rules in this file, procedures as skills in `.agents/skills/`. Don't save guidance to an agent's own memory, such as Claude's auto memory.
- Claude Code and Codex read the same rules and skills. When you add, change, rename or delete either, follow the `agent-parity` skill.
- When a rule in the docs is unwanted, delete it outright. Don't reword it with caveats, commentary or new instructions. Propose deletions first, and add explanatory text only when asked.
- When a rule appears in several docs or in a GitHub issue, find every copy and remove them together.
- Keep the upstream Ant Design references and their licence verbatim.
- Use the [ui-design skill](.agents/skills/ui-design/SKILL.md) for frontend implementation and review, including desktop UI changes outside `frontend/`.
- Say "app UI", or name the part (title bar, status bar, UI text), instead of "chrome". "Chromium" stays when it means the engine.
