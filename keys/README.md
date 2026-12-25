# Signing keys

The key is not set up yet, see [../docs/signing.md](../docs/signing.md). Once it is,
`community.pub` is the public half of the community cosign key used to sign
every published package. It will be committed here so anyone can verify a download
and so the Brokoli runtime can bundle it for verification.

Verify a package:

```bash
cosign verify-blob \
  --key community.pub \
  --signature example-hello-0.1.0.bkg.sig \
  example-hello-0.1.0.bkg
```

The private half lives only in Infisical and is never committed. See
[../docs/signing.md](../docs/signing.md) for how signing is wired and
provisioned.
