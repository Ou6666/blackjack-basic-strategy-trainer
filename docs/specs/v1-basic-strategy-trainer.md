# Blackjack Basic Strategy Trainer V1

## Problem Statement

A recreational Blackjack player preparing for a Lisbon-style physical casino needs to recognize a player hand and dealer upcard and choose the correct Total-Dependent Basic Strategy action quickly and consistently. Generic charts may assume different rules, rarely train conditional fallback actions, do not distinguish verified Portuguese rules from table observations, and do not provide complete matrix coverage, response-time mastery, or durable weakness tracking. The learner needs an offline educational tool that is mathematically auditable and explicitly does not promise profit, recommend wagers, count cards, or act as a live casino assistant.

## Solution

Build a local Windows desktop trainer around one locked `Lisbon 6-Deck CSM` Training Profile. The product presents real-card situations, resolves Legal Actions and deterministic strategy answers from a versioned Strategy Dataset, gives concise reviewed explanations, and tracks immutable Attempts, weaknesses, speed, and complete Decision Variant mastery. V1 supports Balanced and Realistic Sampling, focused drills, exams, Weakness Training, and resumable Mastery Cycles in Simplified Chinese, English, and European Portuguese. Rules retain per-field provenance so verified regulation, field observations, product defaults, and unresolved future details cannot be confused.

## User Stories

