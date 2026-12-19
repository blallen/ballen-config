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
Require the chosen `reviewer` and `fixer` providers. Each role can specify a
model, reasoning effort, and runtime. Accept the existing checkout,
`additional_standards`, and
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
options, resolved role settings, worker access results, stage status,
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
with the input pins. As soon as dispatch returns, record its opaque task ID,
host-returned child link and environment when available, effective provider,
model, reasoning effort, and runtime, plus the checkout location relative to
the project root and input pins. Use host identifiers and links as returned.
Save this record before following the continuation. Keep the reservation
while the stage is active. Save the verified result and next stage before
releasing it.

On resume after an interruption, reconcile the recorded dispatch with the
host's continuation or terminal result. Older notes can use the recorded
task ID. Follow the host's continuation and cancellation rules. A cancellation
request keeps the stage reserved until termination is confirmed. For inline
work, establish that the prior session has ended. A terminated read-only
stage can be replaced using the same verified inputs and available evidence.
Before replacing a writer or advancing its result, inspect the files, refs,
native VCS operations, and verification. Continue from a verified checkpoint,
or retry after verifying the original pins and clean tree. If liveness or the
edit outcome remains uncertain, report it and keep the stage reserved.

## Run the stages

In T3, resolve the requested role settings against the host's orchestration
capabilities before dispatch. The invoking session coordinates fresh tasks
in sequence. Use the native child tool for same-provider work when it
supports the chosen settings. Use asynchronous `delegate_task` for
cross-provider work and settings or isolation that require delegation.
Use the host's declared model and provider options. For a delegated stage,
honor an explicit `runtimeMode` and default to `auto` where the host and
user permit it. If an explicitly requested setting is unavailable, record
the role and setting and retain the handoff.

Give each child its role, exact inputs, verification goal, and permitted
scope. Use the pins in the verified run artifacts and the host's declared
checkout selection. Use `isolation` where available for delegated tasks.
`workspaceStrategy` belongs to top-level thread launch.
Each child performs the assigned stage inline and returns its result to the
coordinator. A blocked child returns its diagnostic, evidence, and edit state
through its task result. The coordinator alone uses thread-control tools and
owns the shared note and stage transitions.
Keep the review and recheck read-only with respect to tracked files and
refs. Follow the active task's continuation signal and verify its result
before starting the next task.

### Worker preflight

Before dispatch, stage the required skill references, `review_identity.py`,
digest-linked evidence, and pinned standards in the verified ignored run
directory. Include the applicable tool guidance from `using-jujutsu` and
`using-uv`. Verify the staged standards against their recorded digests.

The worker starts by checking the actual checkout and the operations it
needs there:

- Review and recheck read the pinned objects and staged artifacts and verify
  they can write the run's reports and verification outputs. Use snapshot-free
  Jujutsu reads for immutable comparisons.
- Fix and cleanup verify that the owning checkout and native VCS write paths
  are within their grant, including colocated Git metadata where applicable.
  Check with read-only inspection and run-owned scratch probes before
  rewriting selected refs. Preserve unrelated refs, registered workspaces,
  and their history.
- Either role checks the configured verification command, effective
  interpreter or environment, and required writable cache and output paths
  in that checkout. Use an equivalent run-local cache when supported. A
  recorded `.venv` path alone establishes neither tool access nor review scope.

Record these observations and identify the specific operation and path or
service for any gap. A missing prerequisite limits the work that depends
on it. Continue independent work under the existing grant and keep required
access outside that grant visible. Treat tooling changes as invalidating only
the check evidence that used them. Keep provider memory and session files
outside the stage.

### Stage sequence

In a standalone session without T3 delegation, run one stage when the
session matches its selected role's provider and explicit settings.
Return the same handoff path and name the next role and provider. If the
current session cannot take the next role, return the handoff for that role.

Surface an author decision when the evidence shows that the answer changes
an upcoming edit or verification step. Give the affected layer, dependent
action, and consequences before asking. Continue independent authorized
work while that action waits. Carry the answer into the affected stage
and record any remaining advisory choices in the report.

1. **Review.** Invoke `conduct-stack-self-review` with the requested stack
   and review options. Before dispatching the fixer, independently verify
   scope and standards identities from the pinned inputs with the staged
   calculator. Verify the index and current layer pins. For a serialization
   or ordering mismatch, use `conduct-stack-self-review`'s recovery path for
   the affected layers. Preserve incomplete evidence and other limitations.
   For a changed producer–consumer contract, use the review's coverage
   evidence to identify the affected reader and representative input.
   Surface decisions that could change the proposed fix or replay.
2. **Fix.** Invoke `address-stack-self-review` on that exact index with
   `verification_mode=checkpoint` and `defer_primary_import=true`. For each
   unresolved decision that affects an indexed fix, identify the dependent
   full finding IDs and pass `deferred_findings` with their layers and
   reason. Retain the complete index. If the dependent scope cannot be
   separated safely, hold the affected fix work and continue independent
   verification. Record deferrals on the original finding IDs in the run
   note. Pass the full `destination_base` for an authorized, verified base
   update once its dependent decisions are settled. Record the pre-fix refs,
   per-layer checkpoint evidence, verified
   local ranges, checkout-relative artifact paths, and import status. Before
   accepting the result, verify the actual project-relative checkout and
   pins, the linear stack, and the effect on existing workspace registrations
   and unrelated refs. An interrupted or unverified restack leaves recheck
   blocked.
