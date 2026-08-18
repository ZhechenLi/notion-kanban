# Golden-path demo

This 60–90 second demo shows the whole product promise: the user reviews while
Codex maintains the Notion project record.

## Setup

- Open a small Web App repository in Codex.
- Connect Notion and prepare a board with `Name` and `Status`.
- Start with no mapping for the demo project.

## Script

1. Run `/nk doctor`.
   - Show that the project is unbound and that the check did not change Notion.
2. Run `/nk init` and choose the demo board.
   - Show the verified project-to-board mapping.
3. Say `/nk 新建需求：达到每日动态请求上限后暂停生成服务，静态页面仍然可访问`.
   - Open the new REQ page and show original wording, scope, non-scope, and
     acceptance criteria.
4. Say `/nk 把 REQ-001 拆成任务`.
   - Show the minimal TASK pages linked back to the exact requirement.
5. Update a TASK with implementation and test evidence, then run
   `/nk 上线 REQ-001`.
   - First show the release gate refusing missing production verification.
   - Add production evidence and show the released record.
6. Say `/nk 记录 BUG：达到上限后的提示没有说明明天何时恢复`.
   - Show the BUG linked to the released REQ version and the optional fix TASK.

## What the viewer should understand

- The board is not a separate service.
- Requirement history is not overwritten.
- Tasks explain what Codex actually did.
- Release and production verification are distinct.
- A later bug remains traceable to the exact approved requirement.
