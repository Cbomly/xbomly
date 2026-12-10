# TLS: hybrid post-quantum key exchange

Goal: servers and clients negotiate **X25519MLKEM768** in TLS 1.3 and still fall back to **X25519** for older peers. This protects recorded traffic from later quantum decryption. Certificates (signatures) stay classical for now, because public CAs and browsers don't issue or accept post-quantum certificates yet.

Before you edit anything, find out which TLS library the server is linked against. Hybrid groups need one of these:

- OpenSSL 3.5 or later (`openssl version`). It offers X25519MLKEM768 and X25519 key shares by default.
- BoringSSL or AWS-LC, as used by Envoy, some HAProxy and nginx builds, and AWS services.
- Go 1.24 or later. `crypto/tls` enables X25519MLKEM768 by default.
- A JDK that ships JEP 527 (post-quantum hybrid key exchange for TLS 1.3, planned for JDK 27).

If the library is older, the config change does nothing or fails to start. Say so and treat the library upgrade as the real change: a base image, a package or a runtime version.

Also turn off TLS 1.0 and 1.1 while you are there. That is a classical fix and comes first.

The examples below put the hybrid group first and then classical fallbacks. **Keep the fallback groups the config already had** and don't add new classical ones: replace only the part before the first `:`.

## Servers

**nginx** (built against OpenSSL 3.5+ or AWS-LC):

```nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;   # + the groups that were already here
```

**Apache httpd** (mod_ssl, OpenSSL 3.5+):

```apache
SSLProtocol -all +TLSv1.2 +TLSv1.3
SSLOpenSSLConfCmd Groups X25519MLKEM768:X25519:prime256v1
```

**HAProxy** (OpenSSL 3.5+ or AWS-LC), on each `bind` line or in `ssl-default-bind-curves`:

```haproxy
ssl-default-bind-curves X25519MLKEM768:X25519:P-256
```

**Caddy** is built with Go. Current releases offer X25519MLKEM768 by default. Remove any `curves` override that leaves it out.

**Envoy** uses BoringSSL. List `X25519MLKEM768` first in `ecdh_curves` under `tls_params`, and check that the Envoy version accepts the name.

**Go**: Go 1.24+ enables it by default, but an explicit `CurvePreferences` list replaces the default. Put `tls.X25519MLKEM768` first in the existing list (keep the list, so the choice stays visible), and check that nothing sets `GODEBUG=tlsmlkem=0`.

**Java**: on a JDK with JEP 527 it is on by default. Remove any `jdk.tls.namedGroups` setting or `SSLParameters.setNamedGroups` call that leaves out `X25519MLKEM768`. On older JDKs, terminate TLS in a proxy that supports it, or use Bouncy Castle JSSE. Mark the line `TODO(pqc): JDK upgrade`.

**Node.js**: check `process.versions.openssl` (3.5+ needed). Remove `ecdhCurve` options that pin a classical list, or set `ecdhCurve: 'X25519MLKEM768:X25519:P-256'`.

**Python** (`ssl` module): it uses the system OpenSSL. With OpenSSL 3.5+ the defaults already offer the hybrid group. Remove `set_ecdh_curve(...)` calls that pin one classical curve.

**.NET**: TLS uses the OS (SChannel on Windows, OpenSSL on Linux). Upgrade the OS library or terminate TLS in a proxy. Mark the line `TODO(pqc)`.

## Load balancers and CDNs (infrastructure as code)

- **AWS ALB and NLB**: choose a TLS security policy with `PQ` in its name, in Terraform (`ssl_policy`) or CloudFormation (`SslPolicy`). Check the current policy list in the AWS docs. Names change.
- **Cloudflare**: post-quantum key exchange to visitors is on by default. The connection from Cloudflare to the origin is a separate setting. The origin server also needs the server change above.
- **Kubernetes ingress-nginx**: set `ssl-ecdh-curve: "X25519MLKEM768:X25519:prime256v1"` in the controller ConfigMap. The controller image must be built with OpenSSL 3.5+.
- For any other managed service, find its post-quantum TLS setting in the provider's docs. If none exists, say so and add `TODO(pqc)` beside the resource.

## Clients

Outbound HTTPS clients (API calls to partners, webhooks) protect data too. They follow the same library rules. Upgrading the runtime is often enough, because new defaults offer the hybrid group. Remove code that pins a classical curve list.

## Verify

1. Run the project's tests.
2. Scan and diff as in step 5 of the skill. The config should show **Hybrid X25519MLKEM768** under Added, and no new classical group.
3. After deploy: `xbomly tls host.example.com` must show X25519MLKEM768 negotiated. You can cross-check with `openssl s_client -connect host:443 -groups X25519MLKEM768` (OpenSSL 3.5+), which fails if the server doesn't offer it.
