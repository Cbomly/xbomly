---
name: pq-migrate
description: Migrate a codebase to post-quantum cryptography and prove it worked. Use when the user asks to make code, TLS, SSH, certificates or keys quantum-safe, to move to ML-KEM, ML-DSA or SLH-DSA, to check harvest-now-decrypt-later risk, to fix a finding from Xbomly or xbomly.com/tls, or to check a crypto change another agent made. Sets scope and compatibility first, scans with the Xbomly app before and after, changes code with hybrid post-quantum defaults, and verifies with a scan diff and live TLS checks.
license: MIT
---

# Post-quantum migration with Xbomly

You change the code. Xbomly checks the work. Xbomly is a free post-quantum security app that runs on the user's computer. It reads code, configs, certificates, keys and dependencies, and it can check live TLS servers. Scans never upload source code. `tls` and `probe` connect only to the hosts the user names.

Follow steps 0 to 6 in order. While you work, tell the user in a line or two what each step is doing. Nothing in this skill should be hidden from the user.

If the user asked you not to ask questions, don't stop for confirmations. Take the default stated in each step and record it as an assumption in the report.

## What you deliver

Every run ends with exactly these outputs, whatever happened:

| Output | Where | When |
| --- | --- | --- |
| Code and config changes | In the working tree, not committed | Only for places in scope (step 1) |
| `TODO(pqc): <blocker>` comments | On each in-scope line that stays classical | When something stays classical |
| `PQC_MIGRATION.md` | Repository root, following the template in step 6 | Always, also when the result is partial or blocked |
| Evidence: `before/`, `after/`, `diff.md`, `diff.json` | The evidence folder (step 0), outside the scanned folder | Always |
| Final reply to the user | Chat | Always, in the format in step 6 |

The run has one of three results, and the report and reply state which:

- **Done**: every in-scope place was changed or is marked `TODO(pqc)`. The diff adds nothing broken or quantum-vulnerable, the tests pass, and every change was validated by a test, a scan or a config check. Kept classical fallbacks don't stop a run from being Done: the quantum-vulnerable count may not fall.
- **Partial**: some in-scope places were changed, but at least one of these is true: a place was left for a reason the report gives (for example a library upgrade the user must approve), or a change could not be validated here (for example nginx config with no nginx to run `nginx -t`).
- **Blocked**: nothing was changed. The report says why, for example Xbomly isn't available, the tests fail before any change, or the compatibility answers rule out every change.

Don't commit, push, deploy or rotate keys. Leave that to the user.

## 0. Get Xbomly and set up the evidence folder

Use the `xbomly` MCP tools (`scan`, `findings`, `diff`, `tls_check`, `rules`) if they are available. Otherwise use the command line:

```bash
xbomly --version || uvx xbomly --version || pipx run xbomly --version
```

If none works, ask the user to run `pipx install xbomly` (or `pip install xbomly`). You need version 1.2.0 or later for `diff` and `mcp`. If you can't get it, the result is **Blocked**.

Keep the evidence **outside the folder you scan**, so a scan never reads an earlier scan's output, and the evidence never ends up in the user's commits:

```bash
EVIDENCE="${XBOMLY_EVIDENCE:-$HOME/.xbomly/evidence/$(basename "$PWD")-$(date +%Y%m%d-%H%M)}"
mkdir -p "$EVIDENCE" && echo "$EVIDENCE"
```

Compute the path **once**, note the printed path, and use that literal path in every later command. Your shell may not keep `$EVIDENCE` between calls, and the timestamp would change. On Windows PowerShell, use `$env:USERPROFILE\.xbomly\evidence\<repo>-<date>`.

Only if your sandbox can't write outside the repository: use `.xbomly/` inside it instead (scans always skip `.xbomly/` and `xbomly-out/`), add `.xbomly/` to `.gitignore`, and say so in the report.

In the report, write the evidence path with `~` in place of the home folder, so no user name ends up in a committed file.

## 1. Scope and compatibility

Settle these before you scan or change anything. Ask the user. If you may not ask, use the default and record it as an assumption.

**Scope**

| Question | Default if not answered |
| --- | --- |
| Which folders, services or files are in scope? | The whole repository except vendored, generated and test-fixture code |
| Which kinds of crypto? (TLS, SSH, key exchange in app code, data at rest, signatures, certificates) | All of them |
| How long must the protected data stay secret? | 10 years or more (treat it as long-lived) |
| Which regulations or buyer requirements apply? (CNSA 2.0, PCI DSS, EU, India and so on) | None named: the baseline rules only |
| Which live hosts may be checked? | None |