1. As a learner, I want to launch the trainer on Windows without installing Python, so that I can start practicing immediately.
2. As a learner, I want to choose Simplified Chinese, English, or European Portuguese on first launch, so that I can understand the interface and explanations.
3. As a learner, I want action buttons to retain `H`, `S`, `D`, `P`, and `R` codes alongside translated labels, so that my training maps to common Blackjack notation.
4. As a learner, I want the default Training Profile to be clearly named `Lisbon 6-Deck CSM`, so that I know which environment the answers target.
5. As a learner, I want to inspect each rule's value, provenance, source, and version, so that field observations and product defaults are not presented as universal casino facts.
6. As a learner, I want the product to disclose that Total-Dependent Basic Strategy reduces expected loss but does not guarantee profit, so that the educational boundary is clear.
7. As a learner, I want Random Practice to default to Balanced Sampling, so that rare knowledge is not starved by physical card frequencies.
8. As a learner, I want to switch Random Practice to Realistic Sampling, so that I can experience the frequencies produced by the configured six-deck model.
9. As a learner, I want realistic questions to use physical ranks and suits, so that the presentation resembles real cards rather than abstract totals alone.
10. As a learner, I want each realistic round to remove an unseen Burn Card before dealing, so that the observed table procedure is represented.
11. As a learner, I want cards dealt or burned during a round to remain unavailable until the round ends, so that within-round removal is physically coherent.
12. As a learner, I want completed-round cards to return before the next round, so that the configured Round-Reset CSM Approximation is followed.
13. As a learner, I want Focused Practice filters for Hard, Soft, Pair, Double, Surrender, and Side Decisions, so that I can target one skill without using separate training systems.
14. As a learner, I want Insurance and Even Money trained as separate Accept or Decline decisions, so that they are not confused with Main Actions.
15. As a learner, I want a dealer Ace to trigger the correct Side Decision before any applicable Main Action, so that the question sequence matches the confirmed product state machine.
16. As a learner with Natural Blackjack against a dealer Ace, I want an Even Money question without a later Main Action, so that terminal-hand behavior is accurate.
17. As a learner, I want Surrender to be unavailable against a dealer Ace, so that the configured Portuguese rule is respected.
18. As a learner, I want no US-style dealer peek before my decisions, so that the Strategy Dataset matches the target hole-card procedure.
19. As a learner, I want immediate correctness feedback in practice modes, so that I can correct mistakes while the situation is fresh.
20. As a learner, I want feedback to name the evaluated hand, correct action, conditional Fallback Action, and short rationale, so that I learn the boundary rather than memorize an unexplained letter.
21. As a learner, I want explanations to avoid unverified numeric EV claims, so that precise-looking but unsupported numbers are not presented as facts.
22. As a learner, I want keyboard shortcuts and mouse buttons to submit through the same timing rules, so that input method does not affect my score.
23. As a learner, I want response timing to start only after the complete question is visible, so that rendering time does not count against me.
24. As a learner, I want focus loss, minimization, sleep, or invalid clock movement to mark an Interrupted Attempt, so that interruptions do not corrupt mastery evidence.
25. As a learner, I want practice to have no hard timeout, so that I can learn without a forced failure while speed remains measurable.
26. As a learner, I want Exam Mode with 50 or 100 questions and no immediate feedback, so that I can assess retained knowledge.
27. As a learner, I want an exam summary with overall accuracy, category accuracy, speed, and error review, so that I know what to practice next.
28. As a learner, I want a Mastery Cycle to cover every valid Decision Variant, so that random sampling cannot hide gaps.
29. As a learner, I want conditional Double and Surrender cells tested both when the preferred action is legal and when the Fallback Action is required, so that I can act correctly after the initial decision.
30. As a learner, I want Terminal Hands excluded from Main Action mastery, so that automatic outcomes cannot inflate my score.
31. As a learner, I want to complete a Mastery Cycle across multiple sessions, so that full-matrix assessment does not require one exhausting sitting.
32. As a learner, I want `Mastered` to require every Decision Variant twice, every latest answer correct, at least 99% overall and 98% category accuracy across the latest two cycles, a median at most two seconds, and a 90th percentile at most three seconds, so that the status means near-complete recall.
33. As a learner, I want Weakness Training to favor historically missed Decision Variants while retaining some broader practice, so that I improve without overfitting to a tiny set.
34. As a learner, I want Strategy Chart views for Hard, Soft, Pair, and Side Decisions, so that I can study the complete current Strategy Dataset.
35. As a learner, I want conditional action codes and their fallback meanings visible in the chart, so that `Dh`, `Ds`, `Rh`, and `Rs` are unambiguous.
36. As a learner, I want Statistics to show coverage, current mastery evidence, cycle progress, accuracy, median, 90th percentile, and average response time, so that progress is measurable.
37. As a learner, I want Statistics broken down by Hard, Soft, Pair, Double, Surrender, and Side Decisions, so that strong categories do not conceal weak ones.
38. As a learner, I want to see my most-missed and recently regressed Decision Variants, so that I know what to review.
39. As a learner, I want Interrupted Attempts counted separately but excluded from accuracy, speed, streak, weakness, and mastery, so that metrics stay trustworthy.
40. As a learner, I want my settings, Attempts, statistics, and mastery progress to persist across restarts, so that training can continue over time.
41. As a learner, I want strategy and Ruleset versions recorded with every Attempt, so that old answers remain interpretable after updates.
42. As a learner, I want unchanged Strategy Cell Fingerprints to retain mastery evidence after an update, so that a small correction does not erase unrelated progress.
43. As a learner, I want changed or new Decision Variants to require renewed mastery, so that the current status reflects the current strategy.
44. As a learner, I want to export training data as reviewable CSV or JSON, so that my history is not trapped in the application.
45. As a learner, I want progress reset to require separate confirmation and leave Rulesets and Strategy Datasets intact, so that accidental clicks do not destroy data or the application.
46. As a learner, I want a damaged database preserved before a fresh database is created, so that recovery never silently overwrites evidence.
47. As a learner, I want the Home page to show mastery progress, recent results, and quick-start actions, so that the next useful action is obvious.
48. As a learner, I want Practice, Strategy Chart, Statistics, and Settings as stable top-level destinations, so that navigation stays simple.
49. As a learner, I want a dark, high-contrast, low-animation interface with large actions, so that cards and decisions remain fast to read.
50. As a maintainer, I want every Strategy Dataset bound to one exact Ruleset version, so that incompatible answers cannot be loaded silently.
51. As a maintainer, I want every correctness-critical rule to carry a Rule Confidence, so that undocumented assumptions are visible.
52. As a maintainer, I want V1 loading to reject any unresolved rule that affects V1 correctness, so that incomplete configurations cannot ship.
53. As a maintainer, I want the Strategy Dataset stored as reviewable CSV with a YAML manifest, so that changes are auditable cell by cell.
54. As a maintainer, I want an independent offline EV Verifier to compare every matrix cell before approval, so that tests do not merely reproduce a copied table.
55. As a maintainer, I want every EV disagreement and tie-tolerance decision documented, so that the final matrix has a review trail.
56. As a maintainer, I want all three locales complete before release, so that production never silently falls back to partial English.
57. As a maintainer, I want a portable Windows smoke test on a machine without Python, so that packaging claims are verified.
58. As a maintainer, I want the public project licensed under MIT with `Ou6666` as the copyright holder, so that reuse terms are explicit.

## Implementation Decisions

