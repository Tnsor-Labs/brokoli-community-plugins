#!/usr/bin/env python3
"""Decide which plugins to build and resolve each to the build workflow's
inputs, emitting a JSON matrix for the build job to fan out over.

- workflow_dispatch: build the one plugin named in the DISPATCH_PLUGIN input.
- push: build every plugin whose plugins/<name>/descriptor.yml changed between
  the pushed range (BEFORE..SHA).

Writes to $GITHUB_OUTPUT:
  matrix=<json array of per-plugin input objects>
  count=<number of plugins>

Each object carries the resolve_descriptor fields plus brokoli_version.
"""
import json
import os
import pathlib
import subprocess
import sys

import resolve_descriptor

# The brokoli release that provides `plugins package`/`spec`. Bump when the
# catalog standardizes on a newer release.
DEFAULT_BROKOLI_VERSION = "v0.28.0"


def _git_diff_names(rng: str) -> list[str]:
    out = subprocess.check_output(["git", "diff", "--name-only", rng], text=True)
    return out.splitlines()


def changed_plugins(before: str, sha: str) -> list[str]:
    """Plugin directory names whose descriptor changed in the pushed range."""
    # A first push or a new branch reports an all-zero "before"; fall back to
    # the single pushed commit.
    if not before or set(before) == {"0"}:
        rng = f"{sha}~1..{sha}"
    else:
        rng = f"{before}..{sha}"
    try:
        names_changed = _git_diff_names(rng)
    except subprocess.CalledProcessError:
        names_changed = _git_diff_names(f"{sha}~1..{sha}")

    plugins = []
    for line in names_changed:
        parts = pathlib.PurePosixPath(line).parts
        if len(parts) >= 3 and parts[0] == "plugins" and parts[-1] == "descriptor.yml":
            plugins.append(parts[1])
    return sorted(set(plugins))


def main() -> None:
    event = os.environ.get("EVENT_NAME", "")
    brokoli = os.environ.get("DISPATCH_BROKOLI") or DEFAULT_BROKOLI_VERSION

    if event == "workflow_dispatch":
        names = [os.environ["DISPATCH_PLUGIN"]]
    else:
        names = changed_plugins(os.environ.get("BEFORE", ""), os.environ.get("SHA", ""))

    entries = []
    for name in names:
        path = f"plugins/{name}/descriptor.yml"
        if not os.path.exists(path):
            print(f"skip {name}: no {path} (removed?)", file=sys.stderr)
            continue
        fields = resolve_descriptor.resolve(path)
        fields["brokoli_version"] = brokoli
        entries.append(fields)

    gh_output = os.environ.get("GITHUB_OUTPUT")
    sink = open(gh_output, "a", encoding="utf-8") if gh_output else sys.stdout
    sink.write(f"matrix={json.dumps(entries)}\n")
    sink.write(f"count={len(entries)}\n")
    print(f"resolved {len(entries)} plugin(s): {[e['name'] for e in entries]}")


if __name__ == "__main__":
    main()
