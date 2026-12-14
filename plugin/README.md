# Xbomly plugin

Move a codebase to post-quantum cryptography with your coding agent, and check the result with Xbomly.

The `pq-migrate` skill walks the agent through five steps. It settles the scope and which peers and versions must keep
working, scans the code before any change, moves key exchange to hybrid X25519MLKEM768 and long-lived signatures to
ML-DSA or SLH-DSA, scans again, and compares the two scans. Every run ends with a `PQC_MIGRATION.md` file that says
whether the migration is done, partial or blocked, what changed and what is still classical.

## Commands

In Claude Code: `/xbomly:plan` ranks what to change without changing code, `/xbomly:migrate` runs the whole
migration, and `/xbomly:check` checks a change someone else made for new broken or quantum-vulnerable crypto.

## What it runs

The plugin starts one local MCP server, `xbomly mcp`, through `uvx`. The first time, `uvx` downloads the `xbomly`
package (the exact version in `.mcp.json`) from PyPI. The server gives the agent five tools:

| Tool | What it does |
| --- | --- |
| `scan` | Reads a folder on your computer and writes a CBOM, findings and a report to a folder you choose |
| `findings` | Reads the findings of a scan |
| `diff` | Compares two scans: removed, added, moved and still at risk |
| `tls_check` | Connects to TLS servers you name and reports versions, post-quantum key exchange and the certificate chain |
| `rules` | Lists the regulation rule packs a scan can check against |

## What it sends

Nothing. Scans run on your computer and no code, paths or findings are uploaded. The command-line tool sends no usage
data. `tls_check` opens a normal TLS connection only to the hosts you or the agent name. The skill keeps scan
evidence outside your repository, in `~/.xbomly/evidence/` unless you set `XBOMLY_EVIDENCE`.

## Requirements

[uv](https://docs.astral.sh/uv/) on your PATH. Xbomly runs on macOS, Windows and Linux with Python 3.11 or newer,
which `uv` provides.

## Licence

The skill and plugin files are MIT licensed ([LICENSE](LICENSE)). The `xbomly` package is free to use under its own
licence. More at [xbomly.com/agent](https://xbomly.com/agent/).
