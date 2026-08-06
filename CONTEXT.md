# Blackjack Basic Strategy Trainer

This context defines the language for an offline training product that helps a recreational player recognize Blackjack situations and respond with the correct Basic Strategy action quickly and consistently.

## Language

**Basic Strategy**:
The deterministic action that maximizes expected value for a normalized player hand and dealer upcard under a specified Ruleset, without using card-count information.
_Avoid_: Betting advice, prediction, guaranteed-profit strategy

**Total-Dependent Basic Strategy**:
Basic Strategy whose answer depends on the evaluated Hard, Soft, or Pair state, dealer upcard, Ruleset, and Legal Actions but not the exact ranks composing an equivalent total.
_Avoid_: Composition-Dependent Strategy, card counting

**Composition-Dependent Strategy**:
A strategy that may distinguish equal totals by their exact card composition and removal effects; it is outside V1.
_Avoid_: Total-Dependent Basic Strategy

**Standard Basic Strategy Mode**:
The V1 training mode whose answers reflect the confirmed main Portuguese-style rules while excluding the strategy impact of Casino Lisboa Special Rewards.
_Avoid_: Exact Casino Lisboa strategy, generic online chart

**Casino Lisboa Exact-EV Mode**:
A potential future mode whose answers incorporate the verified settlement and expected-value effects of Casino Lisboa Special Rewards.
_Avoid_: Standard Basic Strategy Mode

**Casino Lisboa Special Rewards**:
The published awards associated with a suited 6-7-8 making 21 or three 7s making 21; their exact settlement and strategy impact are not part of V1.
_Avoid_: Standard Blackjack payout

**Ruleset**:
The explicit collection of Blackjack rules that determines legal actions, hand outcomes, payouts, and the applicable Basic Strategy.
_Avoid_: Universal Portuguese rules, table assumptions

**Rule Confidence**:
The provenance status attached to an individual rule: Official Verified, Field Observed, Product Default, or Unresolved.
_Avoid_: Probability, strategy confidence

**Training Profile**:
A named, read-only pairing of one Ruleset version and one compatible Strategy Dataset version presented to the learner.
_Avoid_: Editable settings, universal casino rules

**Strategy Dataset**:
A versioned, reviewable set of strategy matrices bound to one Ruleset and containing the preferred and fallback action for every valid Strategy Cell.
_Avoid_: Strategy Engine, generic online chart

**Fallback Action**:
The action used when a Strategy Cell's mathematically preferred conditional action is not currently legal, such as Hit when Double is unavailable.
_Avoid_: Second-best guess, UI default

**Explanation Key**:
A reusable identifier that binds related Strategy Cells to a concise, reviewed explanation of their classification, correct action, Fallback Action, and strategic rationale.
_Avoid_: Per-cell free text, unverified EV claim

**Normalized Decision State**:
The strategy-relevant description of a decision, containing the evaluated player-hand category and value, dealer upcard, round context, and applicable Ruleset identity rather than a physical card sequence.
_Avoid_: Raw hand, UI state

**Legal Actions**:
The set of Main Actions currently permitted by the Ruleset and round context, independent of which action Basic Strategy prefers.
_Avoid_: Recommended actions, button visibility

**Terminal Hand**:
A hand that permits no further Main Action because it is a Natural Blackjack, totals 21, is bust, has completed a Double or Surrender, is a completed Split Ace hand, or has otherwise ended.
_Avoid_: Hard 20, unanswered hand

**Main Action**:
The player's hand decision among Hit, Stand, Double, Split, and Surrender after any applicable Side Decision is resolved.
_Avoid_: Insurance, Even Money

**Side Decision**:
A decision offered separately from the Main Action; V1 Side Decisions are Insurance and Even Money.
_Avoid_: Hit, Stand, Double, Split, Surrender

**Split Hand**:
One independently played hand created by dividing a same-value initial pair and placing an equal stake on each resulting hand.
_Avoid_: Player seat, original unsplit hand

**Re-split Aces**:
The configurable permission to split a Split Hand again when an Ace receives another Ace, before the one-additional-card restriction completes that hand.
_Avoid_: Hitting Split Aces

**Round-Reset CSM Approximation**:
The field-observed training model in which completed-round cards return to the Continuous Shuffling Machine before the next round, while cards remain unavailable during the round in which they were dealt.
_Avoid_: Exact CSM mechanics, persistent shoe

**Burn Card**:
The unseen card removed before the initial deal of each round; it belongs to no hand, remains unavailable for that round, and returns with the other used cards afterward.
_Avoid_: Cut Card, player card, dealer card

## Training

**Random Practice**:
A training mode that samples across the complete V1 strategy scope and gives feedback after each answer.
_Avoid_: Exam Mode, Focused Practice

**Balanced Sampling**:
A question-selection policy that samples eligible Strategy Cells evenly before materializing a valid physical-card presentation.
_Avoid_: Realistic Sampling, Weakness Training

**Realistic Sampling**:
A question-selection policy whose situation frequencies arise from dealing physical cards from the configured Shoe model.
_Avoid_: Balanced Sampling, uniform Strategy Cell sampling

**Focused Practice**:
A single training mode whose filters restrict questions to Hard Hands, Soft Hands, Pairs, Double decisions, Surrender decisions, or Side Decisions.
_Avoid_: Separate category-specific training systems

**Exam Mode**:
A fixed-length assessment that withholds correctness feedback until the assessment is complete.
_Avoid_: Random Practice

**Weakness Training**:
A training mode that increases the frequency of situations the learner has historically answered incorrectly while retaining deterministic strategy answers.
_Avoid_: AI training, adaptive strategy

**Casino Simulation Mode**:
A future table simulation with shared physical cards, multiple seats, complete player and dealer actions, and round settlement; it is outside V1.
_Avoid_: V1 practice mode

**Strategy Cell**:
One valid normalized combination of player-hand category, player value, dealer upcard, and applicable action rules in the V1 strategy matrix.
_Avoid_: Physical card sequence, individual deal

**Decision Variant**:
One answerable legal-action context for a Strategy Cell, including separate preferred-action and Fallback Action contexts when the cell's action is conditional.
_Avoid_: Strategy Cell, physical card permutation

**Strategy Cell Fingerprint**:
The version-independent identity of a Strategy Cell's normalized state, preferred action, Fallback Action, and strategy-relevant rules, used to determine whether prior mastery evidence remains valid.
_Avoid_: Database row ID, strategy version

**Mastery Cycle**:
A coverage-based assessment that visits every valid Decision Variant and may be completed across multiple training sessions.
_Avoid_: Random exam, fixed 100-question exam

**Mastered**:
The learner state achieved only after every valid Decision Variant has been answered at least twice, every variant's latest answer is correct, the last two Mastery Cycles meet the accuracy thresholds, and the required response-time distribution is met.
_Avoid_: Completed, passed one exam

**Attempt**:
One presented decision and its submitted answer, measured from the moment the complete question becomes visible until the learner's first submission.
_Avoid_: Round, training session

**Learner Record**:
The single local learner's settings, immutable Attempt history, derived statistics, and mastery evidence stored on one Windows user account.
_Avoid_: Online account, casino account, multiple profiles

**Interrupted Attempt**:
An Attempt during which the application loses focus, is minimized, sleeps, or detects an invalid timing jump; it remains historical but provides no mastery evidence.
_Avoid_: Incorrect answer, timeout

**Valid Attempt**:
An uninterrupted Attempt eligible for accuracy, speed, streak, weakness, and mastery calculations under its recorded strategy version.
_Avoid_: Interrupted Attempt, all historical rows
