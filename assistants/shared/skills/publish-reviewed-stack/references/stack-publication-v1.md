# Stack Publication v1

## Location and identity

Save `<UTC-timestamp>-stack-publication-<digest-prefix>.md` beside the verified
stack handoff. Use the stack index's UTC timestamp and SHA-256 filename rules.
Create the receipt exclusively. On readback, verify containment, the file's
digest, and ignored and untracked status. Keep earlier attempts available
for reconciliation.

## Contents

Start with `# Stack publication v1` and one `Handoff` field with the exact
same-directory link and full file SHA-256. Use one `### Layer N` section per
selected layer in base-to-tip publication order.

| Field | Contents |
| --- | --- |
| `Layer` | The handoff's layer identifier and linked existing PR |
| `Intended head` | Full verified local head selected for push |
| `Expected head` | Full previously published head used as the lease |
| `Expected target` | Repository and base ref from the verified mapping |
| `Observed head` | Full hosted PR head from readback, or `unavailable` |
| `Observed target` | Hosted target repository and ref from readback, or `unavailable` |
| `Base drift` | Reviewed comparison base, target tip checked before pushing, observed target tip at readback, and known advance or drift, with unavailable observations identified |
| `Checks` | Observed head and associated check states, or `unavailable` when they cannot be bound to that head |
| `Outcome` | `published`, `already_present`, `pending`, `blocked`, or `unverified` |
| `Next action` | Specific issue to resolve or `none` |

Record `published` when a push is confirmed and readback verifies the intended
head and target. Use `already_present` if those exact refs were observed
before an update or at the start of a retry. Use `pending` for an eligible
update still waiting on a lower layer or a verification step, `blocked` for
an established blocker such as stale refs or missing authority, and
`unverified` when the result of an attempted push or its hosted readback
cannot be established. If the ref updated but the target changed, record
both actual observations and the reconciliation needed. Pending or
unavailable CI is a check state, independent of confirmed publication.

## Retry and summary

Validate the receipt and its handoff link and digest before using it as
history. Read the actual hosted refs again and match them to the same
authorized handoff. Preserve confirmed exact matches and retry only the
remaining authorized updates whose expected heads and targets are valid.
Keep dependent updates pending when a required lower head is missing.
Write a new receipt for newly observed outcomes. Build the final hosted
summary from that receipt. Keep review findings and local verification in
the handoff's linked review evidence.
