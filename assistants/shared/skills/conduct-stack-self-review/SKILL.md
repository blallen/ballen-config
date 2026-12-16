---
name: conduct-stack-self-review
description: >-
  Use when several stacked GitHub pull requests or local branches need
  self-review and a single handoff for later remediation.
---

# Conduct Stack Self Review

## Overview

Review each layer's pinned comparison with `conduct-self-review`. Return one
Markdown stack index that identifies and links every layer's review.

## When to Use

Accept the first and last GitHub PR, an explicit PR list, or a native local
revision range. An existing local checkout, explicit standards sources, and
an ignored repository-relative `artifact_directory` are optional. Accept an
explicit `prior_index_path` when revalidating the same requested stack. The
default output directory is `.reviews/self-review/`.

## Quick Reference

| Input | Layer boundary |
| --- | --- |
| GitHub PR endpoints | Follow the base/head branch chain between both PRs, inclusive |
| Explicit PR list | Confirm membership and derive order from the same branch relationships |
| Local revision range | Use one local branch tip per layer, represented by a local bookmark in Jujutsu |
| Result | Run reviews base to tip and write the index tip to base |

## Workflow

1. Identify the repository and native VCS. Use `using-github` for PR metadata
   and `using-jujutsu` when `.jj/` is present. Verify the selected checkout
   belongs to the requested repository. Preflight the output directory using
   the `conduct-self-review` artifact contract. Use a single reviewed
   repository root for the index and all pairs.
2. Resolve the stack before reviewing. For GitHub, use repository-qualified
   head and base refs to build the chain. Record each PR's head, its reported
   base tip, and the effective comparison base confirmed by the provider or
   by a unique merge base of the pinned local objects. Resolve refs to full
   commit IDs and verify local objects match the provider's IDs. For a local
   range, use native range semantics for the first comparison base and each
   local branch tip as the next layer's base. Include all commits in each
   branch's range. If competing chains, divergent bookmarks, or missing
   boundaries prevent a unique answer, request the ordered PR or branch names
   and verify them. Keep a layer with known membership but unavailable
   comparison evidence visible in the index.
3. Pin any explicitly selected additional sources once by repository and
   full revision before launching the layer reviews. Invoke
   `conduct-self-review` inline once per available layer, from base to tip,
   with its explicit base and head, the verified artifact directory, and the
   same pinned `additional_standards` selection. Use the layer's own
   tree and tool configuration for repository checks. If needed, use a
   dedicated native checkout that can present each pinned layer in turn and
   keep the output directory there for the handoff. Preserve user changes and
   existing branch tips. Let the single-layer skill determine findings and
   coverage. Retain its exact artifact pair and provenance for each layer,
   including the verified standards companion basename and full file digest
   when available. With `prior_index_path`, verify the index digest and exact
   layer mapping before supplying each eligible prior pair as
   `prior_artifact_path`. Keep the active comparison pinned to the current
   requested layer.
4. Recheck the selected refs and recorded comparisons before writing the
   index. A retargeted PR, moved reviewed head, or changed effective base
   makes the affected record stale. Preserve the original provider refs,
   pairs, and limitations. Unrelated checkout movement or advancement of
   the same PR base ref leaves the evidence valid when the pinned comparisons
   revalidate.
   When the verified membership and order still describe the requested stack,
   resolve fresh pinned comparisons for moved layers. Use the earlier pair
   from this run or the exact pair linked by `prior_index_path` as historical
   input to `conduct-self-review`. Verify the earlier index and artifact
   digests, pair identities, and repository and layer mapping first.
   Retain proven equivalent evidence and rerun affected or uncertain checks.
   A changed or ambiguous layer mapping stays unavailable for edits until the
   requested order and ownership are established.
5. Write and read back the index using [its format](references/stack-review-index-v1.md).
   List all layers tip to base, including layers with stale or missing
   evidence. Revalidated layers link their historical pair or index and
   record the old and current scope identities. Preserve historical artifacts
   and link verified rows to review pairs for their current pins. Return a
   clickable link and the repository-relative path for `address-stack-self-review`.

## Recover an identity mismatch

Determine whether the comparison or standards inputs changed, or whether
the same inputs were encoded incorrectly. Use the staged identity calculator
and independently captured evidence for that comparison. If the only defect
is serialization or source ordering, treat the original pair as historical
evidence and use `conduct-self-review`'s revalidation path for the affected
layer. Require the exact endpoints, patch, file digests, standards contents,
and applicable check inputs for any evidence carried forward. Write new
canonically bound pairs and a new index. Preserve the earlier artifacts.
Refresh affected or uncertain evidence and retain verified layers whose
inputs still match. Only a canonically verified current pair can authorize
remediation.

## Boundaries

- Run the component reviews inline. Use read-only forge access and preserve
  project files, local branches, bookmarks, and remote state.
- Use only explicit additional standards and the target repository's normal
  standards discovery. Apply the same source selection for every layer.
- Keep output in the verified ignored directory and use exclusive creation.
  Delegate artifact validation and finding generation to `conduct-self-review`.

## Common Mistakes

- Expanding an endpoint request into every PR number between the endpoints.
- Treating every commit in a local range as a branch boundary.
- Running checks at the stack tip for a different layer or silently following
  a moved head after reviewing it.
- Treating identical patches as proof that a caller, standard, or check input
  stayed equivalent.
- Returning report links only in chat or linking an unverified artifact.

## Related Skills

- `conduct-self-review` reviews one immutable layer and owns its artifact pair.
- `using-github` resolves GitHub repository and PR metadata.
- `using-jujutsu` supplies native revision and workspace semantics.
- `address-stack-self-review` consumes the saved index.
