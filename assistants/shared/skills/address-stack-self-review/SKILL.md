---
name: address-stack-self-review
description: >-
  Use when a stack review index or focused recheck report identifies findings
  to address across multiple pull requests or local branches.
---

# Address Stack Self Review

## Overview

Use one stack index or recheck report to address findings on their owning
layers, from tip to base. Finish with a verified linear local stack.

## When to Use

Require one explicit repository-relative path and route by the versioned
heading:

- `# Stack self-review v1` selects every original finding in the verified
  pairs, including advisories. Read the index reference bundled with
  `conduct-stack-self-review`. The linked JSON supplies the findings. A
  stack cleanup request authorizes directly required companion tests and
  documentation in the finding's owning layer.
- `# Stack recheck v1` selects only the items under **Fix now**. Read the
  [recheck report contract](references/stack-recheck-v1.md). The original
  index supplies context and the report pins the current local ranges.

Accept an optional `destination_base` when the caller authorizes a base
update. Resolve it to one full immutable commit ID. Keep the artifact's
original comparisons for finding validation and use the approved destination
for the final local restack.

For an original index, `verification_mode` defaults to `fresh_review`.
Accept `checkpoint` for a coordinated fix pass whose caller will independently
recheck the final ranges. Accept `defer_primary_import=true` from that caller
on either artifact input to keep the verified isolated checkout for the
remaining stages.

In coordinated checkpoint mode with an original index, accept
`deferred_findings` as a list of records with the exact index `layer`,
full `finding_id`, and pending decision `reason`. Validate each pair
against the original index and that layer's linked finding results before
editing. An invalid pair blocks selection. Direct use retains the complete
verified finding selection.

## Quick Reference

| Situation | Handling |
| --- | --- |
| Verified original pair | Select its exact full finding IDs and delegate once per layer with findings |
| Verified recheck report | Reproduce each selected issue and run targeted checks on its owning layer |
| Missing, stale, or mismatched evidence | Report the affected layer and keep its evidence out of remediation |
| Verified edits on one layer | Amend the owning change and apply the verification for the selected input mode |
| Fresh findings | Report them for a separate selection |
| Reverse pass complete | Bring the selected layers into one local parent chain and verify every final range |

## Workflow

1. Resolve the repository and validate the chosen artifact using its
   contract. Use `using-jujutsu` for `.jj/` repositories. For the original
   index, use `using-github` for PR metadata and verify unique mappings,
   order, pinned comparisons, and exact result identities. Stop on ambiguous
   stack membership. Record stale or unavailable rows and continue with
   independently verified layers when safe. For a canonical identity mismatch,
   report the affected layer and mismatching fields so the caller can use
   `conduct-stack-self-review`'s recovery path. For a recheck report, validate
   its digest and baseline index link. Verify the intended order, local
   heads, and comparison bases against
   the current local graph. A moved recheck range blocks cleanup on that
   report. An empty **Fix now** section completes the selection without edits.
2. Map each verified layer to its owning local branch or bookmark and its
   existing revisions. Pin the reviewed objects, the pending lower heads, and
   the selected artifact's bottom comparison base. Inspect the affected
   descendants and their actual workspace files before rewriting. An empty
   workspace commit can have live edits. If a rewrite would affect unrelated
   work, isolate the selected stack in a project-visible repository with its
   own Jujutsu graph and the same pinned objects. Preserve the existing
   workspace registrations, refs, files, and history. The cleanup grant
   covers the selected layers and run-owned scratch artifacts. Moving or
   retiring an existing workspace or abandoning unrelated changes needs a
   separate request. If isolation cannot be prepared within that scope,
   return the blocker with the existing graph intact. Check out the exact
   reviewed tree for each layer and recheck its branch and tree before
   remediation. Record the checkout's actual path relative to the original
   project root. Verify that it resolves inside that root and has the same
   repository identity and pinned layer objects as the artifact.
3. Walk the layers tip to base. For an original index, exclude the validated
   deferred finding IDs from each layer's selection and record those outcomes
   as deferred with their reasons. Hold dependent edits when they cannot be
   separated safely, and continue independent verification. Invoke
   `address-self-review` only for an eligible layer with remaining findings.
   Supply its exact JSON path, the remaining full finding IDs, and recorded
   `additional_standards`. Forward the inventory digest when the index links
   a companion, and pass `allow_companion_tests_and_docs` for the owning layer
   under the user's stack cleanup grant. Pass the selected verification mode.
   Use the pinned range and keep the verified edit plan, outcomes, and review
   links or checkpoint evidence. Distinguish layers with no findings,
   deferred findings, and missing coverage. For a
   recheck report, record any selected item requiring an author decision
   as blocked and continue with the remaining selection. If no items remain,
   report the decisions and verified local ranges without editing. Use
   `resolve-change-scope` and `discover-project-standards` on each selected
   layer to verify its current scope and standards against the report.
   Independently reproduce the layer's selected issues at the pinned tree.
   Before the first edit, compare the live staged and unstaged tree, relevant
   unignored files, and local refs to the pinned checkout again. Block edits
   on drift, including changes left by a reproduction probe. For reproduced
   issues, make the minimal edits on the owning layer and run targeted
   verification. Use the listed paths and, when the user's stack cleanup
   grant applies, companion tests and docs verified under the same conditions
   defined by `address-self-review`. Record each necessary companion path
   and its reason before editing. Preserve blocked items, missing coverage,
   and unselected evidence in the outcome.
