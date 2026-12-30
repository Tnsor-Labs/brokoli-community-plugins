# brokoli-community-plugins

The community catalog for [Brokoli](https://github.com/Tnsor-Labs/brokoli) plugins.

Brokoli plugins are source, sink, and task node types that extend the runtime. The
runtime already knows how to run them: a plugin is a subprocess that speaks a small
JSONL protocol (`spec`, `check`, `discover`, `read`, `write`) in any language (core
ADR-002, ADR-003), packaged as a tree-hash and spec-verified `.bkg` archive (core
ADR-016). This repository is the missing piece: a place to publish a plugin so others
can install it by name.

## How it works

The model follows DuckDB's community-extensions: an author does not upload a binary.
They submit a small **descriptor** that pins their source repository at a specific
commit. The project builds the plugin from that pinned source, in a reusable and pinned
CI (see [`brokoli-plugin-ci-tools`](https://github.com/Tnsor-Labs/brokoli-plugin-ci-tools)),
and distributes the result. Installing is then:

```
brokoli plugins install <name> --from community
```

Review covers the descriptor and that the source is available at the pinned commit; it
is not a line-by-line audit of the plugin. On install, the runtime verifies the package
tree hash and that the plugin's `spec` agrees with its manifest before anything is
registered.

## Layout

```
plugins/<name>/descriptor.yml   one descriptor per plugin, added by pull request
schema/descriptor.schema.json   the descriptor schema (JSON Schema 2020-12)
scripts/validate.py             validates every descriptor against the schema
scripts/resolve_descriptor.py   maps a descriptor to the build workflow's inputs
.github/workflows/build.yml     builds one descriptor and publishes it
index.json                      the published catalog index the installer reads
plugins/example-hello/          the reference plugin, and a descriptor to copy
```

## How a build publishes

When a pull request merges to `main` changing a `plugins/<name>/descriptor.yml`,
`.github/workflows/build.yml` resolves the changed descriptor(s) and calls the reusable
build workflow in [`brokoli-plugin-ci-tools`](https://github.com/Tnsor-Labs/brokoli-plugin-ci-tools)
for each. (It can also be dispatched manually for one plugin to re-publish.) That
workflow checks out the pinned source, builds the `.bkg` with a pinned `brokoli`
release, publishes it to a GitHub Release (`<name>-<version>`), and commits the updated
`index.json` here. The plugin's code runs in a job that cannot write to this repository
and does not see the signing key. The installer reads `index.json`, verifies the download against the
digest it records, re-checks the package tree hash, and runs the plugin's `spec` before
registering anything. Packages are unsigned until the community signing key is
provisioned; integrity rests on the digest, tree hash, and spec check.

## Submitting a plugin

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: copy `plugins/example-hello/descriptor.yml`
to `plugins/<your-name>/descriptor.yml`, pin your repository and commit, and open a pull
request. CI validates the descriptor against the schema.

## Status

Live. The descriptor format, build-on-merge, and the `--from community` installer
(Brokoli v0.29.0 and later) are in place. `example-hello` is the first published plugin, `flink` runs jobs on Apache Flink, and `spark` runs them on Apache Spark.
Interpreted (python, node, jvm) and native (compiled, multi-platform) plugins
are both supported; `example-hello-native` is the native reference. Packages are
not signed yet: the build can sign, and the key is still to be set up. See
[docs/signing.md](docs/signing.md).
