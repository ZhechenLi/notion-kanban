# Notion Kanban

**You review. Codex runs the board.**

Notion Kanban is a lightweight Codex skill for keeping project requirements,
implementation work, releases, and production bugs traceable in an existing
Notion board. It is designed for solo builders and small teams who already use
Notion and do not want another task-management service.

> Alpha: the core workflow and local project-to-board registry are usable. The
> onboarding and clean-install path are still being hardened.

## What it does

- Keeps one Notion Kanban per project.
- Separates requirements (`REQ`), implementation work (`TASK`), and observed
  defects (`BUG`).
- Preserves every requirement version as an independent document.
- Links implementation, deployment, production verification, and later bugs
  back to the exact requirement.
- Lets the user primarily browse and approve while Codex performs board updates.
- Uses the existing Notion connector or an authenticated browser session; it
  does not run a separate taskboard server.

## Install in Codex

Add this repository as a plugin marketplace, then install the plugin:

```bash
codex plugin marketplace add ZhechenLi/notion-kanban
codex plugin add notion-kanban@notion-kanban
```

Start a new Codex task after installation so the skill is loaded.

The skill needs a Notion access route in Codex. Connect Notion through the
Codex plugin/connector UI, or keep an authenticated Notion page available to the
in-app browser. Credentials and Notion tokens are never stored by this project.

## Five-minute first run

From the project you want to manage:

```text
/nk doctor
/nk init
/nk 新建需求：给低流量 Web App 增加请求上限和暂停服务
/nk 把 REQ-001 拆成任务
```

`/nk init` asks you to choose an existing board. Creating a new Notion board or
changing database properties always requires explicit authorization.

The minimum compatible board has:

| Property | Type |
|---|---|
| `Name` | Title |
| `Status` | Status or Select |
| `Assign` | Person, optional |

Equivalent status labels are supported when they can represent not started, in
progress, and done.

## Commands

| Command | Result |
|---|---|
| `/nk` or `/nk status` | Show the mapped board and current work. |
| `/nk doctor` | Diagnose mapping, Notion access, and schema without writing. |
| `/nk init` | Bind the current project to a chosen Notion board. |
| `/nk 新建需求：…` | Create a versioned REQ document. |
| `/nk 把 REQ-001 拆成任务` | Create linked implementation TASKs. |
| `/nk 更新 TASK-001：…` | Append verified progress and evidence. |
| `/nk 上线 REQ-001` | Record release only after deployment and production checks. |
| `/nk 记录 BUG：…` | Link an observed defect to the exact released REQ. |
| `/nk sync` | Sync current Codex work to one unambiguous TASK. |

`/tb` and `/taskboard` remain compatibility aliases.

## Data and safety

The local registry contains project roots and user-provided Notion board URLs.
It is stored outside this repository at:

```text
${CODEX_HOME:-$HOME/.codex}/notion-kanban/boards.json
```

- Registry files are written with user-only permissions.
- Tokens, cookies, and browser credentials are never stored.
- The repository contains no personal board mapping.
- The skill reads the mapped board before writing and reads back every write.
- Destructive operations require a preview and immediate confirmation.
- `TASK Done` does not mean `REQ Released`; production verification is separate.

## Remove

Remove the installed plugin:

```bash
codex plugin remove notion-kanban
```

This does not delete or modify any Notion page. To remove local project mappings,
delete `boards.json` yourself after reviewing it, or unbind projects one at a
time with the bundled registry script.

## Development

Run the deterministic checks with Python 3.10+:

```bash
python3 -m unittest discover -s tests -v
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py \
  plugins/notion-kanban/skills/notion-kanban
python3 ~/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py \
  plugins/notion-kanban
```

See [docs/demo.md](docs/demo.md) for the golden-path demo and
[CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

## License

[MIT](LICENSE)