3. **Recheck.** Use the original index as baseline evidence and the fix
   result's local ranges as the review scope. Carry the PR identifiers for
   ownership. Use `resolve-change-scope` and `discover-project-standards` to
   validate the final comparison and standards. Validate the linked inventory
   evidence and recompute standards for each final layer. Compare the
   original and restacked patches, review the follow-up edits and affected
   callers, and check whether fixes survive in higher layers. Carry forward
   prior evidence only when the relevant patch, files, standards, tools, and
   check inputs still match. Run relevant checks and, for a material
   contract change, the smallest representative replay through the actual
   consumer under the existing grant. Record the code heads exercised, input
   version or digest, result, and coverage limits. Historical replays retain
   their original code and input pins. Use amendment checks as checkpoint
   evidence and determine original finding
   dispositions on the verified restacked ranges. Write the compact recheck
   report defined by `address-stack-self-review`. Include evidence-backed
   cleanup items in **Fix now**, user choices in **Author decisions**, and
   record ideas and verification limits. An empty cleanup selection
   completes local verification at those pins.
4. **Cleanup.** Invoke `address-stack-self-review` on the exact recheck
   report with `defer_primary_import=true`. Verify the local pins, selected
   item dispositions, targeted checks, and resulting linear stack. Before
   carrying a finding disposition forward, check that its evidence applies to the
   post-cleanup ranges. Refresh checks affected by the edits or restack. If a
   fix no longer holds, record it as unresolved. If the remaining evidence
   cannot establish its disposition, record it as unverified. Store this
   final verification with the new ranges in the run note and complete the
   cleanup round.

### Verified checkout handoff

Use the verified checkout and recorded ranges from the fix result for later
stages. Check its actual path, repository identity, tree, and pins at each
handoff. If import is deferred or blocked, coordinate from the preserved
isolated checkout. Validate the staged index, pairs, and required companions
there. Stage any missing inputs by the stack skill's evidence rules, record
their checkout-relative paths, and write the compact recheck beside its
baseline index. Give cleanup that exact verified report in the same checkout.
Keep that checkout through any authorized publication.
When reconciling the completed run with the primary graph, apply
`address-stack-self-review`'s import checks to the original primary pins,
affected descendants, and live workspace files. Record the verified imported
ranges or leave the isolated checkout available with its path, ranges, and
the specific blocker.

### Final findings and handoff

After a verified recheck with no cleanup or after verified cleanup, record one
current disposition per original full finding ID in the run note. Link the
supporting recheck and cleanup evidence that applies to the final ranges.
When their ranges move, refresh affected evidence and keep earlier results
as history. Count those final dispositions and keep the author decisions and
coverage limits visible even when **Fix now** is empty.

Write and link the
[verified stack handoff](../address-stack-self-review/references/stack-handoff-v1.md)
at those final local pins. Use the authoritative checkout and its linked
evidence. After an authorized restack, refresh the affected results and
write a handoff at the resulting verified heads.

### Authorized base updates and publication

Record the authorization and full ID of any new base. If the request arrives
after the fix, use `address-stack-self-review`'s restack and final verification
steps on the verified local ranges. Recheck the rebased ranges before carrying
forward dispositions or relying on a prior cleanup selection. Bind any
remaining cleanup selection to a fresh compact report at the new pins. Rerun
checks affected by changed parents, conflict resolutions, or layer
interactions. When full review evidence needs refreshing on local ranges,
verify the mapping from repository-qualified PRs to their owning local
branches and order. Pass the verified original index as `prior_index_path`
to `conduct-stack-self-review` only for layers whose mapping satisfies the
index contract. If prior evidence cannot be mapped, review the verified
current ranges without relying on it. Keep any layer whose current ownership
is unclear unavailable for edits. Preserve the original PR identifiers in
the compact recheck.

When the user authorizes publication, pass the final verified handoff and
the granted destinations to `publish-reviewed-stack`. Link the returned
publication receipt from the run note. If publication needs a base update,
use the authorized rebase and affected-evidence checks above and return the
new handoff to the publisher. For a partial publication of the same
handoff, pass the prior receipt and let the publisher reconcile fresh refs.
Use the verified handoff as the local result when the user's request ends
with review or cleanup.

## Output

Return the run note, original index, recheck report, and verified stack
handoff once available. Summarize the final branch ranges and checkout,
the verified finding dispositions and cleanup outcomes, and whether the
primary graph has the verified heads. Report
the author decisions and outstanding tests or data checks. For a publication
attempt, link its receipt and summarize the observed hosted heads, targets,
and check states from that receipt. In manual mode, identify the next
provider alongside the resume path.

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
- `publish-reviewed-stack` publishes the verified final handoff when authorized.
- `resolve-change-scope` and `discover-project-standards` validate the
  follow-up comparison and standards.
