# Blackjack Basic Strategy Trainer

## Product Specification & Codex Engineering Instructions

### Version 0.1 鈥?Portugal / Casino Lisboa-Inspired Ruleset

---

# 1. Product Overview

Build a desktop Blackjack Basic Strategy training application in Python.

The application is intended primarily as an **offline practice and educational tool** for a recreational player preparing to play Blackjack in physical casinos in Portugal, particularly in a Lisbon-style casino environment.

The product must NOT be designed primarily as:

* a live casino assistant;
* a betting recommendation system;
* a card-counting system;
* a gambling prediction tool;
* a system that claims to generate guaranteed profit.

Its primary purpose is:

> Train the user to recognize Blackjack situations and execute the mathematically correct Basic Strategy decision quickly and consistently.

The target outcome is that the user can see:

```text
Player Hand + Dealer Upcard
```

and respond almost automatically with:

```text
HIT
STAND
DOUBLE
SPLIT
SURRENDER
```

with very high accuracy and progressively lower response time.

---

# 2. Product Story

The target user occasionally plays Blackjack at physical casinos in Portugal.

The player has observed a Blackjack environment using approximately:

```text
6 decks
Continuous / automatic shuffling
3:2 Blackjack payout
Dealer stands on 17
```

The player asked the dealer directly and was told that the table uses six decks.

The player also observed an automatic shuffling machine in which cards used during a round remain on the table/discard area while the round is being completed, and are returned to the machine afterwards.

The player does NOT currently want to become a professional card counter.

Instead, the immediate learning objective is:

> Master Basic Strategy before learning any advanced concepts.

The software should therefore reproduce the decisions that matter to an ordinary Basic Strategy player while still using a realistic Blackjack card/deck model underneath.

---

# 3. Reference Environment

The default application profile should be named something similar to:

```text
Lisbon 6-Deck CSM
```

or:

```text
Portugal 6-Deck Trainer
```

Do NOT claim that every Portuguese casino uses exactly this configuration.

Portuguese Blackjack regulations permit either four or six decks, while the target physical table for this project was observed by the user as a six-deck table.

The application should therefore distinguish between:

```text
Portuguese Blackjack rules
```

and:

```text
The default 6-deck training profile
```

rather than describing the latter as a universal Portuguese standard.

---

# 4. Source Confidence

Rules must be classified internally into three categories.

## A. Officially verified rules

The following are supported by Casino Lisboa's published Blackjack rules and/or Portuguese gaming regulations:

```text
Blackjack payout: 3:2

Dealer:
Stand on 17 or higher
Hit on 16 or lower

Deck count allowed under Portuguese regulations:
4 or 6 decks

Default project deck count:
6 decks

Pair splitting:
Allowed when the two initial cards have the same value

Re-splitting:
Allowed when another card of the same value is received

Split Aces:
Only one additional card is dealt to each Ace

Split Ace + 10-value:
Counts as 21
Does NOT count as natural Blackjack

Double:
Allowed when the first two cards total 9, 10 or 11

Double result:
Exactly one additional card
The hand then ends automatically

Double After Split:
Allowed when the post-split two-card hand totals 9, 10 or 11

Insurance:
Available when Dealer shows Ace
Maximum insurance bet = half of original wager
Insurance pays 2:1 if Dealer has Blackjack

Surrender:
Available after initial deal
Not available when Dealer upcard is Ace

Natural Blackjack:
Beats a non-Blackjack total of 21

Push:
Equal player/dealer totals result in a tie
```

## B. Field-observed assumptions

The following comes from the target user's real-world observation rather than a published Casino Lisboa specification:

```text
Target table used 6 decks.

The table appeared to use a Continuous Shuffling Machine / automatic shuffler.

Cards from the current round were returned to the machine after the round was completed.
```

These must be implemented as a configurable simulation assumption, NOT treated as a universal law about all CSM hardware.

## C. Rules requiring explicit modelling decisions

Before the final Basic Strategy matrix is frozen, verify how the application will handle:

```text
Special 6-7-8 suited bonus
Triple-7 bonus
Even Money
Maximum number of re-splits
Exact CSM machine behaviour
Any casino-specific operational restriction not explicit in regulation
```

These must not be silently guessed.

---

# 5. Important Casino Lisboa Special Rule

