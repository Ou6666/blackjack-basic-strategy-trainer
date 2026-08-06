# Issue tracker: GitHub

Issues, specifications, and implementation tickets live in GitHub Issues:

https://github.com/Ou6666/blackjack-basic-strategy-trainer/issues

Prefer the connected GitHub integration for issue operations. The `gh` CLI may
be used as a fallback when it is installed and authenticated.

## Conventions

- Create one issue for each independently implementable ticket.
- Include scope, dependencies, acceptance criteria, and verification steps.
- Use native GitHub issue dependencies when available.
- Otherwise add `Blocked by: #<number>` to the issue body.
- Do not claim or implement a blocked ticket.
- Close an issue only after its acceptance criteria and tests pass.
- Pull requests are not treated as incoming feature requests.

## Skill mappings

- “Publish to the issue tracker” means create a GitHub issue.
- “Fetch the relevant ticket” means read the issue body, labels, dependencies,
  and comments.
- `/to-spec` publishes the confirmed specification to GitHub Issues.
- `/to-tickets` creates implementation issues and their blocking relationships.
- `/implement` works only from an unblocked, fully specified ticket.
