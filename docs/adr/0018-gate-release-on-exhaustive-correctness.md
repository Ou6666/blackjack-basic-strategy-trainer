# Gate Release on Exhaustive Correctness

V1 release requires complete Strategy Cell and fallback validation, exhaustive matrix tests, correctness tests for hand, split, double, burn, hole-card, and decision sequencing rules, deterministic generator tests, mastery and persistence migration tests, complete translations, and a packaged Windows smoke test. A generic line-coverage target is not a substitute: every correctness-critical cell and behavior must pass, and no Ruleset field consumed by V1 may remain unresolved.
