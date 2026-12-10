# SSH

SSH key exchange is open to harvest-now-decrypt-later attacks, just like TLS. Host keys and user keys are signatures, so they are a lower priority.

## Key exchange

- **OpenSSH 10.0+** uses `mlkem768x25519-sha256` (hybrid ML-KEM-768 and X25519) by default.
- OpenSSH 9.9 added `mlkem768x25519-sha256`. OpenSSH 9.0 to 9.8 default to `sntrup761x25519-sha512`, a hybrid post-quantum exchange that predates the NIST standard.
- Older servers have no post-quantum key exchange. The upgrade is the change.

In `sshd_config` and `ssh_config`, remove any `KexAlgorithms` line that leaves the hybrids out. If the file must keep a list, use:

```
KexAlgorithms mlkem768x25519-sha256,sntrup761x25519-sha512,curve25519-sha256
```

Also remove `diffie-hellman-group1-sha1`, `diffie-hellman-group14-sha1` and any `ssh-rsa` (SHA-1) host key or public key algorithms. Those are classical fixes.

Xbomly follows `Include` lines and first-value-wins in `sshd_config`. A setting that an earlier line overrides shows as `context: overridden`. Change the line that takes effect. For the live value on a machine, run `xbomly scan --live-config` (it runs `sshd -T`) or `xbomly probe host:22`.

## Libraries

Application code that speaks SSH (Go `golang.org/x/crypto/ssh`, Paramiko, JSch, libssh, Apache MINA SSHD) follows the library's support. Upgrade the library and remove code that pins a classical key exchange list. If the library can't do post-quantum yet, mark it `TODO(pqc)`.

## Host and user keys

Keep Ed25519 or ECDSA host and user keys for now. OpenSSH has no standard post-quantum signature key type yet. Replace RSA keys under 3072 bits and DSA keys.