4. Check that the changed paths and resulting tree match the authorized edits
   before amending the owning layer with the native VCS. For an original
   index, return the new immutable head to `address-self-review` for its
   selected mode. In checkpoint mode, retain the verified base, head, paths,
   finding outcomes, and focused checks for the independent recheck. For
   recheck cleanup, retain targeted verification at the amendment. In
   Jujutsu, edit existing changes and preserve their change IDs. A rewrite
   can move already processed descendants. Recheck pending lower heads
   against their pinned comparisons and record the processed ranges that
   moved. Refresh affected checks once those parents settle. Report any
   unsafe checkpoint as unverified.
5. Finish locally on the recorded bottom base or the verified, authorized
   `destination_base` when supplied. Verify the selected revisions form one
   single-parent chain in the original PR or branch order. Where a parent
   needs changing, use a scoped `jj rebase` or the repository's native Git
   rebase from base to tip. Confirm the full affected set before each rebase,
   including any automatic descendant rewrites. Resolve conflicts within the
   authorized edits and preserve each layer's own diff, the existing Jujutsu
   change IDs, and the number of changes in the stack.
6. Verify the final ancestry and branch tips, absence of in-scope conflicts,
   and each final PR or branch diff against its intended edits. Re-run the
   checks affected by new parents or conflict resolutions and the applicable
   integration checks. Return original and final branch ranges, applicable
   review links or targeted verification, the dispositions of selected items,
   residual findings, and any blockers or verification limits. If the local
   stack could not be safely made linear or verified, report the specific
   blocker.
7. If remediation was isolated, return the verified isolated checkout and
   ranges when the caller deferred import. For an immediate import, recheck
   the original primary bookmark pins, affected descendants, and their actual
   workspace files. Move only the selected local bookmarks and verify the
   exact imported heads, parent chain, and affected checkout state. If an
   intervening change blocks import, retain the isolated checkout and report
   the blocker.

For a separately authorized base update on an already verified local stack,
revalidate its checkout, order, and full base and head pins, then apply the
restack and final verification steps. Keep the previous comparisons as
historical evidence.

## Fetch isolation

Use read-only hosted metadata and the [Jujutsu fetch guidance](../using-jujutsu/reference.md)
before fetching into a graph with local work. Check the affected tracked
revisions, descendants, and workspace files. Use an independent graph
containing only the selected stack and required bases if unrelated work
could move or the affected set is uncertain. Verify its pins before
amendment or rebase. Before import, recheck the primary pins, descendants,
and workspace files. If the fetch or import cannot safely proceed, retain
the verified checkout and evidence and report the affected operation.

## Evidence in an isolated checkout

A new clone does not contain the project's ignored review artifacts. Before
fixing a layer in an isolated checkout, verify an ignored, untracked artifact
directory inside it using the self-review artifact preflight. Stage the exact
validated index, its linked review pairs, and any required standards or
historical companions there. When the input is a compact recheck report,
include that verified report beside its baseline index. Preserve the
relative layout and filenames.
Create copies exclusively or reuse byte-identical files. Verify the copied
files and their links against the original digests and bindings. Pass paths
relative to the selected checkout to the fixer. Keep the original artifacts
in place. Report any source or destination that fails validation for the
affected layer before editing.

## Checkout and range result

Return the repository identity and the actual verified checkout path relative
to the original project root. For each ordered layer, return its identifier,
owning branch or bookmark, and full final comparison base and head commit IDs.
Include the checkout-relative paths of any staged index and recheck report.
State whether the primary graph already holds the verified stack, import
succeeded, import is deferred, or import is blocked. For deferred or blocked
import, include the verified isolated path and its final ranges. Include the
specific blocker when import is blocked.

After standalone remediation or an authorized standalone restack, save the
[verified stack handoff](references/stack-handoff-v1.md) beside the verified
index in the authoritative checkout. Write it after verifying the final
linear ranges and their evidence. If final checks exist only in tool
output, save their results at the final pins before linking them. Return
the handoff path relative to the original project root. Carry verified
PR mappings and expected published heads, or
record the layer as local-only when that mapping is unavailable. If primary
import is blocked, retain the verified isolated checkout and include its
path, import status, and blocker. A coordinated amendment checkpoint feeds
the caller's independent recheck.

## Boundaries

- Run locally and inline. Use provider reads only; publishing, opening PRs,
  and rewriting remote branches require separate authorization.
- Edit only reproduced, authorized findings on their owning layers. Use the
  exact report pair for an original-index layer and the exact **Fix now**
  selection for a recheck report. Preserve original artifacts, user-owned
  work, and branches outside the selected stack.

## Common Mistakes

- Substituting a newer report for an indexed pair or treating a mismatched
  result ID as an alias.
- Assuming a valid index makes incomplete coverage or changed standards
  eligible for edits.
- Starting with the lowest layer and changing the bases of pending reviews.
- Fresh-reviewing only the last commit of a multi-commit layer.
- Treating a recheck's ideas as edits or revalidating its local pins against
  the old published heads.
- Using a broad revision selector that brings unrelated descendants into
  the restack.

## Related Skills

- `conduct-stack-self-review` defines the index format and writes the handoff.
- `address-self-review` validates and remediates one indexed artifact.
- `resolve-change-scope` and `discover-project-standards` validate a recheck
  layer's comparison and standards.
- `using-github` verifies the PR chain and remote identities.
- `using-jujutsu` supplies local change and rebase semantics.