Casino Lisboa publishes an additional special payout:

```text
6-7-8 of the same suit making 21
OR
three 7s making 21
```

receives a special award equal to three times the bet, without necessarily replacing the normal outcome of the hand.

This rule potentially changes the exact Expected Value of some decisions.

Therefore the project must distinguish between:

```text
STANDARD BASIC STRATEGY MODE
```

and potentially:

```text
CASINO LISBOA EXACT-EV MODE
```

if special bonuses are later incorporated into the strategy calculation.

Do NOT assume a generic online Basic Strategy chart is automatically mathematically exact for this special Portuguese payout structure.

---

# 6. Core Product Principle

The Strategy Engine must be deterministic.

Do NOT use:

* OpenAI;
* LLMs;
* machine learning;
* reinforcement learning;
* external APIs

to determine the correct action.

The Basic Strategy decision space is finite and small.

The engine should map a normalized Blackjack state to one action.

Conceptually:

```text
Player cards
        +
Dealer upcard
        +
Current rules
        鈫?
Hand evaluation
        鈫?
Normalized state
        鈫?
Basic Strategy Matrix
        鈫?
H / S / D / P / R
```

---

# 7. Why a Matrix Is Sufficient

Do NOT enumerate every possible card sequence.

For Basic Strategy, player hands can be normalized into three main categories:

```text
Hard hands
Soft hands
Pairs
```

Dealer upcards normalize into:

```text
2
3
4
5
6
7
8
9
10
A
```

where:

```text
10 / J / Q / K
```

are equivalent as Dealer 10-value upcards for strategy purposes.

Approximate matrix size:

```text
Hard states: roughly 170 cells
Soft states: roughly 80 cells
Pair states: roughly 100 cells
```

Therefore the strategy decision table is only a few hundred cells.

This should be stored as readable deterministic data structures rather than thousands of manually enumerated physical card combinations.

---

# 8. Real Card Model

Although the strategy space is small, the simulation layer must model real cards.

For the default game:

```text
6 decks 脳 52 cards = 312 physical cards
```

Each deck contains:

```text
A
2
3
4
5
6
7
8
9
10
J
Q
K
```

across:

```text
Spades
Hearts
Diamonds
Clubs
```

Therefore across six decks:

```text
24 Aces
24 Twos
...
24 Tens
24 Jacks
24 Queens
24 Kings
```

There are:

```text
96 ten-value cards
```

because:

```text
10 + J + Q + K
```

all have Blackjack value 10.

---

# 9. Shoe Behaviour

Never generate a Blackjack hand using:

```python
random.choice(...)
```

independently for every card.

That would incorrectly allow unrestricted replacement.

Instead:

```text
Create 312 physical Card objects
Shuffle the shoe
Draw cards from the shoe
Remove each drawn card from the current available shoe
```

Conceptually:

```python
shoe = create_six_deck_shoe()
shuffle(shoe)

card = shoe.pop()
```

A card that is physically on the table during the current round cannot simultaneously be drawn again from the same active card pool.

---

# 10. CSM Simulation Model 鈥?V1

For Version 1, use a simplified round-level approximation of the observed CSM behaviour.

Model:

```text
Create / prepare 312-card shoe
        鈫?
Shuffle
        鈫?
Start round
        鈫?
Deal all current-round cards without replacement
        鈫?
Player actions
        鈫?
Dealer actions
        鈫?
Round settlement
        鈫?
Return used cards
        鈫?
Re-randomize / reset shoe
        鈫?
Next round
```

This is a modelling approximation.

Do NOT claim that it reproduces the mechanical internals of every Continuous Shuffling Machine.

The purpose of this implementation is to provide realistic within-round card removal while preventing traditional long-term shoe counting from becoming part of the Basic Strategy trainer.

---

# 11. Hand Evaluation

Create a dedicated Hand Evaluator.

It must correctly determine:

```text
Total
Hard / Soft
Blackjack
Bust
Pair
Number of cards
Split origin
```

Examples:

```text
A + 6
=
Soft 17
```

```text
A + 6 + 10
=
Hard 17
```

```text
10 + A
=
Natural Blackjack
```

but:

```text
Split Ace + 10
=
21
NOT Blackjack
```

---

# 12. Action Model

Use an Enum.

