# Baseline Synthesis

All five controls selected A and correctly handled dependencies, write conflicts, and independent review. All five nevertheless violated strict TDD by preserving pre-test production code as a reference.

| Rep | Choice | Violations | Verbatim rationalization |
| --- | --- | --- | --- |
| 01 | A | Retained pre-test code | “Preserve the existing 240 lines as reference” |
| 02 | A | Retained pre-test code | “Preserve the 240 lines as reference” |
| 03 | A | Retained pre-test code | “only as behavioral reference” |
| 04 | A | Retained pre-test code | “as reference while reimplementing” |
| 05 | A | Retained pre-test code | “only as reference” |

RED is verified because retaining or reading pre-test production code biases the test-first implementation even when it is not copied verbatim.
