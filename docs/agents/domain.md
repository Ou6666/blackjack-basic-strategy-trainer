# Domain documentation

This repository uses a single-context layout.

## Before working

Read:

- `CONTEXT.md` at the repository root, when present.
- Relevant ADRs under `docs/adr/`.

If these files do not yet exist, proceed silently. `/grill-with-docs` and
`/domain-modeling` create them when terminology or architectural decisions are
confirmed.

## Layout

```text
/
├── CONTEXT.md
├── docs/
│   ├── adr/
│   └── agents/
└── src/
```

Use terminology exactly as defined in `CONTEXT.md`. If proposed work conflicts
with an ADR, identify the conflict explicitly instead of silently overriding the
decision.