- V1 ships one read-only `Lisbon 6-Deck CSM` Training Profile pairing one Ruleset version with one compatible Strategy Dataset version.
- The Ruleset stores each correctness-relevant value with Rule Confidence: Official Verified, Field Observed, Product Default, or Unresolved. V1 refuses to consume unresolved required values.
- The default physical model contains six decks and uses a Round-Reset CSM Approximation. One unseen Burn Card is removed before the initial deal, and all used and burned cards return after the round.
- The dealer receives one upcard and one hole card during the initial deal. The hole card is revealed after player decisions, with no US-style pre-decision peek against Ace or ten.
- Dealer stands on all 17s, including Soft 17. Double is restricted to initial or post-split two-card totals 9, 10, or 11 and ends after exactly one additional card.
- Splitting supports at most four Split Hands by product default. Re-split Aces and Double After Split are enabled; Split Aces receive one additional card per resulting hand, and split Ace plus ten is ordinary 21 rather than Natural Blackjack.
- Surrender is an initial Main Action unavailable against a dealer Ace and loses half the original stake. Insurance and Even Money are separate Side Decisions and default to Decline under non-counting Basic Strategy.
- Casino Lisboa Special Rewards are visible verified profile metadata but do not affect V1 strategy, Attempts, settlement, or EV. Exact-EV and playable settlement are deferred.
- Strategy is explicitly Total-Dependent. Equivalent Hard, Soft, or Pair states do not change answer based on exact composing ranks or exposed-card removal.
- Strategy data consists of reviewable CSV matrices plus a YAML manifest declaring the Ruleset identity, dataset version, source record, review status, explanation keys, action codes, and conditional Fallback Actions.
- A development-only offline EV Verifier independently evaluates the six-deck, no-peek V1 rules and compares every matrix cell. The reviewed CSV remains the runtime authority.
- The Hand Evaluator derives hand facts; the Rules Engine derives Legal Actions; normalization derives the Normalized Decision State; and strategy lookup resolves the preferred or Fallback Action. These responsibilities remain internal to a deep Decision Module.
- Five deep top-level modules define the main seams: Training, Decision, Question, Learning, and Storage. UI and CLI primarily call the Training interface.
- The Training interface starts sessions, exposes the current question, accepts an answer, and returns feedback or a summary without exposing matrix, persistence, or hand-calculation internals.
- The Question Module owns Balanced, Realistic, Weakness, Exam, and Mastery selection plus physical-card materialization. It accepts an injected random source and supports deterministic seeds.
- The Learning Module owns immutable Attempt recording, statistics, streaks, mastery, weakness weights, and Strategy Cell Fingerprint invalidation.
- Storage has SQLite and in-memory adapters at one real seam. SQLite lives in per-user Windows application data. Clock and random sources are injected dependencies.
- An Attempt records Training Profile, Ruleset version, Strategy Dataset version, Strategy Cell, Decision Variant, expected answer, selected answer, correctness, response time, interruption status, and timestamp.
- Strategy updates preserve immutable history. Unchanged fingerprints retain mastery evidence; changed or new variants require renewed mastery; removed cells remain historical but leave current coverage.
- Response timing begins when the complete question and choices are visible and ends at the first submission. Interrupted Attempts remain historical but are excluded from learning metrics.
- Random Practice defaults to Balanced Sampling with optional Realistic Sampling. Focused Practice samples evenly inside filters. Weakness Training applies evidence-based weights while retaining exploration. Exams use declared stratification. Mastery guarantees full coverage.
- Terminal Hands do not generate Main Action questions. Natural Blackjack against dealer Ace may generate the Even Money Side Decision.
- Explanations are selected by reusable Explanation Keys and include classification, correct action, relevant fallback, and concise qualitative rationale without unsupported numeric EV claims.
- The UI has five top-level pages: Home, Practice, Strategy Chart, Statistics, and Settings. Mastery starts from Practice and reports progress on Home and Statistics.
- The application supports complete `zh-CN`, `en`, and `pt-PT` resources. Action codes and internal identifiers remain language-independent. Development may visibly fall back to English, but release validation rejects missing keys.
- V1 supports one local Learner Record, CSV or JSON export, separately confirmed progress reset, and preservation of corrupted database files before recovery.
- V1 ships as a portable Windows 11 x64 folder with no Python prerequisite. User data is outside the program directory. Source remains portable, but macOS and Linux packaging are not release requirements.
- The project uses Python 3.12+, PySide6, pytest, SQLite, deterministic local logic, and no backend, cloud dependency, external decision API, machine learning, or LLM.
- Small reversible tool choices may be made during ticket implementation, but no ticket may alter a confirmed Ruleset, Strategy Dataset meaning, architecture seam, scope boundary, or acceptance threshold without a new explicit decision.

## Testing Decisions

