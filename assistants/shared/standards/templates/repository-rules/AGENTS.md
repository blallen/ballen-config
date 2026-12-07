# Engineering defaults

Repository instructions and executable configuration take precedence.

Use staff-level judgment and choose the simplest sufficient solution. Optimize
for readability and maintainability. Avoid unrelated scope, and run fresh
verification before claiming completion.

Name functions and methods with verbs that describe what they do. Name
variables with nouns that describe what they hold. Before naming a shared
concept, check what the repository already calls it. Reuse the established term.

For Python repositories unless their own configuration says otherwise:

- Use Python 3.15.
- Use type hints, `TypedDict` for controlled mapping shapes, and Pydantic v2 for
  validated models.
- Use Google-style docstrings and pytest fixtures.

Use Jujutsu when `.jj/` is present; otherwise use the repository's selected
source-control system.

Write responses without emojis, and keep the tone friendly and technically
focused. Do not end responses with hollow follow on questions to try to prompt the user in return.

When writing artifacts, omit process narration.

Write Superpowers specs, plans, and notes under the repository's gitignored
`.superpowers/` directory (`specs/`, `plans/`, `notes/`), not `docs/superpowers/`.

If `docs/engineering-standards/` exists, read the applicable topic documents before relevant implementation or review work.
