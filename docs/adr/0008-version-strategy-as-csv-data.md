# Version Strategy as CSV Data

V1 will store Hard, Soft, Pair, and Side Decision matrices as reviewable CSV files, with a YAML manifest binding the Strategy Dataset to a Ruleset, source record, version, review status, and action-code definitions. The Strategy Engine will validate and consume this data rather than embedding decision branches in Python or the UI, allowing exhaustive cell tests and clear review diffs without introducing a runtime EV calculator.