Out-of-scope places are never changed. They are listed in the report as out of scope, not as still classical.

**Compatibility**

| Question | Default if not answered |
| --- | --- |
| Which peers must keep working? (browsers, mobile apps, partner APIs, IoT devices, HSMs, older clients) | All existing peers: keep every classical fallback the config already has |
| Which runtime and library versions are deployed? (OpenSSL, Go, JDK, Node.js, Python, OS images) | Read them from the lockfiles, Dockerfiles, CI config and `go.mod` / `pom.xml` / `package.json`. If a change needs an upgrade, count the upgrade as a separate change the user must approve |
| Must it stay FIPS-validated? | Unknown: prefer FIPS 203, 204 and 205 algorithms, and flag any library swap that leaves a validated module |
| Can stored data or signatures be re-encrypted or re-signed? | No: new writes use the new algorithm, and old data stays readable (see [agility.md](references/agility.md)) |
| Are there size limits? (packet MTU, header size, database columns, certificate size) | Unknown: flag every ML-DSA or SLH-DSA change, because signatures are kilobytes |

How to apply the answers:

- A post-quantum change that would break a named peer, or needs a newer version than the user runs, is **not made**. Mark the place `TODO(pqc): <blocker>` and list it in the report.
- **Broken crypto is removed anyway** (TLS 1.0 and 1.1, MD5 or SHA-1 for security, DES, RC4 and so on), unless the user named a peer that still needs it. "All existing peers" does not keep broken crypto alive. List each removal under Next steps as something to confirm with old clients.
- **Version unknown** (not in any file in the repo): make the change, mark it "not validated" in the report, give the command that checks the version and the config (for nginx: `nginx -V`, then `nginx -t`), and the result is Partial.

## 2. Baseline

Scan exactly the in-scope paths, with the rule packs from step 1. Use one `-o` per scan:

```bash
xbomly scan <in-scope path> -o "$EVIDENCE/before" --no-sbom [-r pci-dss,us-cnsa2,...]
```

When the scope covers several folders, scan their common parent and exclude the rest with `--exclude`. Use the same path, packs and excludes for the after-scan in step 5.

Run the project's tests now too. If they already fail, say so in the report, and don't count those failures against your changes.

Read the findings. With the MCP server, call `findings` with `out` set to the evidence folder and `status: "at-risk"`: each row has a file, line, algorithm (`name`), use and `status` (`broken`, `quantum-vulnerable` or `other`). On the command line, read `$EVIDENCE/before/findings.json`. A finding is **broken** when `classical` is `"broken"`, **quantum-vulnerable** when `quantum` is `"vulnerable"`, and otherwise fine. `summary.md` is the readable version.

Some findings carry `extra.context`. They aren't counted as uses, but check them:

- `test`, `listed`, `root`, `hmac`, `overridden`: a test or doc, a name in a list, a root's self-signature, HMAC, or a config line that doesn't take effect. Leave them.
- `not-security`: Xbomly judged a weak hash to be a checksum, cache key or ID. Read the code. If it guards integrity against an attacker (tamper checks, signatures, passwords, tokens), treat it as broken and change it. Otherwise leave it, with no marker. Either way, record the decision under "Decisions and assumptions" in the report.

## 3. Prioritize

Rank the in-scope work in this order. Show the user the ranked list before you change anything:

1. **Broken now** (status `broken`): MD5 or SHA-1 for security, DES, 3DES, RC4, TLS 1.0 and 1.1, RSA under 2048 bits, ECB mode. These are classical failures and come first.
2. **Key exchange and encryption of long-lived data** (harvest now, decrypt later): TLS and SSH key exchange, ECDH, X25519, RSA encryption or key transport, and key wrapping of stored data. An attacker can record this traffic today and decrypt it once a quantum computer exists.
3. **Long-lived signatures**: firmware and code signing, root and intermediate CA keys, and document or audit-log signatures that must verify for years.
4. **Short-lived signatures**: TLS server certificates, JWTs, session tokens. These matter only once a quantum computer exists, and the ecosystem (public CAs, browsers, identity providers) isn't ready for most of them. Make them swappable and mark them, but don't replace them.
5. **Symmetric and hashes**: AES-128 on long-lived data moves to AES-256. SHA-256 and stronger hashes, and HMAC-SHA-256, are fine.

