---
name: review-and-fix-stack
description: >-
  Use when a pull request or local branch stack needs an independent review,
  remediation, and a focused follow-up, often across different agent providers.
---

# Review and Fix a Stack

## Overview

Coordinate a full stack review, a fix pass, a focused recheck of the restacked
local heads, and one bounded cleanup pass. Carry reviewed ranges and evidence
between stages in one saved handoff.

## When to Use

Start with a PR endpoint range, explicit PR list, or local revision range.
Require the chosen `reviewer` and `fixer` providers, with optional model
choices. Accept the existing checkout, `additional_standards`, and
`artifact_directory` inputs from `conduct-stack-self-review`. To resume,
accept the explicit repository-relative path to the saved run handoff.

```text
$review-and-fix-stack <first-pr-url> <last-pr-url> reviewer=claude-code fixer=codex
$review-and-fix-stack resume .reviews/self-review/<timestamp>-stack-run.md
```

## Quick Reference

| Stage | Role | Input and result |
| --- | --- | --- |
| Review | Reviewer | Stack request → original stack index |
| Fix | Fixer | Original index → verified linear local ranges and finding outcomes |
| Recheck | Reviewer | Original index and verified local ranges → focused recheck report |
| Cleanup | Fixer | Recheck report with **Fix now** items → verified final local ranges and item outcomes |

## Start or resume

Identify the repository root shared by the stages and use the existing
artifact-directory preflight. Save one `# Stack review run v1` Markdown note
in that ignored directory as `<UTC-timestamp>-stack-run.md`. Create it
exclusively. Store the repository identity, original range and review
options, chosen roles and models, worker access results, stage status,
original local refs, verified final ranges, and exact artifact paths. Use
repository-relative links within the review directory. Keep provider
authentication and machine-specific checkout paths out of the note.

On resume, validate the note's path, repository identity, and stage records.
The note routes the workflow. Validate referenced artifacts and compare the
last verified local pins against the actual checkout before relying on them.
When there are multiple candidate pins or artifacts, establish the intended
ones before continuing.

Before launching a stage, append `.active` to the run note's filename and
create that ignored file exclusively to reserve the run. Record `in progress`
with the input pins. Record an asynchronous child's opaque task ID in the note
as soon as dispatch returns, before following its continuation. Keep the
reservation while the stage is active. Save the verified result and next
stage before releasing it.

On resume after an interruption, reconcile the recorded task ID with the
host's continuation or terminal result. Follow host rules for checking task
state. For inline work, establish that the prior session has ended. Before
retrying or advancing a mutation, establish that its previous worker has
ended, then inspect the result, native VCS operations, current ranges and
tree, and available verification. Recover a checkpoint only when its
identity and verification are established. Retry only when the checkout
reproduces the original pins and expected clean tree. If worker liveness or
the edit outcome is uncertain, report the interruption and keep the stage
reserved. An unchanged checkout alone cannot establish that a worker ended.

## Run the stages

In T3, check orchestration capabilities and resolve the exact requested
providers and optional models. The session that invoked the skill coordinates
fresh child tasks in sequence. Use the native child tool for same-provider
work where supported and T3 `delegate_task` in asynchronous mode for
cross-provider work. Give each child its role, exact inputs, verification
goal, and permitted scope. Take pins from the verified run artifacts rather
than transcribing them into a second source of truth. Use the host's declared
`delegate_task` arguments. Checkout selection for a delegated task uses
`isolation` where available. `workspaceStrategy` belongs to top-level
thread launch.
Each child performs the assigned stage inline and returns its result to the
coordinator. A blocked child returns its diagnostic, evidence, and edit state
through its task result. The coordinator alone uses thread-control tools and
owns the shared note and stage transitions.
Keep the review and recheck read-only with respect to tracked files and
refs. Follow the active task's continuation signal and verify its result
before starting the next task. If a requested provider is unavailable, report
the role and provider and retain the handoff for resumption.

Before dispatch, stage the required skill references, `review_identity.py`,
digest-linked evidence, and explicitly selected standards at their pinned
revisions in the project's verified ignored run directory. Check the staged
standards against their recorded digests. The worker's first action is to prove it can read those
inputs from its actual workspace and create output in the approved directory.
Start the stage's checks after this probe passes. If access fails, return the
specific path and operation to the coordinator for the same run to resume.
The review and recheck write scope is the run's reports and verification
outputs. Record observations there. Provider memory and session files are
outside the stage. Give a fixer access to its authorized owning layers and
run-owned scratch artifacts. Existing workspace registrations, unrelated
refs, and their history are outside the fix grant.

