# Command contract

## Initialization and discovery

| Invocation | Behavior |
|---|---|
| `/nk init` | Detect the active project. Bind an existing board URL or, after explicit authorization, create a new board from the minimal model. Save and verify the mapping. |
| `/nk doctor` | Diagnose the local registry, Notion access route, mapped board, and compatible schema without changing the board. |
| `/nk` | Resolve the active project and show a read-only summary. |
| `/nk status` | Same as `/nk`, with counts plus active, blocked, and recently changed cards. |

## Requirements, tasks, and bugs

| Invocation | Behavior |
|---|---|
| `/nk 新建需求：<request>` | Preserve the user's original wording, draft one independent REQ, and create it after the target and content are clear. |
| `/nk 调整 REQ-001：<change>` | Create a new REQ; link `previous requirement` and `supersedes`. Do not rewrite REQ-001 as the new version. |
| `/nk 把 REQ-001 拆成任务` | Read the exact REQ, propose a minimal task split, and create the confirmed TASK pages. |
| `/nk 更新 TASK-002：<progress>` | Append verified progress, problems, resolutions, and evidence. Change Status only when requested or unambiguous. |
| `/nk 记录 BUG：<observation>` | Identify the affected REQ version and environment, then create the BUG. Create a fix TASK only when authorized. |
| `/nk 上线 REQ-001` | Check required TASKs, deployment evidence, and production verification. Record release only when all gates pass. |
| `/nk sync` | Synchronize current Codex work into one unambiguous TASK; do not guess or silently create. |

## Maintenance

| Invocation | Behavior |
|---|---|
| `/nk open REQ-001` | Return the exact page link and a short summary. |
| `/nk list bugs REQ-001` | List BUGs linked to the exact requirement version. |
| `/nk clear` | Preview the mapped board and affected count, then confirm before moving cards to Trash. Preserve the database and views unless the user explicitly includes them. |

Use `/nk` as the primary prefix. Treat `/tb` and `/taskboard` as exact
compatibility aliases. Accept natural language after the prefix; these examples
define intent, not a rigid parser grammar.
