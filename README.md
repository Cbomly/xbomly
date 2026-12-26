# Xbomly

[![Xbomly MCP server](https://mcprush.com/badge/xbomly-mcp/card.svg)](https://mcprush.com/to/xbomly-mcp?ref=badge)

Xbomly finds the cryptography in your code and servers and writes it down: every algorithm, key, certificate and
protocol, with the file and line. One scan writes a CycloneDX 1.6 CBOM, an SBOM, an AI BOM and a hardware BOM,
plus PCI DSS 12.3.3 and 4.2.1.1 evidence. It is free and runs on your own computer. Your code is not uploaded.

- Website: [xbomly.com](https://xbomly.com)
- Package: [xbomly on PyPI](https://pypi.org/project/xbomly/)
- Release notes: [xbomly.com/changelog](https://xbomly.com/changelog/)

This repository holds the rule packs as open data, sample output, the issue tracker and the security policy.
The scanner itself is free to use under its [licence](https://pypi.org/project/xbomly/) and is not in this repository.

## Install

```bash
pipx install xbomly
```

macOS and Linux can also use `curl -LsSf https://xbomly.com/install.sh | sh`. Windows, `.deb` and `.rpm` options are
on the [download page](https://xbomly.com/download/).

## Scan

```bash
xbomly scan ./my-product -r pci-dss    # a folder, file, container image or Git URL
xbomly tls example.com                 # a live TLS server you run
xbomly app                             # the desktop app
```

This is real output from a scan of [`samples/northwind-pay`](samples/northwind-pay), a made-up payments service:

```
Xbomly scan complete

  14 quantum-vulnerable algorithm(s)   1 weakened   4 quantum-safe
  Inventory: 23 algorithms, 4 certificates, 2 keys, 3 protocols
  42 crypto use(s) in 13 file(s)
  AI: none found
  Hardware: none found
  Third-party services: 1 service(s) from 1 vendor(s)

  ● EC P-256                     certs/ec-sha1.crt:1 (+2 more)
  ● ECDH                         nginx.conf:3
  ● ECDH P-384                   svc/server.go:13
  ● ECDSA (SHA-1)                certs/ec-sha1.crt:1
  ● ECDSA (SHA-256)              svc/Signer.java:14
  ● Ed25519                      certs/signing.pub:1
  ● RSA                          svc/Signer.java:8
  ● RSA signature                nginx.conf:3 (+1 more)
  ● RSA signature (RS256)        src/crypto_utils.py:21
  ● RSA signature (SHA-256)      certs/old.pem:1 (+2 more)
  ● RSA-1024                     certs/old.pem:1 (+1 more)
  ● RSA-2048                     certs/server.crt:1 (+5 more)

  [CRITICAL] BASE-C-001: Broken algorithm or protocol in use
  [CRITICAL] BASE-K-001: Private key stored in the codebase
  [HIGH    ] BASE-Q-001: Quantum-vulnerable public-key cryptography
  [HIGH    ] BASE-K-002: RSA key shorter than 2048 bits
  [MEDIUM  ] BASE-C-002: Deprecated algorithm in use
  [MEDIUM  ] PCI-12.3.3: Quantum-vulnerable cipher suites: needs a response plan
  [LOW     ] BASE-Q-002: Symmetric crypto weakened by quantum attacks

  Reports written to xbomly-out/
    cbom.cdx.json   CycloneDX 1.6 BOM (software, crypto, AI models, services)
    aibom.cdx.json  CycloneDX 1.6 AI BOM (models with model cards, AI libraries, AI services)
    hbom.cdx.json   CycloneDX 1.6 hardware BOM (boards, chips, firmware, parts lists)
    summary.md      readable report
    findings.json   raw findings
```

`xbomly scan --fail-on high` exits with code 1 when an issue is that severe or worse, for CI.

## CI and pre-commit

GitHub Actions: [Cbomly/xbomly-action](https://github.com/Cbomly/xbomly-action) runs the scan and uploads the BOM files.

pre-commit (runs before each push, or with `pre-commit run xbomly --hook-stage manual`):

```yaml
repos:
  - repo: https://github.com/Cbomly/xbomly
    rev: v1.11.0
    hooks:
      - id: xbomly
        args: [--fail-on, high, -r, pci-dss]
```

The hook scans into a temporary folder, so it writes nothing into your repository.

## AI coding agents

The `pq-migrate` skill lets Claude Code, Codex, Cursor, Copilot and other agents move a codebase to post-quantum
cryptography. It first settles the scope and which peers and versions must keep working. Then it moves key exchange
to hybrid X25519MLKEM768 and long-lived signatures to ML-DSA or SLH-DSA, behind a crypto module you can change from
config. The agent changes the code. Xbomly checks the work: a scan before, a scan after, a diff of the two, and a live
TLS check of the servers you name. Every run ends with a `PQC_MIGRATION.md` that states the result (done, partial or
blocked), what changed and what is still classical.

Claude Code:

```
/plugin marketplace add Cbomly/xbomly
/plugin install xbomly@xbomly
```

Then ask: "Make this repo quantum-safe".

Claude app and claude.ai: add Xbomly from
[Claude's plugin directory](https://claude.ai/customize/plugins/id/054980af-6378-486b-869e-deb84d52cacf%40anthropic-plugin-directory?via=directory)
(the skill without the local tools). For the skill plus the tools in the desktop app, open Customize > Plugins, choose Add > Add marketplace > Add from a repository, enter
`Cbomly/xbomly`, then install Xbomly.

Codex:

```
codex plugin marketplace add Cbomly/xbomly
codex plugin add xbomly@xbomly
```

Other agents: copy [`plugin/skills/pq-migrate`](plugin/skills/pq-migrate) into the agent's skills folder (for
example `.agents/skills/` or `~/.codex/skills/`), and add the MCP server:

```json
{ "mcpServers": { "xbomly": { "command": "uvx", "args": ["--from", "xbomly>=1.2.0", "xbomly", "mcp"] } } }
```

The [`plugin/`](plugin) folder is also an [Agent Plugins 1.0](https://agent-plugins.org) package. Its MCP server
gives agents five tools: `scan`, `findings`, `diff`, `tls_check` and `rules`. Everything runs on your computer and no
code is uploaded. The skill and plugin files are MIT licensed ([plugin/LICENSE](plugin/LICENSE)).

To check a change by hand:

```bash
xbomly scan . -o ~/xbomly-evidence/before     # keep evidence outside the folder you scan
# ...change the code...
xbomly scan . -o ~/xbomly-evidence/after
xbomly diff ~/xbomly-evidence/before ~/xbomly-evidence/after --fail-on-new quantum-vulnerable
```

## What is here

| Folder | What |
|---|---|
| [`data/`](data) | The rule packs as open data: every regulation and standard Xbomly checks, its requirement, its deadline and its official source, as [JSON](data/regulations.json) and [CSV](data/regulations.csv), plus [each pack](data/packs) with its rules |
| [`samples/`](samples) | Real output: a [CBOM](samples/northwind-pay/cbom.cdx.json), the [PCI DSS 12.3.3 inventory](samples/northwind-pay/pci-12.3.3-inventory.csv), the [report as a PDF](samples/northwind-pay/report.pdf), an [AI BOM](samples/ai-app/aibom.cdx.json) and a [hardware BOM](samples/hw-app/hbom.cdx.json) |
| [Issues](../../issues/new/choose) | False positives, missed detections and requests for a new regulation |
| [`SECURITY.md`](SECURITY.md) | How to report a vulnerability |
| [`plugin/`](plugin) | The `pq-migrate` agent skill, its playbooks and the plugin manifests for Claude Code and Agent Plugins 1.0 (MIT) |
| [`directory-plugin/`](directory-plugin) | The same skill without the MCP server, as listed in Claude's plugin directory (built from `plugin/`) |
| `.pre-commit-hooks.yaml`, `pre_commit_hook/` | The pre-commit hook: a small wrapper that installs `xbomly` from PyPI and runs it |

<!-- slot: open-source survey results ("How quantum-ready is open source") go here once published -->

## The rule-pack data

Each entry in `data/regulations.json` looks like this:

```json
{
  "pack": "us",
  "jurisdiction": "US",
  "id": "cisa-sbom-2026",
  "title": "2026 Minimum Elements for a Software Bill of Materials (SBOM)",
  "issuer": "CISA, NSA, FBI and international partners",
  "date": "2026-07-29",
  "url": "https://content.govdelivery.com/accounts/USDHSCISA/bulletins/422a7eb",
  "status": "joint guidance replacing NTIA's 2021 minimum elements. ...",
  "deadline": "No fixed date, applies now",
  "verified": "2026-11-30"
}
```

Every entry was checked against the official text on the `verified` date. The data is the same the scanner uses,
and changes with each release. Found an error, or a regulation we should track?
[Open an issue](../../issues/new/choose) with a link to the official source.

The data and samples in this repository are licensed under [CC BY 4.0](LICENSE). The `plugin/` folder is MIT. This is a summary of public
documents, not legal advice.

## Releases

Each [GitHub release](../../releases) here matches a version on PyPI and its entry in the
[changelog](https://xbomly.com/changelog/), and carries the rule-pack data as it shipped in that version.
