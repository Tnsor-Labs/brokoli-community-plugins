# Package signing

**Status: the key is not set up yet, so packages are published unsigned.** This page
says how signing works once it is, and how to set it up.

Each published `.bkg` is signed with the community [cosign](https://docs.sigstore.dev/)
key, producing a detached `<name>-<version>.bkg.sig` on the GitHub Release. The
public key is `keys/community.pub`, so anyone can verify a download:

```bash
cosign verify-blob \
  --key keys/community.pub \
  --signature example-hello-0.1.0.bkg.sig \
  example-hello-0.1.0.bkg
```

Signing proves a package was built and published by this catalog's pipeline (it
is provenance, not a code review). The private key is never held by an author
and never leaves Infisical; the build fetches it with a scoped, read-only
machine identity, in a job that does not run the plugin's code. Verification and enforcement inside Brokoli are handled by the
commercial edition and are out of scope for this repository.

## How the build gets the key

`build.yml` passes machine-identity credentials to the reusable build workflow,
which fetches the key from Infisical (Universal Auth) and signs:

- GitHub secrets on this repo: `INFISICAL_CLIENT_ID`, `INFISICAL_CLIENT_SECRET`.
- GitHub variable on this repo: `INFISICAL_PROJECT_ID`.
- Infisical, environment `prod`, secret path `/plugin-signing`:
  - `COSIGN_KEY_B64` — the cosign private key, base64-encoded (so the multiline
    PEM survives the env export).
  - `COSIGN_PASSWORD` — the key's password.

If `INFISICAL_CLIENT_ID` is unset, signing is skipped and packages publish
unsigned; the rest of the build is unaffected.

## Provisioning (one time)

1. **Generate the keypair** (offline, on a trusted machine):

   ```bash
   cosign generate-key-pair      # prompts for a password; writes cosign.key + cosign.pub
   ```

2. **Store the private key in Infisical** under environment `prod`, path
   `/plugin-signing`:

   ```bash
   base64 -w0 cosign.key          # value for COSIGN_KEY_B64
   ```

   Add two secrets there: `COSIGN_KEY_B64` (the base64 above) and
   `COSIGN_PASSWORD` (the password chosen in step 1).

3. **Create a machine identity** (Universal Auth) scoped read-only to that
   project / environment / path. Note its Client ID and Client Secret.

4. **Set this repository's GitHub config:**

   ```bash
   gh secret set INFISICAL_CLIENT_ID      --repo Tnsor-Labs/brokoli-community-plugins
   gh secret set INFISICAL_CLIENT_SECRET  --repo Tnsor-Labs/brokoli-community-plugins
   gh variable set INFISICAL_PROJECT_ID   --repo Tnsor-Labs/brokoli-community-plugins --body "<project-id>"
   ```

5. **Publish the public key:** commit `cosign.pub` as `keys/community.pub`.

6. **Re-publish the existing plugins** so they carry signatures: dispatch the
   build for each (Actions → "Build and publish plugins" → Run workflow →
   `plugin: example-hello`, then `example-hello-native`). The packages stay the
   same, and the build adds the missing signatures.

7. **Verify** a Release now has a `.bkg.sig` and that `cosign verify-blob`
   (above) succeeds.

The private key material must never be committed, printed into CI logs, or
placed in a GitHub secret; it lives only in Infisical.
