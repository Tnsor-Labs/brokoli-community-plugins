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
plugins/example-hello/          a template descriptor to copy
```

## Submitting a plugin

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: copy `plugins/example-hello/descriptor.yml`
to `plugins/<your-name>/descriptor.yml`, pin your repository and commit, and open a pull
request. CI validates the descriptor against the schema.

## Status

Early. The descriptor format (this repository) is the first piece; the build CI and the
`--from community` installer are tracked in the Brokoli repository.
