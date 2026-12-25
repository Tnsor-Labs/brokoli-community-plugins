# Contributing a plugin

## Before you start

- Your plugin must speak the Brokoli plugin protocol (subprocess + JSONL; core ADR-002,
  ADR-003). A plugin that answers `spec` with its node types and config schema is enough
  to be built and installed.
- Your source must be public and stay available at the commit you pin.

## Submit

1. Fork this repository.
2. Copy `plugins/example-hello/descriptor.yml` to `plugins/<name>/descriptor.yml`, where
   `<name>` is your plugin's canonical id (lowercase, digits and hyphens).
3. Fill it in. Pin `source.repo` and a full 40-character `source.commit` (quote the
   commit): a floating ref is refused, so that what review sees is exactly what gets
   built.
4. For a `native` (compiled) plugin, list the `build.platforms` you support. For
   `python`, `node`, or `jvm`, the runtime class is enough.
5. Open a pull request. CI validates your descriptor against the schema.

## What review checks

- The descriptor validates against the schema.
- The source is available at the pinned commit, with a license.
- The name is free and well-formed.
- Review does not audit your code line by line. Signing and the trust an operator places
  in community plugins are layered on top, outside this repository.

## What the build produces

From your pinned source, the build packages a `.bkg` (per-platform or per-runtime
payloads with their hashes) and records its tree hash. Authors never upload binaries and
never hold a signing key.

Your source is built twice, and both packages must be the same, byte for byte. Leave out what
changes between builds: the time, random names, the folder it is built in. Go builds with
`-trimpath`, and `SOURCE_DATE_EPOCH` is the time of your commit. You can run the same build on
your machine, see
[brokoli-plugin-ci-tools](https://github.com/Tnsor-Labs/brokoli-plugin-ci-tools#build-one-locally).

A shell script is a `native` plugin too: its `build.command` is, for example,
`cp plugin.sh "$PAYLOAD_DIR/"`, and it lists the platforms it runs on.

## Updating a plugin

Open a new pull request that bumps `version` and moves `source.commit` to the new commit.
The version has to be the one that your plugin's `spec` reports.
A published version never changes, and a build of it that comes out different is refused.
