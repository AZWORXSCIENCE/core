# Mission 07 — batch Fundamental Sciences compatibility evidence

Owner requested preparing all five scopes at once for a single Gemini research task. This extends the unreleased, open Core PR #9 Chemistry candidate (5af2f289b1c2df50c9d3addbce10fb2bf5ff142f); it does not modify the original Core schema 1.0.0 or activate repositories.

- Schema 1.1.0 now includes Mathematics, Physics, Chemistry, Biology, Statistics, Computer Science, Astronomy. Domain-specific prefixes and forward prerequisite directions are explicit; legacy behavior is preserved.
- Original schema 1.0.0 SHA-256: 6e25f3707f24d40beef2d0e511a4eeb3377450996bbdd6aba3717a1974cd1dcb (unchanged).
- 19 original + 17 Chemistry + 12 batch-domain contract tests = 48/48 passed on Python 3.12.16 / jsonschema 4.26.0.
- New validator accepted all 12 existing unchanged Mathematics/Physics concept records. No failed or skipped tests.
- Commands: python -m unittest discover -s tests -v; python validator.py ../mathematics/concepts/*/concept.json ../physics/concepts/*/concept.json.
- Synthetic fixture tests only. No curriculum, scientific reference research, physical experiments, rights grant, publication, release or validation promotion. Human reviews remain deferred per owner instructions. Remote CI will be checked against the new PR head.
