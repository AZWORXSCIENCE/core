import unittest
from validator import ROOT, load_json, validate, PREREQUISITE_PREFIXES_V1_2

class AdvancedContractTests(unittest.TestCase):
    def test_advanced_domains(self):
        for domain in ["artificial-intelligence","robotics","quantum","engineering","energy","materials-science","neuroscience","aerospace"]:
            with self.subTest(domain=domain):
                obj = load_json(ROOT / "contracts" / "concept.example.json")
                obj.update(schema_version="1.2.0", domain=domain, id=domain+".fixture.example", prerequisites=[p+"fixture.prior" for p in PREREQUISITE_PREFIXES_V1_2[domain]])
                self.assertEqual(validate(obj), [])
                obj["prerequisites"] = [obj["id"]]
                self.assertTrue(validate(obj))
                obj["prerequisites"] = ["unknown.fixture.prior"]
                self.assertTrue(validate(obj))
                obj["prerequisites"] = []
                obj["schema_version"] = "1.1.0"
                self.assertTrue(validate(obj))
