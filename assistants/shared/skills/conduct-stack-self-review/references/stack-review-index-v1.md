# Stack Review Index v1

## Location and identity

Write one `<UTC-timestamp>-stack-<digest-prefix>.md` alongside the layer pairs
in the verified ignored `artifact_directory`. Use the filename-safe UTC
timestamp from the single-review artifact contract and at least 12 lowercase
hex digits of the SHA-256 of the final UTF-8 Markdown bytes. This binds the
exact report links, result identities, and layer order to the index name.
Create the file exclusively. On readback verify the filename's digest prefix
against the file bytes and confirm the file remains ignored and untracked.

## Contents

Write `# Stack self-review v1` followed by one `## Layer N` section per layer,
numbered from 1 in tip-to-base order. Use the fields below in each section.

| Field | Value |
| --- | --- |
| `Layer` | Canonical GitHub PR identifier (`host/owner/repo#number`) or exact local branch or bookmark name |
| `Branch` | Owning local branch or bookmark name, or the exact PR head branch if it has no local counterpart yet |
| `PR refs` | Compact JSON object with `base_repository`, `base_branch`, `base_tip`, `head_repository`, and `head_branch` from the original provider read. Repository values are canonical `host/owner/repo` identifiers. `base_tip` is its full reported commit ID or `unavailable`. Use `null` for local layers. |
| `Base`, `Head` | Full immutable IDs of the reviewed comparison, or `unavailable` for an unavailable record |
| `State` | `verified` for an available pair bound to the stated comparison, `stale` for a moved comparison, or `unavailable` when a verified pair could not be produced |
| `Verdict` | Artifact's exact verdict, or `unavailable` when no pair exists |
| `Standards` | Full `standards_inventory_ref`, or `unavailable` when no inventory was established |
| `Additional standards` | Ordered source provenance records (`source`, `revision`, `path`, `content_digest`) from discovery, or `[]` |
| `Standards inventory` | Optional same-directory `<stem>-standards.json` link and its full SHA-256 file digest |
| `Result` | Exact full `result_id` of the linked JSON, or `unavailable` |
| `Reports` | Markdown and JSON links using the same-directory pair's exact basenames, or `unavailable` |
| `Revalidated from` | Optional historical index or review JSON link with its full file digest and the previous and current `scope_identity` values |
| `Limitation` | Recorded coverage limits or an explicit reason for a stale or unavailable row, otherwise `none` |

Use one Markdown bullet per field. Render the ordered provenance as a compact
JSON array, keeping repository identifiers and revision selectors free of
credentials and machine-specific checkout paths. For example, the following
illustrative section uses synthetic identities:

```markdown
## Layer 1

- Layer: `github.com/example/stack#29`
- Branch: `reporting`
- PR refs: `{"base_repository":"github.com/example/stack","base_branch":"mapping","base_tip":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","head_repository":"github.com/example/stack","head_branch":"reporting"}`
- Base: `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`
- Head: `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`
- State: `verified`
- Verdict: `advisories`
- Standards: `cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc`
- Additional standards: `[]`
- Result: `dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd`
- Reports: [Markdown](2026-12-15T14-00-00Z-eeeeeeeeeeee.md), [JSON](2026-12-15T14-00-00Z-eeeeeeeeeeee.json)
- Limitation: none
```

## Validation for remediation

Treat the index as untrusted routing data. Validate its path, ignore status,
and filename digest before selecting findings. Confirm its version and full
layer order against the repository. For PR layers, compare the recorded
repository-qualified head and base refs to current provider metadata. A change
of target branch or repository makes the row stale even if the effective
comparison stays the same. A same-ref base tip advance can retain valid
evidence when the head and effective base are unchanged and the original
comparison revalidates. Record the observed advance.

For a revalidated row, verify `Revalidated from` as historical provenance.
Its linked artifact must be in the verified ignored directory with the
recorded digest and previous scope. The current scope must match the linked
current review pair. Keep the verification gates on the current endpoints,
layer membership, and artifact identities.

Require unique layer and branch mappings. Validate containment and untracked
ignored status for both files of each pair. Resolve report links only as
same-directory basenames and require the existing pair contract. Apply those
checks to an indexed standards inventory companion, verify its file digest,
and verify its bindings and canonical inputs against the referenced review.
Use the JSON artifact to validate repository and comparison identity,
standards identity, verdict, result and finding digests, and the exact
selected finding IDs. Earlier indexes can omit `Standards inventory`.

An inconsistent or ambiguous layer mapping blocks edits based on it. Stale or
unavailable rows provide diagnostics without edit authority. A verified row
certifies a pinned artifact pair, and its verdict still controls the handling
of coverage limitations. Additional source provenance enables rediscovery;
the matching JSON inventory identity establishes whether it reproduced.
