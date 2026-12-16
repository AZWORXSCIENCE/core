"""Synthetic schema coverage for the additional Fundamental Sciences domains."""
import copy
import unittest

from validator import ROOT, load_json, validate

DOMAINS = {
    "biology": ["math.algebra.linear-equations", "physics.measurement.si-units",
                "chemistry.fundamentals.atomic-structure", "biology.fixture.prior"],
    "statistics": ["math.probability.discrete-intro", "statistics.fixture.prior"],
    "computer-science": ["math.functions.linear-functions", "computer-science.fixture.prior"],
    "astronomy": ["physics.mechanics.energy-conservation", "math.geometry.vectors-2d",
                  "astronomy.fixture.prior"],
    "earth-science": ["math.algebra.linear-equations", "physics.measurement.si-units",
                      "chemistry.fundamentals.chemical-bonding", "statistics.descriptive.summary",
                      "astronomy.planetary.solar-system", "earth-science.fixture.prior"],
}


def fixture(domain, prerequisites=()):
    obj = copy.deepcopy(load_json(ROOT / "contracts" / "concept.example.json"))
    obj.update(schema_version="1.1.0", id=f"{domain}.fixture.structural-only",
               title="Synthetic structural fixture", domain=domain,
               prerequisites=list(prerequisites), learning_objectives=["Schema-only fixture"],
               assumptions=[], equations=[], references=[], evidence=[],
               validation={"level": "L0", "limitations": ["Not scientific content."]})
    return obj


class FundamentalContractTests(unittest.TestCase):
    def test_biology(self):
        self.assertEqual(validate(fixture("biology", DOMAINS["biology"])), [])

    def test_statistics(self):
        self.assertEqual(validate(fixture("statistics", DOMAINS["statistics"])), [])

    def test_computer_science(self):
        self.assertEqual(validate(fixture("computer-science", DOMAINS["computer-science"])), [])

    def test_astronomy(self):
        self.assertEqual(validate(fixture("astronomy", DOMAINS["astronomy"])), [])

    def test_earth_science(self):
        self.assertEqual(validate(fixture("earth-science", DOMAINS["earth-science"])), [])

    def test_earth_science_rejects_unplanned_dependencies(self):
        for domain in ("biology", "computer-science", "engineering"):
            with self.subTest(domain=domain):
                self.assertTrue(validate(fixture("earth-science", [f"{domain}.fixture.prior"])))

    def test_existing_domains_reject_reverse_earth_science_dependencies(self):
        for domain in ("chemistry", "biology", "statistics", "computer-science", "astronomy"):
            with self.subTest(domain=domain):
                self.assertTrue(validate(fixture(domain, ["earth-science.fixture.prior"])))

    def test_new_domains_invalid_for_v1(self):
        for domain in DOMAINS:
            with self.subTest(domain=domain):
                obj = fixture(domain)
                obj["schema_version"] = "1.0.0"
                self.assertTrue(validate(obj))

    def test_mismatched_ids_for_new_domains(self):
        for domain in DOMAINS:
            with self.subTest(domain=domain):
                obj = fixture(domain)
                obj["id"] = "math.fixture.structural-only"
                self.assertTrue(validate(obj))

    def test_new_domains_reject_self_references(self):
        for domain in DOMAINS:
            with self.subTest(domain=domain):
                obj = fixture(domain)
                obj["prerequisites"] = [obj["id"]]
                self.assertTrue(validate(obj))

    def test_unknown_domain_stays_rejected(self):
        self.assertTrue(validate(fixture("engineering")))

    def test_reverse_chemistry_to_biology_rejected(self):
        self.assertTrue(validate(fixture("chemistry", ["biology.fixture.prior"])))

    def test_cross_domain_dependencies_not_prepared_rejected(self):
        for left, right in [("statistics", "astronomy"), ("computer-science", "biology"),
                            ("astronomy", "chemistry"), ("biology", "statistics")]:
            with self.subTest(left=left, right=right):
                self.assertTrue(validate(fixture(left, [f"{right}.fixture.prior"])))

    def test_foundation_to_new_domain_dependencies_rejected(self):
        for domain in DOMAINS:
            for old in ("mathematics", "physics"):
                with self.subTest(old=old, domain=domain):
                    obj = fixture(old, [f"{domain}.fixture.prior"])
                    if old == "mathematics":
                        obj["id"] = "math.fixture.structural-only"
                    self.assertTrue(validate(obj))

    def test_all_new_domains_reject_extra_fields(self):
        for domain in DOMAINS:
            obj = fixture(domain)
            obj["unexpected"] = True
            self.assertTrue(validate(obj))


if __name__ == "__main__":
    unittest.main()