If the data lifetime from step 1 is short (days or months), items in group 2 drop below group 3.

## 4. Migrate

Read [references/agility.md](references/agility.md) once before the first change. In a small repo, one function per purpose is enough. Read the playbook for each kind of change before you make it:

| Change | Playbook |
| --- | --- |
| TLS servers and clients (nginx, Apache, HAProxy, Go, Java, Node.js, Python, .NET, load balancers) | [references/tls.md](references/tls.md) |
| Key exchange and encryption in application code (hybrid KEM, envelope encryption, data at rest) | [references/kem.md](references/kem.md) |
| Signatures (ML-DSA, SLH-DSA, code signing, certificates, JWTs) | [references/signatures.md](references/signatures.md) |
| SSH | [references/ssh.md](references/ssh.md) |

Rules for every change:

- **Stay in scope and inside the compatibility answers** from step 1.
- **Hybrid for key exchange.** Use X25519MLKEM768 (classical X25519 plus ML-KEM-768), or the parameter set a named regulation requires. Never ship ML-KEM alone on a network protocol unless the user asks.
- **Keep the classical fallbacks the config already had.** Don't add new classical ones.
- **Use a vetted library.** Use what the platform or a maintained library provides (OpenSSL 3.5+, BoringSSL, AWS-LC, Go `crypto/mlkem`, Java `javax.crypto.KEM`, pyca/cryptography 48+, Bouncy Castle, liboqs). Never write ML-KEM, ML-DSA or SLH-DSA yourself.
- **Use the NIST names.** These are ML-KEM (FIPS 203), ML-DSA (FIPS 204) and SLH-DSA (FIPS 205). Avoid the old draft names (Kyber, Dilithium, SPHINCS+) in new code. Pre-standard Kyber implementations don't interoperate with ML-KEM.
- **One change at a time.** Run the tests after each change. If a test fails, fix it or revert the change before moving on. Where no test covers the setting you changed (TLS versions, groups, algorithm choice), add a small one that asserts the new value. For config you can't check locally (nginx, Apache, a cloud resource), record that it wasn't validated, along with the command that validates it (`nginx -t`, `apachectl configtest`, `terraform plan`).
- **Mark what stays classical.** Add one `TODO(pqc): <blocker>` comment on each in-scope line that stays classical. A classical fallback next to a hybrid group gets one marker for the whole line, worded with the condition for removing it, for example `TODO(pqc): classical fallback for clients without ML-KEM; remove when <peer> supports X25519MLKEM768`.
- **Test the order, not just the presence.** Where code sets the hybrid group, add a test that it comes first. Xbomly shows that the group is there, not its position.
- **Never print, log, copy or commit private keys.** If a private key is committed, tell the user it must be rotated. Deleting the file isn't enough, because it stays in git history.
- Leave vendored code, generated code, lockfiles and test fixtures alone unless they are in scope.

## 5. Verify

Scan the same paths with the same packs and excludes as step 2, then compare:

```bash
xbomly scan <in-scope path> -o "$EVIDENCE/after" --no-sbom [same -r and --exclude as step 2]
xbomly diff "$EVIDENCE/before" "$EVIDENCE/after" -o "$EVIDENCE" --fail-on-new quantum-vulnerable
```

`--fail-on-new quantum-vulnerable` fails on anything new that is broken **or** quantum-vulnerable. That matches the rule in step 4: nothing new may be classical. Crypto that only moved to another file (for example into the crypto module) is listed under **Moved** and doesn't count as new. Exit code 3 means **Review required**: Xbomly could not settle a match or a status, so show those places to the person and don't call the change done until they decide. Read the diff:

- **No longer detected**: the at-risk places you meant to change. Line numbers are from before the change. Each must be "no longer detected" (its file was read again); "unable to verify" means the after scan did not read that file, so check it by hand. This is not proof of a fix on its own: the report says what changed in the code and how it was validated.
- **Added**: only quantum-safe items, such as Hybrid X25519MLKEM768 or ML-DSA. If anything else is here, undo it or justify it in the report. Line numbers are from after the change.
- **Moved**: the same crypto in a new file. Check that each one is a move you made on purpose.
- **Still at risk**: classical places that are unchanged. Each one must be out of scope (listed as such in the report) or carry a `TODO(pqc)` marker. Kept fallbacks stay here, so the quantum-vulnerable count may not fall. Xbomly doesn't check the markers: confirm each one yourself with a search for `TODO(pqc)`.

