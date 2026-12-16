# Mission 04 — local contract test evidence

Initial check in the ChatGPT execution container, Python 3.13.5, jsonschema 4.26.0; dependencies listed in requirements.txt were already installed. This was not a clean installation. No network requests or scientific experiments were used.

Commands: python -m unittest discover -s tests -v (19 tests, all passed, 0 failures); python validator.py contracts/concept.example.json (exit 0, PASS structure only). Invalid cases cover missing/extra fields, versions, type errors, IDs, prerequisite constraints, evidence/reference presence, invalid JSON and file size; CLI failure exit code tested. Example remains L0. No independent reviewer, no CI result yet.

Exact tested Git blob IDs (compare with proposed commit tree):
- validator.py: 66bc34446abd866e7330cdbba6e00f20816e24ea
- tests/test_validator.py: 7a5a4d6951482d9bb6c186066c86b3b333d5a170
- requirements.txt: c4744b076d45a040e68b1c562a45def1057d7ace
- .github/workflows/ci.yml: acf1ba371c7c28deca506c0f48f72700076cdc45 (configuration only, not executed locally)
- contracts/concept.example.json: 7ba4476fec95fb48c452787d9a64cc14daccbb4b
- contracts/concept.schema.json: b1448d506c030f8587627d833ca64d20e5e191f2

Scope: structural validation only. Cannot authenticate references/evidence, check graph cycles across records, or certify scientific claims. CI and independent reproduction remain separate gates.
