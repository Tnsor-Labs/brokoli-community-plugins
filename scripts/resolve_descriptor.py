#!/usr/bin/env python3
"""Resolve a catalog descriptor into the reusable build workflow's inputs.

The build workflow (build-plugin.yml in brokoli-plugin-ci-tools) takes the
descriptor's fields as individual inputs rather than a path, so a build first
resolves one descriptor here and passes the result on. `resolve()` is also
imported by detect_plugins.py to resolve several changed descriptors at once.

Interpreted runtimes only (python, node, jvm), built as a single os/arch "any"
payload. Native plugins compile one payload per platform and are aggregated by
a separate step; they are not handled by this resolver.

Usage: resolve_descriptor.py <descriptor.yml>
Writes key=value lines to $GITHUB_OUTPUT (and a delimited block for the
free-text description), or to stdout when $GITHUB_OUTPUT is unset.
"""
import json
import os
import re
import sys

import yaml

_REPO_RE = re.compile(r"^(?:https?://github\.com/)?([^/\s]+/[^/\s]+?)(?:\.git)?/?$")


def resolve(path: str) -> dict:
    """Return the build workflow's inputs for one descriptor as a dict."""
    data = yaml.safe_load(open(path, encoding="utf-8").read())

    runtime = data["runtime"]
    if runtime == "native":
        raise ValueError(
            f"{path}: native plugins need per-platform build inputs; this "
            "resolver handles interpreted runtimes only"
        )

    source = data.get("source", {})
    repo = str(source.get("repo", "")).strip()
    m = _REPO_RE.match(repo)
    if not m:
        raise ValueError(f"{path}: cannot parse source.repo into owner/name: {repo!r}")

    build = data.get("build", {}) or {}
    requires = build.get("requires") or data.get("requires") or {}

    return {
        "name": data["name"],
        "version": str(data["version"]),
        "description": str(data.get("description", "")),
        "runtime": runtime,
        "source_repo": m.group(1),
        "source_commit": str(source["commit"]),
        "source_subdir": source.get("subdir", "."),
        "entrypoint": build["entrypoint"],
        "requires_json": json.dumps(requires, separators=(",", ":")),
    }


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: resolve_descriptor.py <descriptor.yml>")
    try:
        fields = resolve(sys.argv[1])
    except (ValueError, KeyError) as err:
        sys.exit(str(err))

    gh_output = os.environ.get("GITHUB_OUTPUT")
    sink = open(gh_output, "a", encoding="utf-8") if gh_output else sys.stdout
    for key, value in fields.items():
        if key == "description":
            # free text (may contain spaces or punctuation): delimited block.
            sink.write(f"description<<__DESC__\n{value}\n__DESC__\n")
        else:
            sink.write(f"{key}={value}\n")


if __name__ == "__main__":
    main()
