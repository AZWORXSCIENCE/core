# Mission 04 — post-merge engineering checks

On 2026-12-16 the reviewed [Core snapshot](https://github.com/AZWORXSCIENCE/core/tree/46b19bfead19ddebf3462302915ae448273e2425) was `46b19bfead19ddebf3462302915ae448273e2425`. The schema and example matched the corresponding archived V1 files byte for byte.

| Check | Observed outcome |
| --- | --- |
| [Core contract checks, push to main](https://github.com/AZWORXSCIENCE/core/actions/runs/49696120082) | Completed successfully in the workflow's isolated environment |
| `python -m unittest discover -s tests -v` | 19 passed, 0 failures, 0 skipped |
| `python validator.py contracts/concept.example.json` | Exit 0, PASS (structure only) |
| `python validator.py` without files | Exit 2 |
| In-memory presence matrix | All 15 expectations matched |

For each level L0–L4, copy the example and set validation.level. Test empty references and evidence, one placeholder reference only, then one placeholder each for references and evidence. Expect L0 to accept all three, L1 to require the reference, and L2–L4 to require both. No placeholder was published as evidence.

The local recheck used Python 3.12.16 and jsonschema 4.26.0 with preinstalled packages. rpds-py was 2026.6.3 locally versus 2026.5.1 in requirements.txt. The other four package versions matched. This AI-assisted recheck is separate from the initial run and does not constitute independent human review. The example remains L0. A valid structure cannot prove source accuracy, mathematical correctness, or evidence quality.
