"""Validate V1 scientific concept records; never certify scientific truth."""
import argparse
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
SCHEMA = ROOT / "contracts" / "concept.schema.json"
MAX_BYTES = 1_048_576
ID = re.compile(r"[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*){2,}")
PREFIX = {"mathematics": "math.", "physics": "physics."}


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
    schema = load_json(SCHEMA)
    Draft202012Validator.check_schema(schema)
    errors = sorted(Draft202012Validator(schema).iter_errors(record),
                    key=lambda e: (str(list(e.absolute_path)), e.message))
    if errors:
        return [f"{e.json_path}: {e.message}" for e in errors]
    issues = []
    cid = record["id"]
    if not cid.startswith(PREFIX[record["domain"]]) or not ID.fullmatch(cid):
        issues.append("id: invalid domain prefix or concept ID")
    for prerequisite in record["prerequisites"]:
        if not ID.fullmatch(prerequisite) or not prerequisite.startswith(tuple(PREFIX.values())):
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