Example:

```python
class Action(Enum):
    HIT = "H"
    STAND = "S"
    DOUBLE = "D"
    SPLIT = "P"
    SURRENDER = "R"
```

Do NOT distribute arbitrary action strings throughout the codebase.

---

# 13. Double Behaviour

This rule is important and must be enforced by the game state machine.

If a player Doubles:

```text
Original wager
        鈫?
Wager doubles
        鈫?
Exactly ONE new card is dealt
        鈫?
Automatic Stand
```

Example:

```text
Player initial total: 10
Dealer: 6

Decision:
DOUBLE

Player receives:
5

Final hand:
15

The player may NOT Hit again.
```

The UI must therefore NOT present another Hit/Stand decision after a Double.

---

# 14. Split Behaviour

A Player cannot be represented by only one mutable hand.

The data model must support:

```python
player.hands: list[PlayerHand]
```

Example:

```text
8 + 8
鈫?
Split
鈫?
Hand 1: 8 + ...
Hand 2: 8 + ...
```

Each hand must have its own:

```text
cards
bet multiplier
completion state
split origin
double state
result
```

Re-splitting must be architecturally supported.

Double After Split must also be architecturally supported because Portuguese rules explicitly allow it when the new two-card hand totals 9, 10 or 11.

---

# 15. Dealer Behaviour

Default:

```text
Dealer stands on all totals of 17 or higher.
Dealer hits all totals of 16 or lower.
```

This includes Soft 17:

```text
Dealer must Stand.
```

The default rule therefore corresponds to:

```text
S17
```

---

# 16. Surrender Behaviour

Surrender must only be offered during the initial decision state.

Default Portuguese-style rule:

```text
Dealer upcard = Ace
鈫?Surrender unavailable
```

```text
Dealer upcard 鈮?Ace
鈫?Surrender may be available
```

Because the Portuguese dealing/settlement sequence differs from many U.S. Blackjack implementations, do NOT copy a generic American "Late Surrender" chart without validating the resulting EV against this ruleset.

---

# 17. Insurance

Insurance should exist in the simulation because it exists in the actual rules.

However, the Basic Strategy training answer for a non-counting player should default to:

```text
DECLINE INSURANCE
```

Insurance must be conceptually separate from the player's Hit/Stand/Double/Split decision.

Optional future training question:

```text
Dealer shows Ace.

Insurance?

YES / NO
```

Correct Basic Strategy response:

```text
NO
```

unless a future advanced card-counting module explicitly changes the context.

---

# 18. Primary User Objective

Measure TWO things:

```text
Accuracy
+
Decision speed
```

The end goal is not merely:

```text
"The user eventually knows the answer."
```

It is:

```text
"The user recognizes the situation almost immediately."
```

Target progression could look like:

```text
Accuracy: 78%
Average response: 4.2 sec

鈫?

Accuracy: 93%
Average response: 2.1 sec

鈫?

Accuracy: 99%
Average response: 0.9 sec
```

---

# 19. Core Training Modes

The architecture should eventually support:

## Random Practice

Generate realistic random hands.

Immediately show whether the answer is correct.

## Hard Hands

Train only Hard totals.

Particularly emphasize difficult totals around:

```text
9鈥?6
```

## Soft Hands

Train hands containing a usable Ace.

## Pair Training

Train Split decisions.

## Surrender Training

Train surrender boundaries.

## Double Training

Train valid and optimal Double decisions.

## Weakness Training

Increase the probability of situations the user frequently answers incorrectly.

## Exam Mode

Example:

```text
50 questions
No immediate feedback

Final:
46 / 50
92%
```

Then provide error review.

## Casino Simulation Mode

Simulate an actual Blackjack table with other AI-controlled players.

---

# 20. Casino Table Simulation

The long-term architecture should support approximately:

```text
Seat 1
Seat 2
Seat 3
Seat 4
Seat 5
Seat 6
USER
DEALER
```

The user may choose to sit in the last position.

AI players act automatically using the same Basic Strategy Engine.

Their cards must be dealt from the SAME physical 312-card shoe used by the user.

Therefore if 30 cards are visible on the table before the user's next Hit:

```text
those 30 cards are genuinely unavailable
within the current simulated round.
```

However:

Basic Strategy Mode must NOT require the user to count those cards.

