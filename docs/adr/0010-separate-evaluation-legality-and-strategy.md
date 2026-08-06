# Separate Hand Evaluation, Action Legality, and Strategy

The Hand Evaluator will derive hand facts, the Rules Engine will derive Legal Actions from the Ruleset and round context, and the Strategy Engine will resolve a Normalized Decision State through the Strategy Dataset and its declared Fallback Action. UI and training modules may consume these results but may not duplicate hand, legality, or strategy rules, keeping “what the hand is,” “what may be done,” and “what should be done” independently testable.
