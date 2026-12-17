"""Validate versioned scientific concept records; never certify scientific truth."""
import argparse
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
SCHEMA = ROOT / "contracts" / "concept.schema.json"
SCHEMA_V1_1 = ROOT / "contracts" / "concept.schema.v1.1.0.json"
SCHEMA_V1_2 = ROOT / "contracts" / "concept.schema.v1.2.0.json"
MAX_BYTES = 1_048_576
ID = re.compile(r"[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*){2,}")
PREFIX = {"mathematics": "math.", "physics": "physics."}
PREFIX_V1_1 = {**PREFIX, "chemistry": "chemistry.", "biology": "biology.",
               "statistics": "statistics.", "computer-science": "computer-science.",
               "astronomy": "astronomy.", "earth-science": "earth-science."}
# Explicit prerequisite direction: domain availability is not activation.
PREREQUISITE_PREFIXES_V1_1 = {
    "mathematics": ("math.", "physics."),  # preserve the v1.0 validator behavior
    "physics": ("math.", "physics."),
    "chemistry": ("math.", "physics.", "chemistry."),
    "biology": ("math.", "physics.", "chemistry.", "biology."),
    "statistics": ("math.", "statistics."),
    "computer-science": ("math.", "computer-science."),
    "astronomy": ("math.", "physics.", "astronomy."),
    "earth-science": ("math.", "physics.", "chemistry.", "statistics.",
                      "astronomy.", "earth-science."),
}

PREFIX_V1_2 = {**PREFIX_V1_1, **{d: d + "." for d in ["artificial-intelligence","robotics","quantum","engineering","energy","materials-science","neuroscience","aerospace"]}}
PREREQUISITE_PREFIXES_V1_2 = {**PREREQUISITE_PREFIXES_V1_1, **{"artificial-intelligence":["math.","statistics.","computer-science.","artificial-intelligence."],"robotics":["math.","physics.","computer-science.","robotics."],"quantum":["math.","physics.","chemistry.","quantum."],"engineering":["math.","physics.","engineering."],"energy":["math.","physics.","earth-science.","energy."],"materials-science":["math.","physics.","chemistry.","materials-science."],"neuroscience":["math.","biology.","chemistry.","neuroscience."],"aerospace":["math.","physics.","astronomy.","earth-science.","aerospace."]}}


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key: {key}")
        obj[key] = value
    return obj


def _reject_constant(token):
    raise ValueError(f"non-JSON number: {token}")


def load_json(path):
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("JSON file exceeds 1 MiB limit")
    return json.loads(data.decode("utf-8"), object_pairs_hook=_unique,
                      parse_constant=_reject_constant)


def validate(record):
    # Only fixed, shipped schemas may be selected. Legacy records retain
    # their exact original schema and prerequisite-prefix behavior.
    use_v1_1 = isinstance(record, dict) and record.get("schema_version") == "1.1.0"
    use_v1_2 = isinstance(record, dict) and record.get("schema_version") == "1.2.0"
    schema = load_json(SCHEMA_V1_2 if use_v1_2 else SCHEMA_V1_1 if use_v1_1 else SCHEMA)
    prefixes = PREFIX_V1_2 if use_v1_2 else PREFIX_V1_1 if use_v1_1 else PREFIX
    Draft202012Validator.check_schema(schema)
    errors = sorted(Draft202012Validator(schema).iter_errors(record),
                    key=lambda e: (str(list(e.absolute_path)), e.message))
    if errors:
        return [f"{e.json_path}: {e.message}" for e in errors]
    issues = []
    cid = record["id"]
    if not cid.startswith(prefixes[record["domain"]]) or not ID.fullmatch(cid):
        issues.append("id: invalid domain prefix or concept ID")
    # Preserve legacy behavior and explicitly constrain new-domain directions.
    # No cross-domain cycle/target-existence certification is implied.
    prerequisite_prefixes = (PREREQUISITE_PREFIXES_V1_1[record["domain"]]
                             if use_v1_1 else tuple(PREFIX.values()))
    if use_v1_2:
        prerequisite_prefixes = PREREQUISITE_PREFIXES_V1_2[record["domain"]]
    for prerequisite in record["prerequisites"]:
        if not ID.fullmatch(prerequisite) or not prerequisite.startswith(tuple(prerequisite_prefixes)):
            issues.append(f"prerequisites: invalid concept ID {prerequisite!r}")
        elif prerequisite == cid:
            issues.append("prerequisites: self-reference")
    for field in ("title", "license"):
        if not record[field].strip():
            issues.append(f"{field}: blank value")
    for field in ("learning_objectives", "references", "evidence"):
        if any(not item.strip() for item in record[field]):
            issues.append(f"{field}: blank entry")
    return issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args(argv)
    failed = False
    for path in args.files:
        try:
            issues = validate(load_json(path))
        except (OSError, UnicodeError, ValueError, RecursionError) as exc:
            issues = [str(exc)]
        print(f"{path}: {'FAIL' if issues else 'PASS (structure only)'}")
        for issue in issues:
            print(f"  {issue}")
        failed |= bool(issues)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
