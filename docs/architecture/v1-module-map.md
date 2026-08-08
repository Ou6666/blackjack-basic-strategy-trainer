# V1 Module Map

This document turns the V1 specification and ADRs into an implementation map. It
does not introduce new Blackjack rules. When this map conflicts with
`docs/specs/v1-basic-strategy-trainer.md` or an ADR, the spec or ADR wins.

## Module Seams

V1 exposes five deep top-level modules:

1. `decision`
   - Owns card facts, hand evaluation, rules-derived legal actions,
     normalized decision states, strategy lookup, fallback resolution, and
     explanations.
   - Must not depend on UI, persistence, learner statistics, or random practice
     policy.
   - Current status: Phase 1 card, shoe, hand, rule, legal-action, and
     round-reset CSM primitives exist.

2. `question`
   - Owns selecting a Decision Variant and materializing it into physical cards.
   - Depends on `decision`.
   - Must hide Balanced, Realistic, Focused, Weakness, Exam, and Mastery sampling
     details behind a small interface.
   - Current status: Phase 1 Decision Variant expansion and Balanced Sampling
     round-robin primitives exist. Physical-card materialization is not started.

3. `learning`
   - Owns immutable Attempts, derived statistics, streaks, weakness weights,
     mastery cycles, response-time evidence, and strategy fingerprint
     invalidation.
   - Depends on value objects from `decision` and `question`; it should not
     evaluate hands or decide legal actions.
   - Not started.

4. `storage`
   - Owns one seam with SQLite and in-memory adapters.
   - Stores learner record, attempts, settings, and migration state.
   - Not started.

5. `training`
   - Orchestrates sessions by calling `question`, `decision`, `learning`, and
     `storage`.
   - UI and CLI should call this module rather than reaching into lower modules.
   - Not started.

## Dependency Direction

The intended dependency direction is:

```text
training -> question -> decision
training -> learning -> storage
training -> decision
```

`decision` stays pure and in-process. `question` may use injected random sources.
`learning` may use injected clocks. `storage` is the only module that should know
about SQLite.

## Current Gaps

Decision module gaps:

- Normalized Decision State for Hard, Soft, Pair, and Side Decision contexts.
- Strategy Dataset loader for CSV matrices plus YAML manifest.
- Strategy lookup with preferred action and fallback resolution.
- Explanation key binding and reviewed explanation text.
- Side Decision legality and answers for Insurance and Even Money.
- Exhaustive matrix validation and compatibility checks against Ruleset version.

Question module gaps:

- Physical-card materialization for every Decision Variant.
- Realistic sampler backed by `RoundShoe`.
- Focus filters for Hard, Soft, Pair, Double, Surrender, and Side Decisions.
- Question presentation objects that keep normalized state, legal-action context,
  and physical cards together.

Learning module gaps:

- Attempt record.
- Interrupted Attempt handling.
- Accuracy, streak, average, median, and 90th percentile calculations.
- Mastery Cycle coverage and thresholds.
- Weakness weights.
- Strategy Cell Fingerprint retention and invalidation.

Storage module gaps:

- SQLite schema and migrations.
- In-memory adapter for tests.
- Export to CSV or JSON.
- Confirmed reset behavior.
- Damaged database preservation.

Training module gaps:

- Session start.
- Current question exposure.
- Answer submission.
- Practice feedback.
- Exam summary.
- Persistence and learning updates.

Packaging and UI gaps:

- PySide6 dependency and desktop entry point.
- `zh-CN`, `en`, and `pt-PT` resource structure.
- Windows portable packaging and smoke test.

## Recommended Build Order

1. Finish Phase 1 `decision` primitives.
   - Add Normalized Decision State next.
   - Keep strategy answers out until reviewed matrix data exists.

2. Add Strategy Dataset data shape.
   - Create CSV and YAML manifest skeletons.
   - Validate shape, action codes, fallbacks, and Ruleset compatibility.
   - Do not fill uncertain strategy cells from memory.

3. Add strategy lookup once a reviewed dataset exists.
   - Test through `decision`.
   - Cover every known cell and fallback legality case.

4. Add `question` for deterministic practice questions.
   - Start with Balanced Sampling.
   - Add Realistic Sampling only after physical materialization is tested.

5. Add a CLI trainer before PySide6.
   - Route through `training`.
   - Keep UI text and strategy logic out of the CLI command itself.

6. Add `learning` and `storage`.
   - Start with immutable Attempts and in-memory tests.
   - Add SQLite after behavior is stable.

7. Add PySide6 UI and packaging.
   - Desktop UI should remain a caller of `training`.
   - Packaging is release work, not a prerequisite for domain correctness.

## Guardrails

- Do not put strategy rules in UI, CLI, tests, or question generation.
- Do not add new Blackjack rule assumptions without an ADR or spec update.
- Do not treat product defaults as verified casino procedures.
- Do not ship a Strategy Dataset without independent review and exhaustive
  tests.
- Do not introduce adapters until there are at least two real implementations.
