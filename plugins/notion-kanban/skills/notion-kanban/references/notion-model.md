# Minimal Notion model

## Board schema

The first version requires only:

| Property | Type | Meaning |
|---|---|---|
| Name | Title | Prefix with `REQ-`, `TASK-`, or `BUG-`. |
| Status | Status or Select | `Not started`, `In progress`, `Done`. Respect equivalent existing labels. |
| Assign | Person, optional | Preserve when present; do not require it. |

Keep relations as clickable page links in page bodies. Do not add a Type or
Relation property merely to satisfy this model. A later explicit migration may
add them.

Allocate the next ID separately for each prefix by reading all matching cards
and choosing `max(existing numeric suffix) + 1`. Search for semantic duplicates
before allocation.

## REQ page

Store:

1. Type, creation date, and current status.
2. Original request in the user's wording.
3. User, scenario, problem, and intended outcome.
4. Complete requirement for this independent version.
5. Scope and non-scope.
6. Acceptance criteria.
7. Constraints and confirmed product decisions.
8. Research document links.
9. Previous and next REQ links when versioned.
10. Linked TASK and BUG pages.
11. Release target, deployment evidence, launch date, production verification,
    and known issues.

Do not mutate the substantive requirement to represent a later version. Create
a new REQ with a new ID and full current requirement, then cross-link both pages.
Operational facts for the same version, such as task links and release evidence,
may be appended.

## TASK page

Store:

1. Exact parent REQ link.
2. One concrete deliverable.
3. Implementation or execution plan.
4. Append-only progress log with dates.
5. Problems, decisions, and resolutions.
6. Files, commits, tests, screenshots, deployment links, or other evidence.
7. Completion conclusion and unresolved items.

TASK can cover implementation, design, focused research, testing, or deployment.
It must not redefine the parent requirement.

## BUG page

Store:

1. Exact affected REQ version and release/environment.
2. Observed behavior, expected behavior, and reproduction steps.
3. Evidence such as screenshots or logs.
4. Severity and user impact.
5. Linked fix TASKs.
6. Fix and production-verification evidence.

A changed expectation is a new REQ, not a BUG. A mismatch with the approved
expectation is a BUG.
