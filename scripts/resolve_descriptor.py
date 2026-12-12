#!/usr/bin/env python3
"""Resolve a catalog descriptor into the reusable build workflow's inputs.

The build workflow (build-plugin.yml in brokoli-plugin-ci-tools) takes the
descriptor's fields as individual inputs rather than a path, so a build first
resolves one descriptor here and passes the result on. `resolve()` is also
imported by detect_plugins.py to resolve several changed descriptors at once.

Interpreted runtimes (python, node, jvm) build a single os/arch "any" payload.
A native runtime compiles one payload per platform (build.platforms) with
build.command; the build workflow packages them into one multi-platform .bkg.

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

    source = data.get("source", {})
    repo = str(source.get("repo", "")).strip()
    m = _REPO_RE.match(repo)
    if not m:
        raise ValueError(f"{path}: cannot parse source.repo into owner/name: {repo!r}")

    build = data.get("build", {}) or {}
    requires = build.get("requires") or data.get("requires") or {}

    # Uniform keys for every runtime so the build matrix entries are the same
    # shape. platforms_json and build_command are only meaningful for native.
    platforms = build.get("platforms") or []
    if runtime == "native" and not platforms:
        raise ValueError(f"{path}: native plugin needs build.platforms")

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
        "build_command": build.get("command", ""),
        "platforms_json": json.dumps(platforms, separators=(",", ":")),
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
