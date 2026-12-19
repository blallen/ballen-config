---
name: publish-reviewed-stack
description: >-
  Use when the user authorizes pushing a verified pull-request stack from a
  saved verified stack handoff or resuming its partial publication.
---

# Publish a Reviewed Stack

## Overview

Push the exact locally verified heads to their existing GitHub PR branches.
Accept a verified stack handoff from standalone remediation or coordinated
review. Record the heads, targets, and checks reported by GitHub after
publication.

## When to Use

Require one explicit repository-relative handoff path and authorization for
the selected destinations. An optional `prior_publication_path` identifies a
receipt for the same handoff when resuming. Use the
[verified stack handoff](../address-stack-self-review/references/stack-handoff-v1.md)
and [publication receipt](references/stack-publication-v1.md) formats.

```text
$publish-reviewed-stack .reviews/self-review/<timestamp>-stack-handoff-<digest>.md
```

## Quick Reference

| Observation | Action |
| --- | --- |
| Hosted head and target match the recorded expectation | Publish the verified local head within the authorized selection |
| Hosted head already matches the intended head and target | Record it as already present |
| Same target ref advanced, with the evidence still valid | Keep the reviewed base and report the drift |
| Head or target changed, or candidate compatibility is uncertain | Reconcile before publishing the affected layer |
| Push outcome is partial or uncertain | Read back hosted refs before attempting any remaining updates |

## Workflow

1. **Verify the handoff.** Validate its path, digest, and linked evidence.
   Verify final comparison pins, branch tips, linear ancestry, and final
   verification in the recorded checkout. Amendment checkpoints need the
   subsequent recheck before publication. Use `using-jujutsu` for Jujutsu
   repositories. A local layer without verified hosted refs needs a verified
   mapping and expected head in a new handoff. For a retry, verify the
   previous receipt and its binding to the same handoff.
2. **Check the destinations and selection.** Use `using-github` to read each
   existing PR, its repository-qualified head and target refs, and fresh
   branch heads. Compare the targets and published heads to the handoff.
   Only treat an exact intended head on the verified target as already
   present. Reconcile a different head or target before publishing that
   layer. Resolve which lower heads are required by the selected layers.
   Use the user's push grant for those exact destinations and updates.
3. **Keep the reviewed base.** For an internal stack target, check the mapping
   to the exact verified lower head. Before a dependent push, verify that
   head on the forge or include the exact lower update in the same atomic
   push. For a same-ref base advance beyond
   the selected stack, publish the reviewed heads when they remain
   mergeable, the relevant patch and verification inputs still support the
   result, and repository policy permits it. Confirm the move is an
   ancestral advance of the previously checked target tip. A non-ancestral
   move requires reconciliation. Record the reviewed base and checked
   target tip. If GitHub's verdict is for an older head, check the
   reviewed candidate against the observed base in a disposable native
   repository. In Jujutsu, perform a scoped probe rebase on the selected
   changes in that graph and inspect conflict and verification effects.
   Keep publication bound to the original verified heads. A conflict,
   relevant input change, required base update, or unavailable compatibility
   check leaves the affected layer pending with the reason. Return an
   authorized base update to the restack owner for a linear rebase, affected
   checks, and a new verified handoff.
4. **Preview and push.** Verify that the proposed refs and commit IDs match
   the authorized selection. For Jujutsu, establish the expected remote
   tracking heads with the [fetch isolation guidance](../using-jujutsu/reference.md#check-the-graph-before-fetching).
   Use a separate transport graph with the exact verified objects and
   bookmarks when fetching could move the authoritative checkout. Recheck
   the expected tracking heads and intended local pins after fetching.
   Inspect `jj git push --dry-run` with the explicit remote and bookmarks.
   After fetching and immediately before each push, read the hosted head,
   target mapping, and full current base tip again. If the base differs from
   the tip checked for eligibility, reassess the change and affected
   verification before proceeding. Use Jujutsu's tracked leases or an
   explicit expected-head lease for rewritten refs in Git. Push base to tip
   or together atomically where supported. If a lower update fails, pause
   dependent pushes.
5. **Read back and report.** Read each PR's hosted head, target, and check
   state for the observed head. Record exact successful updates and any
   pending, blocked, or uncertain layers. When a push outcome is unclear,
   reconcile the live refs before retrying. Already-present heads and
   targets must revalidate on each retry. Save the publication receipt in
   the handoff directory. Derive the summary from its readback and report
   any unresolved target change, base drift, or checks still pending.

## Boundaries

- Use the existing push authorization for the verified destinations. PR
  descriptions, review replies, reviewer requests, draft changes, merges,
  and builds each use their own authorized workflow.
- Treat the handoff and its links as local evidence. Validate the links and
  prove the hosted targets and exact pins before using them for any update.
- Keep the verified checkout, ranges, and evidence available for recovery.
  Report pending or unavailable check evidence at the observed head.

## Common Mistakes

- Treating a new commit on the same target branch as an instruction to rebase.
- Fetching into a graph that can rewrite unrelated work.
- Replacing the expected lease after seeing unexpected remote changes.
- Reporting a fixer's SHA or checks from an earlier head as the hosted result.

## Related Skills

- `address-stack-self-review` produces or refreshes the verified local handoff.
- `using-jujutsu` supplies safe graph operations and push mechanics.
- `using-github` verifies GitHub identity, PR refs, and hosted outcomes.
