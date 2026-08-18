# Contributing

Contributions that make setup more reliable, keep the workflow lightweight, or
improve REQ/TASK/BUG traceability are welcome.

Before opening a pull request:

1. Keep user-specific board URLs, registry data, tokens, and absolute paths out
   of commits and test fixtures.
2. Preserve the rule that Notion is the requirement record and code/deploy links
   are implementation evidence.
3. Do not add new required Notion properties without a migration design and an
   explicit compatibility reason.
4. Add or update a positive and negative activation case when trigger behavior
   changes.
5. Run the checks documented in the README.

Use focused commits and explain the user-visible behavior in the pull request.
