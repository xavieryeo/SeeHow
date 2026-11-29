---
name: milestone-docs
description: Hand the design docs in docs/design/ over between milestones. Check that they are true of the app at the end of the current milestone, then rewrite them to the next milestone's intent. Run only when asked to close a milestone or start the next one.
disable-model-invocation: true
---

# Milestone handover for the design docs

The design docs in `docs/design/` hold the intent of the current milestone. When the milestone ends, everything in them is true of the app. When the next milestone starts, they are rewritten to its intent. The writing rules in `AGENTS.md` apply throughout.

## 1. Agree the scope

- Ask which milestone is closing and which one starts, unless the request says so.
- Get the next milestone's scope from the user, or from its GitHub milestone and issues when `gh` is signed in. The docs no longer carry later milestones, so they are not a source.
- Earlier design text for the next milestone may be in git history (`git log -S "<phrase>" -- docs/design`). Reuse its wording where it still fits the scope.
- When an item has no clear milestone, decide by the scope, cut it if it is not clearly in, and list it in the report.

## 2. Close the current milestone

1. Read every file in `docs/design/`.
2. Check each statement against the code, tests and configuration: `frontend/`, `src-tauri/`, `tests/` and `.github/`.
3. List every statement that is not true yet, with `file:line` and what the app does instead.
4. List the open questions that are still open.
5. Stop and report. The user decides, item by item, whether the app changes or the statement goes. Don't edit the docs to match the app on your own.

## 3. Write the next milestone

- **Only the next milestone.** Describe what will be true at its end. Delete material for later milestones outright: don't park it, tag it or mark it as later. Git history keeps it.
- **Plain intent.** Write "X does Y". No Status, Date or "Changes need" headers; no Proposed, Accepted, Planned, Built or To build; no status or milestone columns; no "current state", "gaps" or follow-up sections; no milestone tags in the text.
- **Every doc, including the design philosophy and creative direction.** Trim principles, worked examples, mood items and signature moments to what the milestone exercises.
- **Unbuilt work** stays only when the milestone needs it, and it then becomes milestone work. Drop the rest.
- **Proposals become intent.** A proposed value, or an open question with a proposed answer, is written as the decision.
- **Open questions** stay only when the milestone must settle them, in an "Open questions" section at the end of the doc.
- **The README** names the milestone and has a short section describing it.
- **Guardrails** are numbered from G-01 with no gaps. Before renumbering, run `git grep -n -E "G-[0-9]{2}" -- . ':!docs/design'` and stop if anything outside the design docs cites them. Replace old numbers in ascending order, so that no new number is renumbered again.

## 4. Check

1. Leftover wording. Only the README should name the milestone:

   ```sh
   grep -n -i -E "proposed|proposal|planned|to build|accepted|current state|\bM[0-9]+\b" docs/design/*.md
   ```

2. Links and anchors:

   ```sh
   python3 .agents/skills/milestone-docs/check_links.py
   ```

   A link to a file that exists only on another branch is reported. Mention it rather than removing the link.

3. Formatting. Use the Prettier version pinned in `package.json`. The repo's format script does not cover the docs, so name the files:

   ```sh
   pnpm exec prettier --write docs/design/*.md
   ```

   Without `node_modules`, run `npx --yes prettier@<pinned version> --write docs/design/*.md` from a temporary directory.

## 5. Report

- what was deleted, by doc;
- unbuilt work that became milestone work;
- the open questions left for the milestone;
- items cut because they had no clear milestone, so the user can restore any of them;
- broken links that were already there.

Don't commit unless asked.