The user should still decide primarily from:

```text
Player Hand
+
Dealer Upcard
```

---

# 21. Out of Scope for Version 1

Do NOT implement the following during the first development phase:

```text
Hi-Lo counting
Running Count
True Count
Bet Spread
Index Deviations
Professional advantage-play tools
Bankroll optimization
Live casino camera recognition
OCR
Computer vision
AI decision generation
Network multiplayer
Real-money gambling
Casino account integration
```

Leave architectural room for an advanced counting trainer in the future, but do not build it now.

---

# 22. Recommended Technology

Language:

```text
Python 3.12+
```

Desktop UI:

```text
PySide6
```

Testing:

```text
pytest
```

Local persistence:

```text
SQLite
```

No backend server is required.

No cloud infrastructure is required.

No external API is required.

---

# 23. Architectural Layers

Use clean separation between:

```text
1. Domain / Cards
2. Rules
3. Hand Evaluation
4. Strategy Engine
5. Game State Machine
6. Training Engine
7. Statistics
8. Persistence
9. Desktop UI
```

The UI must NEVER contain Blackjack strategy logic.

For example, this is prohibited:

```python
if total == 12 and dealer == 3:
    show_hit()
```

Instead:

```python
action = strategy_engine.get_action(
    player_hand,
    dealer_upcard,
    rules
)
```

The UI only renders the returned decision.

---

# 24. Initial High-Level Directory Structure

```text
blackjack-trainer/
鈹?
鈹溾攢鈹€ pyproject.toml
鈹溾攢鈹€ README.md
鈹溾攢鈹€ main.py
鈹?
鈹溾攢鈹€ blackjack/
鈹?  鈹溾攢鈹€ core/
鈹?  鈹?  鈹溾攢鈹€ card.py
鈹?  鈹?  鈹溾攢鈹€ shoe.py
鈹?  鈹?  鈹溾攢鈹€ hand.py
鈹?  鈹?  鈹溾攢鈹€ player.py
鈹?  鈹?  鈹溾攢鈹€ dealer.py
鈹?  鈹?  鈹斺攢鈹€ game.py
鈹?  鈹?
鈹?  鈹溾攢鈹€ rules/
鈹?  鈹?  鈹溾攢鈹€ game_rules.py
鈹?  鈹?  鈹斺攢鈹€ portugal_lisbon.py
鈹?  鈹?
鈹?  鈹溾攢鈹€ strategy/
鈹?  鈹?  鈹溾攢鈹€ actions.py
鈹?  鈹?  鈹溾攢鈹€ hard_table.py
鈹?  鈹?  鈹溾攢鈹€ soft_table.py
鈹?  鈹?  鈹溾攢鈹€ pair_table.py
鈹?  鈹?  鈹溾攢鈹€ surrender_table.py
鈹?  鈹?  鈹斺攢鈹€ engine.py
鈹?  鈹?
鈹?  鈹溾攢鈹€ trainer/
鈹?  鈹?  鈹溾攢鈹€ generator.py
鈹?  鈹?  鈹溾攢鈹€ question.py
鈹?  鈹?  鈹溾攢鈹€ session.py
鈹?  鈹?  鈹斺攢鈹€ statistics.py
鈹?  鈹?
鈹?  鈹溾攢鈹€ storage/
鈹?  鈹?  鈹斺攢鈹€ database.py
鈹?  鈹?
鈹?  鈹斺攢鈹€ ui/
鈹?      鈹溾攢鈹€ main_window.py
鈹?      鈹溾攢鈹€ practice_page.py
鈹?      鈹溾攢鈹€ strategy_page.py
鈹?      鈹溾攢鈹€ statistics_page.py
鈹?      鈹溾攢鈹€ settings_page.py
鈹?      鈹斺攢鈹€ widgets/
鈹?
鈹斺攢鈹€ tests/
    鈹溾攢鈹€ test_hand.py
    鈹溾攢鈹€ test_shoe.py
    鈹溾攢鈹€ test_hard_strategy.py
    鈹溾攢鈹€ test_soft_strategy.py
    鈹溾攢鈹€ test_pair_strategy.py
    鈹溾攢鈹€ test_surrender.py
    鈹溾攢鈹€ test_double.py
    鈹斺攢鈹€ test_game_flow.py
```

