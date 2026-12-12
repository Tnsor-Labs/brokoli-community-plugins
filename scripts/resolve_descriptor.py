#!/usr/bin/env python3
"""Read a catalog descriptor and emit the reusable build workflow's inputs as
GITHUB_OUTPUT lines.

The build workflow (build-plugin.yml in brokoli-plugin-ci-tools) takes the
descriptor's fields as individual inputs rather than a path, so a dispatch
first resolves one descriptor here and passes the result on.

Interpreted runtimes only (python, node, jvm), built as a single os/arch "any"
payload. Native plugins compile one payload per platform and are aggregated by
a separate step; they are not handled by this single-dispatch resolver yet.

Usage: resolve_descriptor.py <path-to-descriptor.yml>
Writes key=value lines to $GITHUB_OUTPUT (and a delimited block for the
free-text description).
"""
import json
import os
import re
import sys

import yaml

_REPO_RE = re.compile(r"^(?:https?://github\.com/)?([^/\s]+/[^/\s]+?)(?:\.git)?/?$")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: resolve_descriptor.py <descriptor.yml>")
    path = sys.argv[1]
    data = yaml.safe_load(open(path, encoding="utf-8").read())

    runtime = data["runtime"]
    if runtime == "native":
        sys.exit(
            "native plugins need per-platform build inputs; this single "
            "dispatch resolves interpreted runtimes only"
        )

    source = data.get("source", {})
    repo = str(source.get("repo", "")).strip()
    m = _REPO_RE.match(repo)
    if not m:
        sys.exit(f"cannot parse source.repo into owner/name: {repo!r}")

    build = data.get("build", {}) or {}
    requires = build.get("requires") or data.get("requires") or {}

    outputs = {
        "name": data["name"],
        "version": str(data["version"]),
        "runtime": runtime,
        "source_repo": m.group(1),
        "source_commit": str(source["commit"]),
        "source_subdir": source.get("subdir", "."),
        "entrypoint": build["entrypoint"],
        "requires_json": json.dumps(requires, separators=(",", ":")),
    }

    gh_output = os.environ.get("GITHUB_OUTPUT")
    sink = open(gh_output, "a", encoding="utf-8") if gh_output else sys.stdout
    for key, value in outputs.items():
        sink.write(f"{key}={value}\n")
    # description is free text (may contain spaces or punctuation): use a
    # delimited block so the whole line is taken verbatim.
    description = str(data.get("description", ""))
    sink.write(f"description<<__DESC__\n{description}\n__DESC__\n")


if __name__ == "__main__":
    main()