- Tests assert observable behavior through the highest useful module interface. Training-level scenarios are preferred for complete user flows; Decision, Question, and Learning interfaces are tested directly for their specialized contracts. Internal implementation details are not a test surface.
- SQLite behavior is tested through the same Storage seam using isolated temporary databases; most Learning tests use the in-memory adapter. Clock and random adapters make time and sampling deterministic.
- Every valid Strategy Cell appears exactly once in its matrix, contains a known action code, declares every required fallback, and binds to a compatible Ruleset.
- Every valid Decision Variant has an automated parameterized strategy test. Conditional cells are tested both with preferred-action legality and fallback-only legality.
- The independent EV Verifier compares every matrix cell, reports action EVs and ties under a declared tolerance, and requires explicit review for every disagreement.
- Hand tests cover multiple Aces, Hard and Soft conversion, Pair recognition, Natural Blackjack, ordinary 21, bust, split origin, and Terminal Hand classification.
- Rules tests cover S17, Double 9/10/11, exactly one post-Double card, DAS, four-hand split limit, RSA, one-card Split Aces, split 21 classification, Surrender eligibility, and Side Decision eligibility.
- State-machine tests cover initial deal order, unseen dealer hole card, no peek, Insurance or Even Money before Main Action, Surrender exclusion against Ace, and dealer reveal only after decisions.
- Shoe tests prove 312 cards, six copies of every rank-suit combination, draw removal, round-scoped unavailability, Burn Card removal, and round reset.
- Generator tests prove seeded reproducibility, valid physical materialization for every Decision Variant, category-filter correctness, balanced distribution bounds, realistic dealing invariants, weakness exploration, exam stratification, and mastery coverage.
- Learning tests prove mastery thresholds, per-variant repetition, latest-answer requirements, two-cycle rules, percentile calculations, interrupted exclusion, streak behavior, fingerprint retention, changed-cell invalidation, and removed-cell history.
- Persistence tests prove migrations preserve immutable Attempts, restart continuity, export completeness, confirmed reset scope, and damaged-database preservation.
- Localization tests require identical translation-key sets for `zh-CN`, `en`, and `pt-PT`; UI smoke tests check that critical actions remain visible without truncation.
- Packaged acceptance tests run the portable application on clean Windows 11 x64 without Python, create the first database, complete keyboard and mouse practice flows, restart with retained progress, export data, and reset safely.
- Release is blocked by any failed correctness test, missing Strategy Cell or Decision Variant, unresolved consumed rule, missing translation, matrix-verifier disagreement without review, or failed packaged smoke test. A generic line-coverage percentage cannot substitute for these gates.

## Out of Scope

- Hi-Lo, running count, true count, index deviations, bet spreads, advantage play, or any card-counting feature.
- Composition-Dependent Strategy or exposed-card-dependent strategy changes.
- Runtime EV calculation, AI-generated decisions, machine learning, reinforcement learning, LLMs, or external decision APIs.
- Wagers, virtual balances, bankroll optimization, win/loss or profit statistics, and claims of guaranteed profit.
- Complete playable rounds, dealer outcome settlement, special-award payout execution, multi-seat AI players, or Casino Simulation Mode.
- Casino Lisboa Exact-EV Mode and strategy changes caused by suited 6-7-8 or three-7 awards.
- Camera recognition, OCR, live casino assistance, network multiplayer, casino accounts, or real-money integration.
- User-created Rulesets, editable rule toggles, mixing arbitrary Rulesets and Strategy Datasets, or multiple shipped profiles.
- Multiple learner profiles, login, cloud sync, backend services, telemetry, or remote storage.
- macOS and Linux release packages.
- Portuguese casino claims beyond the cited regulation, Casino Lisboa publication, and explicitly marked field observations.

## Further Notes

- Official-rule research uses Portugal's SRIJ publication of Portaria n.º 217/2007 and Casino Lisboa's official Blackjack page. It confirms the initial hole-card deal and reveal timing, Surrender, Insurance, Even Money, splitting, Split Aces, DAS, and the separate three-times special award.
- The following remain deliberately unresolved outside V1 correctness: Casino Lisboa's actual numeric re-split limit, its operational RSA policy, whether special awards apply after splitting, and internal CSM mechanics.
- Product defaults of four Split Hands and enabled RSA must never be described as verified Casino Lisboa procedures.
- The normal engineering sequence is rules data approval, core domain behavior, Strategy Dataset and EV verification, deterministic strategy lookup, CLI learning-loop validation, PySide6 UI, persistence and statistics, Weakness Training, then Windows packaging.
- Human confirmation gates remain required before freezing the Ruleset, approving the Strategy Dataset, and declaring packaged V1 acceptance.
