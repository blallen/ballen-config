---
name: discover-project-standards
description: >-
  Use when you need to locate repository instruction sources, human-written
  standards, and repository-selected tools for downstream review skills,
  without analyzing application code.
---

# Discover Project Standards

Discover repository instruction sources and human-written standards for the
current repository. This shared primitive does not analyze code.

## Instructions

Probe every supported location below. Read each existing instruction or
standards file. Do not infer standards from missing files.

| Category | Locations |
| --- | --- |
| Cursor workspace rules | `.cursorrules`, `.cursor/rules/*.mdc`, `.cursor/rules/*.md` |
| Agent instructions | `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `COPILOT.md`, `.github/copilot-instructions.md` |
| Contribution and docs standards | `CONTRIBUTING.md`; under `docs/`, discover style or coding guides by name (glob or filename keywords such as `style`, `standard`, `guide`, `conventions`) |
| Accumulated lessons | `lessons_learned.mdc` or similarly named lesson archives under `.cursor/rules/` |

Discover repository-local executable tool configuration (for example,
`pyproject.toml`, `package.json`, `Makefile`, CI workflows, formatter, linter,
or test-runner configuration) as evidence of repository-selected tools. Record
the selected tools and their source paths, but do not treat tool configuration
as narrative standards.

Record applicable precedence when the repository instructions or active agent
declare it. Do not invent a universal precedence: report conflicting or
unresolved precedence in **Conflicts**.

Do not treat another repository’s checked-in `assistants/shared/standards/` tree
(or any personal managed-standards mirror) as an implicit standard for the
target project unless that tree is part of the project under review.

## Inventory identity

Return `local_inventory` with these three fields:

- `instruction_sources` and `standards_sources` contain records with
  repository-relative `path` and `content_digest`. Retain precedence order,
  using path order within sources of equal precedence.
- `selected_tools` contains records ordered by `name`. Each record has its
  `name` and `config_sources`, an array ordered by path with the same fields
  as the local source records. Include the files that determine the selected
  tool and invocation.

Compute each `content_digest` from the pinned file bytes. Run
`python3 <resolve-change-scope>/scripts/review_identity.py standards <inventory.json>`
with the observed `local_inventory` and `additional_standards`. Use its
ordered inputs and computed references. `--check` verifies a recorded
inventory, including its ordering. Hashes depend on the source bytes and the
ordered inputs, so a self-consistent digest alone cannot validate either.
Record unresolved precedence, conflicts, and unavailable sources in the
inventory's diagnostics and coverage.

## Explicit additional standards

Accept an ordered `additional_standards` selection when the caller names a
sibling repository, a standards document, or a terminology PR. Resolve each
source to a named repository, a full commit ID, and the selected files relative
to that repository. For a named standards repository, use the narrative
discovery probes and any standards index it declares. For a terminology PR,
inspect its pinned diff and select only the instructions or terminology the
caller asked to apply. Read the selected content at the pinned revision. Keep
tool selection and instruction precedence with the project under review.

Record unavailable sources and unresolved conflicts in the inventory. Preserve
the local inventory identity when the selection is empty. Otherwise compute
`standards_inventory_ref` as SHA-256 of canonical UTF-8 JSON with sorted object
keys and compact separators. Use these fields:

- `local_inventory_ref` holds the local inventory digest defined above.
- `additional_standards` holds one record per successfully resolved source
  file, in caller source order and then repository-relative path order within
  each source and revision. Each record has `source` (portable repository identifier),
  `revision` (full commit ID), `path` (repository-relative file), and
  `content_digest` (SHA-256 of the bytes read). Return these records as
  provenance so another invocation can resolve the same selection.

An unreadable, ambiguous, or unpinned required source makes the resulting
inventory incomplete even if a digest can be computed from the available
inputs. Return `local_inventory`, `local_inventory_ref`, the ordered
`additional_standards` records, and `standards_inventory_ref` together.
Keep checkout locations and provider authentication out of provenance.

## Output Contract

Return this stable logical result for downstream consumers:

```markdown
## Standards Discovery Inventory

### Ordered Instruction Sources
1. `AGENTS.md` — repository-declared precedence
2. `.cursor/rules/engineering.mdc` — no conflicting declaration

### Applicable Standards
- `CONTRIBUTING.md` — contribution requirements
- `docs/style-guide.md` — documentation style

### Repository-Selected Tools
- Ruff — `pyproject.toml`
- pytest — `pyproject.toml`

### Conflicts
- No conflict found.

### Unavailable Sources
- `GEMINI.md`, `COPILOT.md`, and lesson archives were not found.
```

When no applicable standards exist, say so explicitly in **Applicable
Standards** and stop after the inventory. When a source is unreadable or
discovery cannot cover a relevant location, record incomplete coverage in
**Unavailable Sources**.

## Boundaries

- Do not review code or diffs.
- Do not emit code-quality findings.
- Do not decide pass/fail.
- Do not edit files.
- Do not copy repository instructions into persistent personal state.

## Related Commands

- `review-project-standards` — Apply discovered standards to code under review