Record workspace observations from the worker's live checks. The presence
or absence of a local environment such as `.venv` in an earlier note does
not establish scope. Correct discrepancies in the handoff and verify the
actual configured checks. Treat tooling changes as invalidating only the
check evidence that used them.

In a standalone session without T3 delegation, run one stage when the
session matches its selected role's provider and any explicit model choice.
Return the same handoff path and name the next role and provider. If the
current session cannot take the next role, return the handoff for that role.

1. **Review.** Invoke `conduct-stack-self-review` with the requested stack
   and review options. Before dispatching the fixer, independently verify
   scope and standards identities from the pinned inputs with the staged
   calculator. Verify the index and current layer pins. For a serialization
   or ordering mismatch, use `conduct-stack-self-review`'s recovery path for
   the affected layers. Preserve incomplete evidence and other limitations.
2. **Fix.** Invoke `address-stack-self-review` on that exact index. Record
   the pre-fix refs and the result map with each final local base and head,
   owning-layer disposition, and amendment checkpoint check. Verify the
   effect of the worker's operations on existing workspace registrations
   and unrelated refs before accepting the result. Carry forward
   the fixer workspace and whether the verified heads were imported into
   the primary graph. If import is blocked, keep the project-visible isolated
   checkout available and record its path, exact pins, and the blocker.
   Advance to recheck using the checkout whose local stack and lineage
   verified. An interrupted or unverified restack leaves recheck blocked.
3. **Recheck.** Use the original index as baseline evidence and the fix
   result's local ranges as the review scope. Carry the PR identifiers for
   ownership. Use `resolve-change-scope` and `discover-project-standards` to
   validate the final comparison and standards. Validate the linked inventory
   evidence and recompute standards for each final layer. Treat amendment
   checks as checkpoint evidence. Compare corresponding original and restacked
   patches, read the follow-up edits and affected callers, and check whether
   fixes survive in higher layers. Rerun relevant tests, probes, or replays.
   Give each original finding its disposition at the final pins. Write the
   compact Markdown report using the recheck contract bundled with
   `address-stack-self-review`. Include evidence-backed cleanup items in
   **Fix now** and choices that need the user's judgment under
   **Author decisions**. An empty cleanup selection completes the local run
   with the verified ranges and all remaining decisions and checks visible.
4. **Cleanup.** Invoke `address-stack-self-review` on the exact recheck
   report. Verify the local pins, selected item dispositions, targeted checks,
   and resulting linear stack. Before carrying any original finding's
   disposition forward, check that its evidence still applies to the
   post-cleanup ranges. Refresh checks affected by the edits or restack. If a
   fix no longer holds, record it as unresolved. If the remaining evidence
   cannot establish its disposition, record it as unverified. Store this
   final verification with the new ranges in the run note and complete the
   cleanup round.

## Output

Return the run handoff path, original index, and recheck report once available.
Summarize the final branch ranges and checkout, original and cleanup finding
dispositions, and whether the primary graph has the verified heads. Report
the author decisions and outstanding tests, data checks, or hosted changes
before publication. In manual mode, identify the next provider alongside
the resume path.

## Boundaries

- Execute one provider stage at a time. Confirm pins and artifact identities
  on every handoff, including between standalone sessions.
- A new run authorizes the scoped local edits and restacks in this workflow.
  Publication and remote changes require a separate request.
- Keep the original review pairs and the focused recheck as distinct evidence.
  Assign only the recheck's **Fix now** selection to cleanup.

## Common Mistakes

- Letting the coordinating model replace an explicitly selected reviewer or
  fixer when a provider is unavailable.
- Rechecking the published PR heads when the verified fixes are still local.
- Starting another write stage based only on a working-copy revision after
  an interruption.
- Sending optional ideas to cleanup or repeating the full stack review for a
  focused follow-up.

## Related Skills

- `conduct-stack-self-review` writes the original stack index.
- `address-stack-self-review` applies the original and recheck selections and
  verifies a linear local stack.
- `resolve-change-scope` and `discover-project-standards` validate the
  follow-up comparison and standards.
