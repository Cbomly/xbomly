# Signatures: ML-DSA and SLH-DSA

Signatures can't be harvested now and broken later the way encrypted traffic can. A forged signature only matters once a quantum computer exists. So the urgency depends on **how long a signature must stay trusted** and **how long it takes to roll out new keys**.

## Decide per use

| Use | What to do now |
| --- | --- |
| Firmware, bootloader and code signing, device roots of trust | Highest priority: devices in the field live 10+ years and their trust anchors are hard to change. Add a post-quantum signature: ML-DSA-65 or ML-DSA-87, SLH-DSA, or LMS / XMSS where the hardware already supports them. Sign with both the classical and the post-quantum key during the transition, and have the verifier accept the new one. |
| Private CA roots and intermediates you control (internal mTLS, IoT) | Plan new ML-DSA hierarchies. Keep issuing classical certificates until every relying party (clients, HSMs, gateways) can validate ML-DSA. Mark the blockers `TODO(pqc)`. |
| Documents, audit logs, archives that must verify for years | Add an ML-DSA or SLH-DSA signature beside the existing one (dual signing). Store the algorithm id with each signature. |
| Public TLS server certificates | Leave them classical. Public CAs and browsers don't accept post-quantum certificates yet. Do fix RSA under 2048 bits and SHA-1, and check the CA chain (P-256 CA guide: https://xbomly.com/guides/chrome-p256-ca/). |
| JWTs, OAuth, SAML, session tokens | Short-lived, and the standards and identity providers aren't ready. Move the algorithm choice into the agility module and mark `TODO(pqc)`. Don't invent a JWT `alg` value. |
| Git commit or package signing (GPG, SSH, Sigstore) | Ecosystem-dependent. Report it and leave it. |

## Which algorithm

- **ML-DSA-65** (FIPS 204): the default general-purpose choice. Signatures are about 3.3 KB and public keys about 2 KB. Check message and field size limits (database columns, headers, packet sizes, certificate size limits).
- **ML-DSA-87**: when the user needs CNSA 2.0 or the highest level.
- **SLH-DSA** (FIPS 205): hash-based and the most conservative. Signatures are large (about 8 to 50 KB) and slow to make. It suits root keys and firmware with few signatures.
- **LMS / XMSS** (stateful hash-based, NIST SP 800-208): for firmware where the hardware supports them. They are stateful, so a reused one-time key breaks security. Use them only with an HSM or a library that manages state, never from plain application code.
- Use the "pure" ML-DSA mode unless the protocol says otherwise. Use a randomized or hedged signing mode where the library offers it.

## Library support

| Language | ML-DSA | SLH-DSA |
| --- | --- | --- |
| Go | Cloudflare `circl` (`sign/mldsa`); check whether your Go version has a standard-library package | `circl` |
| Java | `java.security.Signature` with `"ML-DSA"` (JDK 24+, JEP 497), Bouncy Castle | Bouncy Castle |
| Python | pyca/cryptography 48+ (`cryptography.hazmat.primitives.asymmetric.mldsa`), liboqs-python | liboqs-python |
| C / C++ | OpenSSL 3.5+, AWS-LC, liboqs | OpenSSL 3.5+, liboqs |
| Rust | RustCrypto `ml-dsa`, `aws-lc-rs` | RustCrypto `slh-dsa` |
| .NET | `System.Security.Cryptography.MLDsa` (.NET 10+, needs OS support) | `SlhDsa` (.NET 10+) |
| JavaScript | `@noble/post-quantum` | `@noble/post-quantum` |

Check versions in the lockfile first. A library upgrade is part of the change.

## Dual signing pattern

```
envelope = { v: 2, payload, sigs: [ {alg: "ecdsa-p256", sig}, {alg: "ml-dsa-65", sig} ] }
```

- The signer adds both signatures.
- During the transition, the verifier requires the classical signature and checks the post-quantum one when present. Later it requires both. In the end it requires only the post-quantum one.
- Bind both signatures to the same payload and the same list of algorithms, so an attacker can't strip one.
