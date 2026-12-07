# Documentation

## Naming and terminology

Choose verbs that describe the operation, such as `read_config` or
`check_config`, and use predicate forms such as `is_ready` for queries. Follow
language and framework conventions for prescribed names such as overrides and
hooks. Match local names to the vocabulary in nearby code.

Before naming a concept shared across modules, interfaces, or prose, check its
defining type, schema, or documentation and inspect representative uses. Follow
a shared contract to its source when another repository defines it. Prefer
familiar words where they preserve the technical meaning.

- **Same concept.** Reuse the established term across code and prose. If two
  terms already compete, settle the preferred term before adding another use.
  Qualify the term where readers need context.
- **Different concept.** Ask **When would the existing term be wrong?** Record
  the distinction at the new concept's definition. A job keeps its `job_id`
  across retries. Each attempt has its own `attempt_id`.
- **Better name for the same concept.** Treat it as a rename. Update the affected
  code and prose together, and follow the repository's compatibility policy for
  published interfaces and saved data.

## Code documentation

Use docstrings to explain contract details that the signature leaves unclear.
For Python code, use Google-style docstrings for every public module, class,
function, and method. Include a concise purpose even when the signature is
obvious so missing documentation remains mechanically detectable. Expand the
docstring with parameters, returns, raised exceptions, side effects, and
important invariants when those details add useful context. Spell out
specialized terms and use specific type or class names instead of vague
references.

Name or document intentionally excluded cases, and explain non-obvious
performance choices where a future simplification could change behavior.

For Python classes, document non-obvious attributes in the class docstring,
generated API documentation configuration, or supported field metadata. For
validated fields, keep domain meaning and constraints close to the field through
field descriptions, and keep the class docstring to the type's role rather than
enumerating fields that already carry their own descriptions.

When a module-level constant or class attribute needs explanation, prefer a
docstring placed immediately after the assignment over a comment above it.
Documentation generators and editor tooling read that string, and it stays
attached to the symbol as the file changes. Standard interactive help does not
display it, so do not rely on it for runtime introspection.

## Repository documentation

A README should explain purpose, intended users, supported setup, the shortest
useful example, and where deeper guidance lives. Keep operational details close
to the system that owns them. Do not maintain a duplicated API inventory in
prose when exports or generated reference documentation are authoritative.
Keep configuration discoverable and identify one executable source as the
single source for each setting.

Examples must be runnable or clearly marked as illustrative. Include expected
results and failure behavior when those details affect correct use.

## Visual and decision records

Use diagrams when relationships, sequence, state, or ownership are materially
clearer visually. Prefer Mermaid for maintainable text-native diagrams when it
can express the relationship without sacrificing clarity. Keep labels legible
and provide nearby prose for meaning that cannot be inferred from geometry
alone. Store editable sources when a diagram is expected to evolve.

Record consequential architectural decisions with context, decision, tradeoffs,
and status. Decision records explain why a choice was made; they do not replace
current user or API documentation.

## Quality

Run the repository's configured Markdown lint and link checks. Keep headings
hierarchical and links relative when content moves together. Review documentation
changes with the implementation they describe so neither becomes a stale second
source of truth.
