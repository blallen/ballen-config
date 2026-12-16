---
name: address-stack-self-review
description: >-
  Use when a stack review index identifies original findings to address across
  multiple pull requests or local branches.
---

# Address Stack Self Review

## Overview

Use one stack index to address original findings on the owning layers, from
tip to base. Finish with a verified linear local stack.

## When to Use

Require one explicit repository-relative path to a stack index such as
`.reviews/self-review/<timestamp>-stack-<digest-prefix>.md`. Invoking this
skill with that index selects every original finding in its verified pairs,
including advisories. Read the index reference bundled with
`conduct-stack-self-review`. The index supplies report paths and ordering;
the linked JSON supplies the findings. A stack cleanup request also
authorizes directly required companion tests and documentation in the
finding's owning layer.

## Quick Reference

| Situation | Handling |
| --- | --- |
| Verified original pair | Select its exact full finding IDs and delegate once per layer with findings |
| Missing, stale, or mismatched evidence | Report the affected layer and keep its evidence out of remediation |
| Verified edits on one layer | Amend the owning change and fresh-review the full layer against its original base |
| Fresh findings | Report them for a separate selection |
| Reverse pass complete | Bring the selected layers into one local parent chain and verify every final range |

## Workflow

1. Resolve the repository and verify the index and its references using the
   index contract. Use `using-github` for PR metadata and `using-jujutsu`
   for `.jj/` repositories. Verify unique layer mappings, order, pinned
   branch heads and comparison bases, and exact result identities before
   making edits. Stop on ambiguous stack membership. Record unavailable or
   stale rows and continue with independently verified layers when safe.
   For a canonical identity mismatch, report the affected layer and
   mismatching fields so the caller can use `conduct-stack-self-review`'s
   recovery path.
2. Map each verified layer to its owning local branch or bookmark and its
   existing revisions. Pin the reviewed objects, the pending lower heads, and
   the original bottom comparison base. Inspect the affected descendants and
   their actual workspace files before rewriting. An empty workspace commit
   can have live edits. If a rewrite would affect unrelated work, isolate the
   selected stack in a project-visible repository with its own Jujutsu graph
   and the same pinned objects. Preserve the existing workspace
   registrations, refs, files, and history. The cleanup grant covers the
   selected layers and run-owned scratch artifacts. Moving or retiring an
   existing workspace or abandoning unrelated changes needs a separate
   request. If isolation cannot be prepared within that scope, return the
   blocker with the existing graph intact. Check out the exact reviewed tree
   for each layer and recheck its branch and tree before remediation.
3. Walk the index from top to bottom. For each eligible layer with findings,
   invoke `address-self-review` with the exact JSON path, all full finding IDs
   from it, and the recorded `additional_standards`. Forward the inventory
   digest when the index links a companion, and pass
   `allow_companion_tests_and_docs` for the owning layer under the user's
   stack cleanup grant. Use the original pinned range for reproduction.
   `address-self-review` owns artifact, freshness, coverage, evidence, and
   edit-authority validation. Carry its verified edit plan, dispositions,
   review links, and any zero findings or missing coverage forward.
4. At the verified-edit handoff from `address-self-review`, check that the
   changed paths and resulting tree match the authorized edits. Amend the
   owning layer with the native VCS and return the new immutable head for
   its one full-layer fresh review. In Jujutsu, edit existing changes and
   preserve their change IDs. A rewrite can move already processed descendants.
   Recheck pending lower heads against their original comparisons and record
   which processed layers need rechecking against new bases. If an edit
   cannot be safely checkpointed within scope, report it as unverified.
5. Finish locally on the original bottom base. Verify the selected revisions
   form one single-parent chain in the original PR or branch order. Where a
   parent needs changing, use a scoped `jj rebase` or the repository's native
   Git rebase from base to tip. Confirm the full affected set before each
   rebase, including any automatic descendant rewrites. Resolve conflicts
   within the authorized edits and preserve each layer's own diff. Preserve
   the existing Jujutsu change IDs and number of changes in the stack.
6. Verify the final ancestry and branch tips, absence of in-scope conflicts,
   and each final PR or branch diff against its intended edits. Re-run the
   checks affected by new parents or conflict resolutions and the applicable
   integration checks. Return original and final ranges, fresh review links,
   the dispositions of the original findings, residual findings, and any
   blockers or verification limits. If the local stack could not be safely
   made linear or verified, report the specific blocker.
7. If remediation was isolated, return the verified local heads to the
   primary graph after rechecking the original bookmark pins and the current
   effects on other workspaces. Move only the selected local bookmarks and
   verify the exact imported heads, parent chain, and affected checkout
   state. If an intervening change blocks this handoff, retain the isolated
   checkout and report its path, final ranges, and the blocker.

## Boundaries

- Run locally and inline. Use provider reads only; publishing, opening PRs,
  and rewriting remote branches require separate authorization.
- Edit only reproduced, authorized findings on their owning layers. Keep
  unsafe paths, invalid artifacts, and new findings outside the edit scope.
- Use only the index's exact report pair for each layer. Preserve original
  artifacts, user-owned work, and branches outside the selected stack.

## Common Mistakes

- Substituting a newer report for an indexed pair or treating a mismatched
  result ID as an alias.
- Assuming a valid index makes incomplete coverage or changed standards
  eligible for edits.
- Starting with the lowest layer and changing the bases of pending reviews.
- Fresh-reviewing only the last commit of a multi-commit layer.
- Using a broad revision selector that brings unrelated descendants into
  the restack.

## Related Skills

- `conduct-stack-self-review` defines the index format and writes the handoff.
- `address-self-review` validates and remediates one indexed artifact.
- `using-github` verifies the PR chain and remote identities.
- `using-jujutsu` supplies local change and rebase semantics.
