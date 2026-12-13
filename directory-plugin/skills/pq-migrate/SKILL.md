---
name: pq-migrate
description: Migrate a codebase to post-quantum cryptography and prove it worked. Use when the user asks to make code, TLS, SSH, certificates or keys quantum-safe, to move to ML-KEM, ML-DSA or SLH-DSA, to check harvest-now-decrypt-later risk, or to check a crypto change another agent made. Sets scope and compatibility first, scans with the Xbomly app before and after, changes code with hybrid post-quantum defaults, and verifies with a scan comparison.
license: MIT
---

# Post-quantum migration with Xbomly

You change the code. Xbomly checks the work. Xbomly is a free post-quantum security app that the user runs on their own computer. It reads code, configuration, certificates, keys and dependencies, lists every place cryptography is used, and says which places are broken today and which a quantum computer would break. It can also compare two scans, and check the TLS servers the user names. It never uploads source code.

Follow steps 0 to 6 in order. Tell the user in a line or two what each step is doing. If the user asked you not to ask questions, take the default stated in each step and record it as an assumption in the report.

## What you deliver

Every run ends with the same outputs, whatever happened:

- Changes to code and configuration in the working tree, not committed, only for places in scope.
- A short comment starting with TODO(pqc) on each in-scope line that stays classical, naming the blocker.
- A report named PQC_MIGRATION.md at the repository root, in the shape given in step 6.
- The Xbomly scans from before and after the change, and their comparison, kept outside the scanned folder.
- A short final reply to the user, in the shape given in step 6.

The run has one of three results:

- **Done**: every in-scope place was changed or marked. The comparison shows nothing new that is broken or quantum-vulnerable, the tests pass, and every change was checked by a test, a scan or a configuration check. Classical fallbacks that were kept on purpose don't stop a run from being Done.
- **Partial**: some places were changed, but at least one was left for a stated reason (for example a library upgrade the user must approve), or a change could not be checked here (for example web server configuration with no web server to test it).
- **Blocked**: nothing was changed, for example because Xbomly isn't available, the tests fail before any change, or the compatibility answers rule out every change.

Don't commit, push, deploy or rotate keys. Leave that to the user.

## 0. Check that Xbomly is available

Check that the Xbomly command line is available and is version 1.2.0 or newer, which is needed to compare scans. If it isn't, stop and ask the user to set it up themselves. Don't fetch or set it up yourself. Without it, the result is Blocked.

Pick one folder for the scan evidence, outside the folder you scan, so a scan never reads an earlier scan's output and the evidence never ends up in the user's commits. A folder named after the repository and the date, under a hidden Xbomly folder in the user's home folder, works well. Choose the path once and reuse it exactly. In the report, write it with the home folder shortened to a tilde, so no user name ends up in a committed file.

## 1. Scope and compatibility

Settle these before you scan or change anything. Ask the user, or use the default and record it as an assumption.

Scope:

- Which folders, services or files are in scope? Default: the whole repository except vendored, generated and test-fixture code.
- Which kinds of crypto? (TLS, SSH, key exchange in application code, data at rest, signatures, certificates.) Default: all of them.
- How long must the protected data stay secret? Default: ten years or more.
- Which regulations or buyer requirements apply? Default: none named, so the baseline rules only.
- Which live servers may be checked? Default: none.

Out-of-scope places are never changed. The report lists them as out of scope.

Compatibility:

- Which peers must keep working? (Browsers, mobile apps, partner systems, devices, hardware security modules, older clients.) Default: all existing peers, so keep every classical fallback already configured.
- Which runtime and library versions are deployed? Default: read them from the lockfiles, container files and build files in the repository. If a change needs an upgrade, treat the upgrade as a separate change the user must approve.
- Must it stay FIPS-validated? Default: unknown, so prefer the FIPS 203, 204 and 205 algorithms and flag any library swap that leaves a validated module.
- Can stored data or signatures be re-encrypted or re-signed? Default: no, so new writes use the new algorithm and old data stays readable.
- Are there size limits? (Packet sizes, headers, database columns, certificate sizes.) Default: unknown, so flag every ML-DSA or SLH-DSA change, because those signatures are kilobytes long.

How to apply the answers:

- A post-quantum change that would break a named peer, or needs a newer version than the user runs, is not made. Mark the place and list it in the report.
- Broken crypto is removed anyway (TLS 1.0 and 1.1, MD5 or SHA-1 used for security, DES, RC4 and similar), unless the user named a peer that still needs it. List each removal under next steps as something to confirm with old clients.
- If a version can't be found anywhere in the repository, make the change, mark it as not validated in the report, say how the user can check the version and the configuration, and the result is Partial.

## 2. Baseline

Scan exactly the in-scope paths with Xbomly, with the regulation rule packs from step 1, saving the result in a "before" folder inside the evidence folder. If the scope covers several folders, scan their common parent and exclude the rest. Use the same paths, packs and exclusions again in step 5.

Run the project's tests now too. If they already fail, say so in the report and don't count those failures against your changes.

Read the findings. Each one has a file, a line, an algorithm and its use, and a status: broken today, quantum-vulnerable, or fine. Xbomly also marks places that aren't real uses, such as tests and documentation, names in a list, a root certificate's self-signature, HMAC, and configuration lines that don't take effect. Leave those alone. When Xbomly judges a weak hash to be only a checksum, cache key or identifier, read the code: if it protects against an attacker (tamper checks, signatures, passwords, tokens), treat it as broken and change it, otherwise leave it. Record that decision in the report.

## 3. Prioritize

Rank the in-scope work in this order, and show the user the ranked list before changing anything:

1. **Broken now**: MD5 or SHA-1 used for security, DES, triple DES, RC4, TLS 1.0 and 1.1, RSA under 2048 bits, ECB mode.
2. **Key exchange and encryption of long-lived data** (harvest now, decrypt later): TLS and SSH key exchange, ECDH, X25519, RSA encryption or key transport, and key wrapping of stored data.
3. **Long-lived signatures**: firmware and code signing, root and intermediate CA keys, and document or audit-log signatures that must verify for years.
4. **Short-lived signatures**: TLS server certificates, web tokens and session tokens. Make them easy to swap and mark them, but don't replace them while the ecosystem isn't ready.
5. **Symmetric ciphers and hashes**: AES-128 on long-lived data moves to AES-256. SHA-256 and stronger, and HMAC with SHA-256, are fine.

If the data only needs to stay secret for days or months, group 2 drops below group 3.

## 4. Migrate

Before the first change, put the cryptography behind one small module per purpose (key exchange, encryption, signing), with the algorithm chosen in one place, so the next change is a one-line edit. Store an algorithm identifier next to every ciphertext and signature, so old data stays readable after the default changes.

Rules for every change:

- Stay in scope and inside the compatibility answers.
- **Hybrid for key exchange.** Use X25519MLKEM768 (classical X25519 plus ML-KEM-768), or the parameter set a named regulation requires. Never ship ML-KEM alone on a network protocol unless the user asks for it.
- **TLS**: put X25519MLKEM768 first in the server's and client's key exchange group list and keep the groups already listed after it. It needs a TLS library with ML-KEM support, such as OpenSSL 3.5 or newer, BoringSSL, AWS-LC, recent Go or a recent JDK. Older libraries need an upgrade, which the user approves.
- **SSH**: OpenSSH 9.9 and newer offer the hybrid mlkem768x25519 key exchange, and OpenSSH 10 uses it by default. Put it first and keep the existing exchanges after it.
- **Application key exchange and encryption**: combine X25519 and ML-KEM-768 shared secrets with a key derivation function, then encrypt with AES-256-GCM. For stored data, wrap the data key this way and keep the identifier of the scheme with the data.
- **Signatures**: ML-DSA for general long-lived signatures, SLH-DSA where a conservative hash-based scheme is wanted, such as firmware roots. Check every size limit first.
- **Use a vetted library.** Use what the platform or a maintained library provides. Never write ML-KEM, ML-DSA or SLH-DSA yourself.
- **Use the NIST names**: ML-KEM (FIPS 203), ML-DSA (FIPS 204), SLH-DSA (FIPS 205). Avoid the draft names Kyber, Dilithium and SPHINCS+ in new code. Pre-standard Kyber doesn't interoperate with ML-KEM.
- **One change at a time.** Run the tests after each change, and fix or revert a change that breaks one. Where no test covers the value you changed, add a small test that checks the new value, and for key exchange groups, that the hybrid group comes first. For configuration you can't check here, record that it wasn't validated and how the user can validate it.
- **Mark what stays classical** with one TODO(pqc) comment per in-scope line, worded with the condition for removing it, for example: classical fallback for clients without ML-KEM; remove when the partner system supports X25519MLKEM768.
- **Never print, log, copy or commit private keys.** If a private key is committed, tell the user it must be rotated, because it stays in the version history.
- Leave vendored code, generated code, lockfiles and test fixtures alone unless they are in scope.

## 5. Verify

Scan the same paths with the same packs and exclusions as step 2 into an "after" folder, then use Xbomly to compare the before and after scans, failing on anything new that is broken or quantum-vulnerable. Read the comparison:

- **Removed**: the places you meant to change.
- **Added**: only quantum-safe items, such as the hybrid group or ML-DSA. Undo or justify anything else. Test lines that check the new group also appear here.
- **Moved**: the same crypto in another file, for example inside the new crypto module. Check each one was on purpose.
- **Still at risk**: unchanged classical places. Each must be out of scope or carry a TODO(pqc) comment. Kept fallbacks stay here.

Then run the full test suite. For the live servers the user allowed in step 1, use Xbomly's TLS check after deploy to confirm the hybrid group is negotiated, and review the TLS versions and certificate chain. Report certificates that chain to a P-256 CA or expire within the coming 100-day validity rules. Don't call something quantum-safe while Xbomly still lists it as quantum-vulnerable.

## 6. Report and reply

Write PQC_MIGRATION.md at the repository root with these sections, in this order, writing "None." in any empty section:

1. **Result**: Done, Partial or Blocked, one sentence why, the date, the Xbomly version and the evidence folder.
2. **Scope and compatibility**: each answer from step 1, marked as answered by the user or assumed.
3. **Decisions and assumptions**: judgement calls, such as weak hashes kept or changed and versions assumed.
4. **Summary**: the before and after counts from the comparison.
5. **Changes**: a table with priority, file and line, before, after, why, and what validated it.
6. **Still classical (in scope)**: a table with file and line, algorithm, blocker and marker.
7. **Out of scope**: what was left alone on purpose.
8. **Keys and certificates to rotate**.
9. **Live checks**: a table with server, key exchange, TLS versions, certificate chain and result.
10. **Next steps for the user**: upgrades to approve, checks to run, peers to confirm, deploy steps, rotations.
11. **How to re-check**: how to repeat the after scan and the comparison against the saved before scan, and how to rebuild the before scan from the pre-change commit in a separate checkout.

Then offer to add a short rule to the project's agent instructions: new key exchange uses hybrid X25519MLKEM768, new long-lived signatures use ML-DSA or SLH-DSA through the crypto module, and every crypto change is checked with an Xbomly before-and-after comparison. Add it only if the user agrees.

End with a reply in this shape, and nothing more:

1. The result and one sentence why.
2. Broken and quantum-vulnerable counts before and after.
3. What the user must do next, as a short list.
4. The report's path, relative to the repository root.