Lines in test files that set or assert the new hybrid group also appear under Added. That is expected.

Then:

- Run the full test suite.
- For hosts the user allowed in step 1, check them after deploy with `xbomly tls host.example.com` or the `tls_check` tool. Check that X25519MLKEM768 is negotiated, the TLS versions, and the certificate chain.
- Certificates: report any that chain to a P-256 CA, and any that expire within the 100-day validity rules. If the code only loads a certificate from a path outside the repo, say it wasn't checked, and put `xbomly tls <host that serves it>` under Next steps. See https://xbomly.com/guides/chrome-p256-ca/ and https://xbomly.com/guides/100-day-certificates/.
- Don't claim something is quantum-safe while Xbomly still lists it as quantum-vulnerable.

## 6. Report and reply

Write `PQC_MIGRATION.md` at the repository root with exactly these sections, in this order. Write "None." in an empty section rather than leaving it out.

```markdown
# Post-quantum migration

**Result:** Done | Partial | Blocked. One sentence on why.
**Date:** YYYY-MM-DD. **Xbomly:** <version>. **Evidence:** <evidence folder path>

## Scope and compatibility
In scope, out of scope, data lifetime, rule packs, live hosts allowed, peers and versions that must keep working.
Mark each item "(answered by user)" or "(assumed)".

## Decisions and assumptions
Judgement calls: not-security findings kept or changed, broken crypto removed despite unknown peers, versions assumed.
Optional: the xbomly agility counts before and after.

## Summary
The before/after/change table from the top of diff.md (it counts places, not distinct algorithms).

## Changes
| Priority | File:line | Before | After | Why | Validated by |
In the priority order from step 3. "Validated by" names the test, scan or command, or "not validated" plus the command to run.

## Still classical (in scope)
| File:line | Algorithm | Blocker | Marker |

## Out of scope
Paths or kinds of crypto left alone on purpose, with the count of at-risk places in them.

## Keys and certificates to rotate
Committed private keys, CA keys and certificates that need new keys, with their owner if known.

## Live checks
| Host | Key exchange | TLS versions | Certificate chain | Result |

## Next steps for the user
Library or runtime upgrades to approve, validation commands to run, peers to confirm, deploy steps, `xbomly tls`
commands to run after deploy, rotations, and the suggested CLAUDE.md / AGENTS.md rule if it wasn't added.

## How to re-check
The after-scan and diff commands with the same paths, packs and excludes, against the saved before folder.
To rebuild the before scan later, scan the pre-change commit from a separate checkout:
git worktree add /tmp/pq-base <commit> && xbomly scan /tmp/pq-base -o <evidence>/before --no-sbom
```

Then offer to add this rule to `CLAUDE.md` or `AGENTS.md`. Add it only if the user agrees. If you may not ask, don't add it, and list it under Next steps instead:

```markdown
## Cryptography
- New key exchange uses hybrid X25519MLKEM768. New long-lived signatures use ML-DSA or SLH-DSA. Go through the crypto module (see PQC_MIGRATION.md), not direct library calls.
- Before saying a crypto change is done, scan before and after into a folder outside the repo, and run `xbomly diff <before> <after> --fail-on-new quantum-vulnerable`. Show the result.
```

End with a reply to the user in this shape, and nothing more:

1. The result (Done, Partial or Blocked) and one sentence on why.
2. Counts before and after from the diff (places): broken, quantum-vulnerable.
3. What the user must do next, as a short list.
4. The path to `PQC_MIGRATION.md`, relative to the repository root.

For CI, the [Xbomly GitHub Action](https://github.com/Cbomly/xbomly-action) with `diff-base` and `fail-on-new` runs the same check on every pull request.

## When a finding comes from outside the repo

The user may paste a finding from the Xbomly browser extension or xbomly.com/tls, such as "app.example.com negotiates X25519 only". That host is in scope, and it may be checked live. Search the repo for that host's server config: nginx, Apache, HAProxy, Caddy, Envoy, Terraform or CloudFormation for load balancers, Kubernetes ingress annotations, or CDN settings. Then follow [references/tls.md](references/tls.md). If the setting lives outside the repo (a CDN or load balancer console), the result is Partial. Say exactly which setting to change and where, and check the host again after the user changes it.
