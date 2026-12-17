"""Schema compatibility only: synthetic fixtures are not Chemistry curricula."""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path

from validator import ROOT, SCHEMA, SCHEMA_V1_1, load_json, main, validate
from jsonschema import Draft202012Validator

class ChemistryContractTests(unittest.TestCase):
    def setUp(self):
        self.legacy = load_json(ROOT / "contracts" / "concept.example.json")
        self.record = copy.deepcopy(self.legacy)
        self.record.update(
            schema_version="1.1.0",
            id="chemistry.fixture.structural-only",
            title="Synthetic schema-only fixture",
            domain="chemistry",
            prerequisites=["physics.measurement.si-units", "math.algebra.linear-equations"],
            learning_objectives=["Synthetic fixture for validator compatibility only."],
            assumptions=[],
            equations=[],
            references=[],
            evidence=[],
            validation={"level": "L0", "limitations": ["No scientific content or review."]},
        )

    def test_new_schema_is_valid_and_legacy_unchanged(self):
        v1 = load_json(SCHEMA)
        v11 = load_json(SCHEMA_V1_1)
        Draft202012Validator.check_schema(v1)
        Draft202012Validator.check_schema(v11)
        self.assertEqual(v1["properties"]["domain"]["enum"], ["mathematics", "physics"])
        self.assertEqual(v1["properties"]["schema_version"]["const"], "1.0.0")

    def test_chemistry_record(self):
        self.assertEqual(validate(self.record), [])

    def test_chemistry_internal_dependency(self):
        self.record["prerequisites"].append("chemistry.fixture.prerequisite")
        self.assertEqual(validate(self.record), [])

    def test_chemistry_requires_new_schema(self):
        self.record["schema_version"] = "1.0.0"
        self.assertTrue(validate(self.record))

    def test_legacy_record_still_passes(self):
        self.assertEqual(validate(self.legacy), [])

    def test_new_schema_accepts_existing_domains(self):
        for domain, cid in [("mathematics", "math.fixture.synthetic"), ("physics", "physics.fixture.synthetic")]:
            with self.subTest(domain=domain):
                obj = copy.deepcopy(self.legacy)
                obj.update(schema_version="1.1.0", domain=domain, id=cid)
                self.assertEqual(validate(obj), [])

    def test_wrong_chemistry_prefix_rejected(self):
        self.record["id"] = "math.fixture.structural-only"
        self.assertTrue(validate(self.record))

    def test_wrong_domain_rejected(self):
        self.record["domain"] = "biology"
        self.assertTrue(validate(self.record))

    def test_chemistry_id_wrong_case_rejected(self):
        self.record["id"] = "Chemistry.fixture.structural-only"
        self.assertTrue(validate(self.record))

    def test_chemistry_self_reference_rejected(self):
        self.record["prerequisites"] = [self.record["id"]]
        self.assertTrue(validate(self.record))

    def test_unknown_prerequisite_domain_rejected(self):
        self.record["prerequisites"] = ["biology.fixture.prerequisite"]
        self.assertTrue(validate(self.record))

    def test_reverse_dependency_rejected_for_both_versions(self):
        for version in ("1.0.0", "1.1.0"):
            for domain, cid in [("mathematics", "math.fixture.synthetic"), ("physics", "physics.fixture.synthetic")]:
                with self.subTest(version=version, domain=domain):
                    obj = copy.deepcopy(self.legacy)
                    obj.update(schema_version=version, domain=domain, id=cid, prerequisites=["chemistry.fixture.structural-only"])
                    self.assertTrue(validate(obj))

    def test_unknown_version_and_nonstring_rejected(self):
        for version in ("1.3.0", "../../other", 1, [], {}, None):
            with self.subTest(version=version):
                obj = copy.deepcopy(self.record)
                obj["schema_version"] = version
                self.assertTrue(validate(obj))

    def test_missing_version_rejected(self):
        del self.record["schema_version"]
        self.assertTrue(validate(self.record))

    def test_v11_preserves_required_fields_and_unknown_field_rejection(self):
        obj = copy.deepcopy(self.record)
        del obj["license"]
        self.assertTrue(validate(obj))
        self.record["unexpected"] = True
        self.assertTrue(validate(self.record))

    def test_v11_validation_levels_still_require_evidence(self):
        self.record["validation"]["level"] = "L2"
        self.assertTrue(validate(self.record))

    def test_cli_mixed_version_batch_and_bad_record(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            old = Path(tmp) / "v1.json"
            new = Path(tmp) / "v11.json"
            old.write_text(json.dumps(self.legacy), encoding="utf-8")
            new.write_text(json.dumps(self.record), encoding="utf-8")
            self.assertEqual(main([str(old), str(new)]), 0)
            self.record["id"] = "physics.fixture.synthetic"
            new.write_text(json.dumps(self.record), encoding="utf-8")
            self.assertEqual(main([str(old), str(new)]), 1)

if __name__ == "__main__":
    unittest.main()
