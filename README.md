![AZWORX SCIENCE — core repository header](https://raw.githubusercontent.com/AZWORXSCIENCE/.github/8484d5889581d0a60b0e62708364656e65051f30/branding/repositories/core/header.svg)

# AZWORX Science — core

Infrastruktur komputasi ilmiah.

**Open Knowledge. Verifiable Science. Intelligent Research.**

Shared concept schemas, validators and reproducibility utilities. Status: Mission 04 validator candidate, not a scientific validation or released package. See [science](https://github.com/AZWORXSCIENCE/science), [AGENTS.md](AGENTS.md) and [roadmap](ROADMAP.md).

## Run locally

Python 3.13.5 was used in the initial local checks. From the repository root:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python validator.py contracts/concept.example.json
```

Windows: activate with .venv\Scripts\activate instead.

The CLI returns 0 when all records pass structural checks, 1 if any fail, 2 for invalid CLI usage. It preserves the V1 contract and checks required fields, concept IDs, prerequisite syntax, self-references, references/evidence presence and bounded strict JSON parsing. It does not fetch references, check cross-record graph cycles, validate units, prove formulas or certify evidence. L2–L4 remain human-governed claims; fixture strings are not evidence.

## Versioned contract compatibility

The original schema at contracts/concept.schema.json remains byte-for-byte unchanged (1.0.0). The additive [1.1.0 schema](contracts/concept.schema.v1.1.0.json) supports Chemistry, Biology, Statistics, Computer Science, Astronomy, and Earth Science as well as Mathematics and Physics. The CLI dispatches only to these two fixed local contracts by schema_version. Each new domain has its own prefix and explicitly allowed prerequisite directions in the validator; no reverse dependencies from legacy domains into the six new domains. Structural support does not activate any reserved repository. Existing 1.0.0 concept records need no migration. Unknown versions are rejected. Test fixtures are synthetic and do not constitute scientific content.

See [Mission 07 compatibility evidence](evidence/mission-07-chemistry-compatibility.md). Core validates structure only, not scientific review or publication readiness.

## Contribution and rights

See [CONTRIBUTING.md](CONTRIBUTING.md). Governance V2.1 is founder-approved; the [multi-license policy](https://github.com/AZWORXSCIENCE/science/blob/main/LICENSING.md) applies only to explicitly marked, rights-cleared works. Existing implementation, tests and copied contracts are not granted a new license by this notice. No release or scientific truth is claimed. Read [local test evidence](evidence/mission-04-local.md), [final engineering audit](evidence/mission-04-final-audit.md) and [file-specific licensing scope](LICENSING.md).
