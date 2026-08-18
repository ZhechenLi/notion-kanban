---
name: notion-kanban
description: Manage one Notion Kanban per project for requirements, implementation tasks, releases, and bugs. Use whenever a message starts with /nk, /tb, or /taskboard, or when the user asks Codex to initialize, diagnose, bind, inspect, create, update, synchronize, release, or clean a Notion project Kanban. Keep REQ, TASK, and BUG records traceable while the user primarily browses and Codex performs the board operations.
---

# Notion Kanban

Operate one lightweight Notion Kanban for the active project. Use `/nk` as the
primary message prefix. Treat `/tb` and `/taskboard` as compatibility aliases,
and accept natural Chinese or English after any prefix.

## Resolve the active project

1. Determine the project root with `git rev-parse --show-toplevel` when inside a
   Git repository; otherwise use the current working directory.
2. Run:

   ```bash
   python3 "${CODEX_HOME:-$HOME/.codex}/skills/notion-kanban/scripts/notion_kanban_registry.py" resolve \
     --path /absolute/project/path
   ```

3. Use only the returned board. Never infer another project from similar page
   names or search results.
4. If no mapping exists, route to `/nk init`. Do not write to Notion until the
   user chooses an existing board or explicitly authorizes creating one.

Use `bind`, `list`, `unbind`, `validate`, and `doctor` from the same script for
registry maintenance. Never store Notion tokens in the registry.

## Choose the Notion access surface

Before each Notion operation, query available and deferred tools for the Notion
connector. Prefer it when callable. If it is not callable, use an authenticated
browser session that can access the mapped board. Do not confuse an account-level
connection with a connector tool being available in the current task.

If neither route works, report the exact missing capability. Do not ask the user
to restart or create a new Codex task unless that is the only verified recovery.

## Interpret commands

Read [commands.md](references/commands.md) for the supported command contract.
The core operations are:

- `/nk` or `/nk status`: read-only board summary.
- `/nk init`: bind or create the active project's board.
- `/nk doctor`: diagnose local mapping, connector, board access, and schema.
- `/nk 新建需求：…`: create an independent REQ document.
- `/nk 把 REQ-xxx 拆成任务`: create linked TASK documents.
- `/nk 更新 TASK-xxx：…`: append execution progress and update status when
  explicitly requested.
- `/nk 记录 BUG：…`: create a BUG linked to an exact REQ.
- `/nk sync`: synchronize the current Codex work with an unambiguous TASK.
- `/nk 上线 REQ-xxx`: verify tasks, deployment, and production evidence before
  recording the requirement as released.

Natural wording wins over strict flags. Ask only when the target project, card,
or requested mutation cannot be determined safely.

## Diagnose setup

For `/nk doctor`, run the registry's `doctor --path` command first. Then verify
the active Notion access surface without changing the board:

1. Confirm that a Notion connector or authenticated browser route is callable.
2. Open the exact mapped board.
3. Confirm that `Name` and `Status` exist and that the current status values can
   represent not started, in progress, and done.
4. Report local readiness, access readiness, and schema readiness separately.

Never write to the board merely to test access.

## Preserve the information model

Read [notion-model.md](references/notion-model.md) before creating or changing
cards.

- `REQ` defines what must exist and how it will be accepted. Each changed
  version is a new independent REQ page; never overwrite an older requirement
  to represent a new version.
- `TASK` records one concrete piece of implementation, design, research,
  testing, or deployment work for an exact REQ.
- `BUG` records observed behavior that does not match an approved, exact REQ
  version. Create fix TASKs when work is required.
- Keep preliminary research as an ordinary Notion document and link it from the
  REQ. Do not add a Research card type to the board.

`TASK Done` never proves `REQ Released`. Mark a REQ done only after its required
tasks, deployment, and production verification are complete.

## Write safely

1. Read the mapped board and its schema before mutation.
2. Search for duplicates before allocating an ID or creating a page.
3. Use the minimal existing schema. Do not add, rename, or remove database
   properties or views unless explicitly requested.
4. Append execution logs and evidence. Do not erase earlier progress or problems.
5. For delete, clear, archive-all, or cross-project moves, show the exact target
   and affected count, then obtain confirmation immediately before mutation.
6. After every external write, re-read the board or page and verify title,
   status, relation links, and the changed content. Return the resulting page
   link. Tool success alone is not completion.

## Synchronize Codex work

For `/nk sync`, use an exact card ID mentioned in the current task when
available. Otherwise compare the active work with non-done TASK titles in the
mapped board. If exactly one candidate is credible, present it before writing;
if several are plausible, list them and ask the user to choose. Never create a
new TASK merely because no match was found unless the user authorizes creation.

Append only verified facts: work performed, files or commits, tests, deployment
evidence, blockers, decisions, and unresolved issues. Distinguish local
completion from deployment and production verification.

## Report results

Keep the user-facing response compact:

- active project and board;
- cards created or updated, with links;
- verified status;
- blockers or unrun gates.

Do not expose connector internals, registry implementation details, or raw tool
output unless they explain a real blocker.
