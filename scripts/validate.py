#!/usr/bin/env python3
"""Validate every plugins/*/descriptor.yml against schema/descriptor.schema.json.

Also checks that each descriptor's name matches its directory. Exits non-zero on
the first problem, naming the file and what failed.
"""
import json
import pathlib
import sys

try:
    import yaml
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit("install dependencies first: pip install pyyaml jsonschema")

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema" / "descriptor.schema.json").read_text())
VALIDATOR = Draft202012Validator(SCHEMA)


def main() -> int:
    descriptors = sorted((ROOT / "plugins").glob("*/descriptor.yml"))
    if not descriptors:
        print("no descriptors found under plugins/")
        return 0
    failed = 0
    for path in descriptors:
        rel = path.relative_to(ROOT)
        data = yaml.safe_load(path.read_text())
        commit = data.get("source", {}).get("commit") if isinstance(data, dict) else None
        if commit is not None and not isinstance(commit, str):
            print(f"FAIL {rel}: source.commit must be quoted so YAML keeps it a string (got {type(commit).__name__})")
            failed += 1
        errors = sorted(VALIDATOR.iter_errors(data), key=lambda e: e.path)
        for e in errors:
            loc = "/".join(str(p) for p in e.path) or "(root)"
            print(f"FAIL {rel}: {loc}: {e.message}")
            failed += 1
        if isinstance(data, dict) and data.get("name") != path.parent.name:
            print(f"FAIL {rel}: name {data.get('name')!r} must match directory {path.parent.name!r}")
            failed += 1
        if not errors:
            print(f"ok   {rel}")
    if failed:
        print(f"\n{failed} problem(s)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
