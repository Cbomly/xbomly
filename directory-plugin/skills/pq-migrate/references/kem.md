# Key exchange and encryption in application code

This covers code that encrypts data to a public key or agrees on keys itself: RSA-OAEP or RSA PKCS#1 v1.5 encryption, ECIES, ECDH or X25519 key agreement, and JWE with RSA or ECDH-ES. All of these are open to harvest-now-decrypt-later attacks.

## First choice: don't use public-key encryption for data at rest

If the code encrypts stored data to an RSA or EC key, the simplest quantum-safe design is **envelope encryption with symmetric keys**:

- Encrypt the data with a random AES-256-GCM data key.
- Wrap the data key with a symmetric key in a KMS or HSM (AWS KMS, GCP KMS, Azure Key Vault, Vault Transit). AES-256 is not broken by known quantum attacks.
- Store a version or algorithm id with each record, so old records still decrypt after the change (see [agility.md](agility.md)).

Move AES-128 to AES-256 for data that must stay secret for years.

Cloud KMS post-quantum (ML-KEM) features have usage limits. See https://xbomly.com/guides/aws-kms-ml-kem-traps/ before using AWS KMS ML-KEM keys.

## When public-key encryption is needed: hybrid KEM

Use a **hybrid** of X25519 and ML-KEM-768, so the result stays secure as long as either one holds:

1. The recipient publishes an X25519 public key and an ML-KEM-768 encapsulation key.
2. The sender does X25519 with a fresh ephemeral key to get `ss1`. It encapsulates to the ML-KEM key to get `ss2` and a ciphertext `ct2`.
3. The sender derives `key = HKDF-SHA-256(ikm = ss2 || ss1, salt = empty, info = "<app>-hybrid-v1" || ct2 || eph_pub || recipient_pub_x25519 || recipient_pub_mlkem)`. Use it for AES-256-GCM.
4. The sender transmits `eph_pub`, `ct2`, the nonce and the AES-GCM ciphertext, with a version byte.

Prefer a vetted construction over your own. Examples are HPKE with a hybrid KEM, or the X-Wing KEM if the library offers it. Use the steps above only when nothing vetted is available, and tell the user it is a custom construction that should be reviewed.

Go 1.24+ sketch (standard library only):

```go
import (
	"crypto/ecdh"
	"crypto/hkdf"
	"crypto/mlkem"
	"crypto/rand"
	"crypto/sha256"
)

// recipientX: *ecdh.PublicKey (X25519); recipientK: *mlkem.EncapsulationKey768
eph, _ := ecdh.X25519().GenerateKey(rand.Reader)
ss1, err := eph.ECDH(recipientX)
if err != nil { return err }
ss2, ct2 := recipientK.Encapsulate()
info := "myapp-hybrid-v1" + string(ct2) + string(eph.PublicKey().Bytes()) +
	string(recipientX.Bytes()) + string(recipientK.Bytes())
key, err := hkdf.Key(sha256.New, append(ss2, ss1...), nil, info, 32)
// key -> AES-256-GCM
```

Library support:

| Language | ML-KEM |
| --- | --- |
| Go | `crypto/mlkem` (Go 1.24+) |
| Java | `javax.crypto.KEM` with `"ML-KEM"` (JDK 24+, JEP 496), or Bouncy Castle |
| Python | pyca/cryptography 48+ (`cryptography.hazmat.primitives.asymmetric.mlkem`), or liboqs-python |
| C / C++ | OpenSSL 3.5+ (`EVP_PKEY` "ML-KEM-768", and "X25519MLKEM768" hybrid), AWS-LC, BoringSSL, liboqs |
| Rust | RustCrypto `ml-kem`, `aws-lc-rs` |
| .NET | `System.Security.Cryptography.MLKem` (.NET 10+, needs OS support) |
| JavaScript | Node.js crypto when linked to OpenSSL 3.5+, otherwise a maintained npm package such as `@noble/post-quantum` |

Check the version in the project's lockfile before you use an API. If it's too old, the upgrade is part of the change.

## Parameter sets

- **ML-KEM-768** is the default (NIST category 3).
- **ML-KEM-1024** applies when the user needs CNSA 2.0 (US national security systems) or asks for the highest level.
- ML-KEM-512: don't pick it for new work unless the user asks.

## Don't

- Don't use ML-KEM alone where a hybrid is possible.
- Don't reuse an encapsulation for two messages. Encapsulate fresh each time.
- Don't drop the version byte. Without it you can't migrate again.
- Don't leave RSA-PKCS#1 v1.5 encryption in place while you work on this. It is classically weak (padding-oracle attacks), so move it to RSA-OAEP at minimum.