This is an initial architecture, not an immutable requirement.

Do not over-engineer modules before they are needed.

---

# 25. Development Philosophy for Codex

Do NOT attempt to build the entire application in one pass.

Development must proceed through human-confirmed gates.

After every phase:

```text
Implement
鈫?
Run tests
鈫?
Present what changed
鈫?
Wait for human review
鈫?
Continue
```

Do not silently introduce new Blackjack rules.

Do not infer casino behaviour where the product specification marks something as uncertain.

Do not redesign confirmed architecture without explaining why.

---

# 26. Development Phases

## Phase 0 鈥?Ruleset Confirmation

No UI.

Create a machine-readable description of all known rules.

Explicitly mark:

```text
VERIFIED
FIELD_OBSERVED
UNCONFIRMED
```

Human must approve before strategy coding begins.

---

## Phase 1 鈥?Core Domain

Implement:

```text
Card
Rank
Suit
Shoe
Hand
HandEvaluator
GameRules
```

Required validation:

```text
6-deck shoe contains exactly 312 cards.
Each rank/suit combination appears exactly six times.
Drawing removes a card.
Hand totals correctly handle multiple Aces.
Blackjack and normal 21 are distinguishable.
```

Stop for review.

---

## Phase 2 鈥?Basic Strategy Specification

Before writing gameplay:

Create human-readable matrices for:

```text
Hard
Soft
Pair
Surrender
```

Do NOT derive these from memory without review.

Every decision cell must eventually be testable.

Stop for human approval of the matrix.

---

## Phase 3 鈥?Strategy Engine

Implement deterministic lookup.

Create exhaustive parameterized pytest coverage.

Target:

```text
Every strategy cell has an automated test.
```

Stop for review.

---

## Phase 4 鈥?CLI Trainer

Build a simple terminal trainer first.

Example:

```text
PLAYER
8鈾?8鈾?

DEALER
10鈾?

[H] Hit
[S] Stand
[D] Double
[P] Split
[R] Surrender

>
```

Show:

```text
CORRECT
```

or:

```text
INCORRECT
Correct action: SPLIT
```

This proves the trainer works before introducing GUI complexity.

Stop for review.

---

## Phase 5 鈥?PySide6 Desktop UI

Only after the engine is stable.

Build:

```text
Home
Practice
Strategy Chart
Statistics
Settings
```

The initial interface should look like a clean modern Blackjack training application, not a developer/debugging tool.

---

## Phase 6 鈥?Statistics

Persist locally:

```text
Questions attempted
Correct answers
Incorrect answers
Accuracy
Average response time
Current streak
Best streak
Accuracy by category
Most-missed situations
```

Use SQLite.

---

## Phase 7 鈥?Weakness Training

Use historical error rates to increase the frequency of difficult scenarios.

This must remain deterministic statistical weighting.

No AI required.

---

## Phase 8 鈥?Full Casino Simulation

Add:

```text
Multiple seats
AI players
Physical 312-card shoe
Dealer state machine
Split hands
Double
Surrender
Settlement
CSM round reset approximation
```

This comes AFTER the Basic Strategy trainer is proven correct.

---

# 27. Testing Standard

Strategy correctness is more important than visual polish.

Example required tests:

```python
def test_hard_12_vs_3():
    assert action(...) == Action.HIT
```

```python
def test_hard_12_vs_4():
    assert action(...) == Action.STAND
```

```python
def test_double_draws_exactly_one_card():
    ...
```

```python
def test_split_ace_plus_ten_is_not_blackjack():
    ...
```

```python
def test_shoe_contains_312_cards():
    ...
```

The final strategy matrix should be covered through parameterized tests rather than hundreds of manually repeated test functions.

---

# 28. UX Direction

The visual identity should feel like:

```text
Modern
Minimal
Dark casino-table inspired
High contrast
Fast to read
Large action buttons
Low distraction
```

The primary practice screen should prioritize:

```text
Dealer card
Player cards
Current hand classification
Five possible actions
Immediate feedback
Score
Response time
```

Do not add unnecessary casino animation that slows training.

Training speed is more important than visual spectacle.

---

# 29. Success Criteria

Version 1 is successful when the user can:

