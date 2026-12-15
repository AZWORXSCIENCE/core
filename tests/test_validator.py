import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from validator import MAX_BYTES, ROOT, load_json, main, validate


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.record = load_json(ROOT / "contracts" / "concept.example.json")

    def test_example(self):
        self.assertEqual(validate(self.record), [])

    def test_missing_field(self):
        del self.record["title"]
        self.assertTrue(validate(self.record))

    def test_unknown_field(self):
        self.record["unknown"] = True
        self.assertTrue(validate(self.record))

    def test_version(self):
        self.record["schema_version"] = "2.0.0"
        self.assertTrue(validate(self.record))

    def test_wrong_type(self):
        self.record["equations"] = "invalid"
        self.assertTrue(validate(self.record))

    def test_domain_prefix(self):
        self.record["domain"] = "physics"
        self.assertTrue(validate(self.record))

    def test_invalid_id(self):
        self.record["id"] = "math.algebra.invalid\n"
        self.assertTrue(validate(self.record))

    def test_self_prerequisite(self):
        self.record["prerequisites"] = [self.record["id"]]
        self.assertTrue(validate(self.record))

    def test_valid_prerequisite(self):
        self.record["prerequisites"] = ["math.arithmetic.integers"]
        self.assertEqual(validate(self.record), [])

    def test_duplicate_prerequisite(self):
        self.record["prerequisites"] = ["math.arithmetic.integers"] * 2
        self.assertTrue(validate(self.record))

    def test_invalid_prerequisite(self):
        self.record["prerequisites"] = ["not-a-concept"]
        self.assertTrue(validate(self.record))

    def test_blank_title(self):
        self.record["title"] = "   "
        self.assertTrue(validate(self.record))

    def test_blank_evidence(self):
        self.record["evidence"] = [" "]
        self.assertTrue(validate(self.record))

    def test_l1_needs_reference(self):
        self.record["validation"]["level"] = "L1"
        self.assertTrue(validate(self.record))

    def test_l2_to_l4_need_evidence(self):
        self.record["references"] = ["fixture-reference"]
        for level in ("L2", "L3", "L4"):
            with self.subTest(level=level):
                self.record["validation"]["level"] = level
                self.assertTrue(validate(self.record))

    def test_l2_structure_only(self):
        self.record["validation"]["level"] = "L2"
        self.record["references"] = ["fixture-reference"]
        self.record["evidence"] = ["fixture-evidence"]
        self.assertEqual(validate(self.record), [])

    def test_bad_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.json"
            for value in ('{"a":1,"a":2}', '{"a":NaN}', '{"a":Infinity}', '{'):
                with self.subTest(value=value):
                    p.write_text(value, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_json(p)

    def test_size_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.json"
            p.write_bytes(b" " * (MAX_BYTES + 1))
            with self.assertRaises(ValueError):
                load_json(p)

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            p = Path(tmp) / "record.json"
            p.write_text(json.dumps(self.record), encoding="utf-8")
            self.assertEqual(main([str(p)]), 0)
            p.write_text("{}", encoding="utf-8")
            self.assertEqual(main([str(p)]), 1)
            self.assertEqual(main([str(p), str(p) + ".missing"]), 1)


if __name__ == "__main__":
    unittest.main()
