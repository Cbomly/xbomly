# Xbomly plugin

Move a codebase to post-quantum cryptography with your coding agent, and check the result with Xbomly.

The `pq-migrate` skill walks the agent through five steps. It settles the scope and which peers and versions must keep
working, scans the code before any change, moves key exchange to hybrid X25519MLKEM768 and long-lived signatures to
ML-DSA or SLH-DSA, scans again, and compares the two scans. Every run ends with a `PQC_MIGRATION.md` file that says
whether the migration is done, partial or blocked, what changed and what is still classical.

## What it runs

This version of the plugin is the `pq-migrate` skill on its own. It installs and downloads nothing. The skill has
the agent run the `xbomly` command line, which you install yourself from https://xbomly.com/download/; if it is
missing, the agent stops and asks you to install it. The commands it uses are
`xbomly scan` (reads a folder and writes a CBOM, findings and a report to a folder you choose), `xbomly diff`
(compares two scans) and `xbomly tls` (connects to TLS servers you name).

## What it sends

Nothing. Scans run on your computer and no code, paths or findings are uploaded. The command-line tool sends no usage
data. `xbomly tls` opens a normal TLS connection only to the hosts you or the agent name. The skill keeps scan
evidence outside your repository, in `~/.xbomly/evidence/` unless you set `XBOMLY_EVIDENCE`.

## Requirements

Xbomly 1.2.0 or newer, installed from https://xbomly.com/download/ (macOS, Windows and Linux).

## Licence

The skill and plugin files are MIT licensed ([LICENSE](LICENSE)). The `xbomly` package is free to use under its own
licence. More at [xbomly.com/agent](https://xbomly.com/agent/).
