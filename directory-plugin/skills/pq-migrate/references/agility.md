# Crypto agility: make the next change a config change

Algorithms will change again, for example from hybrid to pure post-quantum, or after a broken parameter set. Code that calls crypto libraries in 40 places needs 40 edits. Code that goes through one module needs one.

`xbomly agility "$EVIDENCE/before/findings.json" -o "$EVIDENCE/before"` counts, per algorithm, the places written into code versus those set in configuration. Use it before and after this work.

## Pattern

1. **One module per codebase**, for example `crypto/` or `security/crypto.py`. It exposes operations by **purpose**, not by algorithm:
   - `seal(plaintext, aad) / open(ciphertext, aad)`: symmetric encryption
   - `wrap_to(recipient, key) / unwrap(blob)`: public-key key transport (hybrid KEM)
   - `sign(payload) / verify(payload, envelope)`
   - `hash(data)`, `mac(key, data)`, `password_hash(pw)`
2. **Algorithms come from config**, with safe defaults in code, for example `crypto.kem = "x25519-mlkem768"` and `crypto.sig = ["ecdsa-p256", "ml-dsa-65"]`.
3. **Every output carries its algorithm id and version.** That covers ciphertexts, wrapped keys, signatures and password hashes. Readers dispatch on the id, so old data still opens after the default changes.
4. **Read old, write new.** New writes use the current default. Old records are re-encrypted or re-signed on access or by a background job.
5. **Keys carry metadata** (algorithm, created, rotate-by) and live in a KMS, HSM or secret store, never in the repo.
6. **One test per algorithm id**, including at least one old id, so a refactor can't drop the ability to read old data.

## How far to go

In a small codebase, one function per purpose (for example a `tlsConfig()` that every server uses) is enough. Don't rewrite a large codebase into this pattern in one change. Route the places you migrate through the module, plus any places in the same files. List the rest in PQC_MIGRATION.md as follow-up work, with the count from `xbomly agility`.