1. Launch the desktop application locally.
2. Select the Lisbon 6-Deck training profile.
3. Receive realistic random Blackjack hands.
4. Choose H / S / D / P / R.
5. Receive deterministic correct/incorrect feedback.
6. Read a short explanation of the correct action.
7. Review the complete Basic Strategy chart.
8. Track accuracy.
9. Track response time.
10. Identify the situations most frequently answered incorrectly.

A later version may add realistic table simulation.

---

# 30. Product Boundary

This product trains decision quality.

It does NOT promise that following Basic Strategy will produce long-term profit.

Basic Strategy attempts to maximize expected value / minimize house advantage under a specified Blackjack ruleset.

Short-term results remain random.

The application should communicate this clearly and neutrally.

---

# 31. Current Ruleset Snapshot

Use this as the initial draft configuration:

```yaml
profile:
  name: "Lisbon 6-Deck CSM"
  region: "Portugal"
  reference_environment: "Casino Lisboa-style Blackjack"

shoe:
  decks: 6
  cards_per_deck: 52
  total_cards: 312
  shuffle_model: "round_reset_csm_approximation"

dealer:
  stands_on: 17
  hits_soft_17: false

blackjack:
  payout: "3:2"
  split_21_is_blackjack: false

double:
  allowed_initial_totals:
    - 9
    - 10
    - 11
  cards_after_double: 1
  automatic_stand: true
  double_after_split: true

split:
  enabled: true
  resplit: true
  split_aces_one_card: true

surrender:
  enabled: true
  allowed_vs_dealer_ace: false

insurance:
  enabled: true
  payout: "2:1"
  basic_strategy_default: "DECLINE"

special_rewards:
  suited_678:
    exists: true
    implementation_status: "PENDING_PRODUCT_DECISION"

  triple_7:
    exists: true
    implementation_status: "PENDING_PRODUCT_DECISION"

counting:
  enabled_in_v1: false

trainer:
  primary_goal: "basic_strategy_mastery"
  record_accuracy: true
  record_response_time: true
```

---

# 32. Human Confirmation Gates

Do NOT proceed blindly past these gates.

## Gate A 鈥?Exact Strategy Scope

Human must decide whether Version 1 should train:

```text
A. Standard Basic Strategy adapted to the main Portuguese rules
```

or:

```text
B. Exact Casino Lisboa EV-optimal strategy including the special 6-7-8 / 7-7-7 awards
```

This decision must happen BEFORE freezing the Basic Strategy matrix.

## Gate B 鈥?CSM Accuracy Level

Human must decide whether:

```text
Round-reset approximation
```

is sufficient, or whether the actual CSM model should be researched further.

For Basic Strategy training, the approximation is likely sufficient.

## Gate C 鈥?Training Modes

Human must approve which modes belong in V1:

```text
Random
Hard
Soft
Pairs
Double
Surrender
Weakness
Exam
Casino Simulation
```

Not every mode needs to ship in the first build.

## Gate D 鈥?UI Scope

Human must approve whether the initial product should be:

```text
CLI first 鈫?PySide6
```

or:

```text
PySide6 immediately
```

Recommended:

```text
CLI first for validation,
then PySide6.
```

---

# 33. Codex First Instruction

When this specification is first provided to Codex:

DO NOT start building the GUI.

First:

1. Read the entire specification.
2. Summarize the understood product requirements.
3. Identify contradictions or unresolved rules.
4. Propose the minimal Phase 0 data model.
5. Do not implement gameplay until the ruleset has been confirmed.
6. Do not invent missing Blackjack rules.
7. Preserve a test-first architecture.
8. Keep the project fully local and Python-native.

The first coding task should only begin after Phase 0 is approved.

---

# 34. References Used to Define the Ruleset

The product specification is based on:

* Casino Lisboa's published Blackjack rules.
* Portuguese regulated Blackjack/21 execution rules.
* Field observations from the target physical Blackjack table.

Official sources establish that Casino Lisboa pays Blackjack at 3:2, stands the dealer on 17+, allows Double on initial totals of 9/10/11, Split, Insurance and Surrender except against Dealer Ace. Portuguese regulation additionally confirms four-or-six-deck play, re-splitting and Double After Split.

CSM usage at the target table is currently treated as a field-observed configuration rather than an official universal Casino Lisboa rule.

