# Xbomly post-quantum migration

Move a codebase to post-quantum cryptography with Claude, and check the result with Xbomly.

The pq-migrate skill walks Claude through a migration in order. It settles the scope and which peers and versions
must keep working, scans the code with Xbomly before any change, ranks the work (broken crypto first, then key
exchange for long-lived data, then long-lived signatures), moves key exchange to hybrid X25519MLKEM768 and long-lived
signatures to ML-DSA or SLH-DSA behind a small crypto module, scans again, and compares the two scans. Every run ends
with a PQC_MIGRATION.md report that says whether the migration is done, partial or blocked, what changed and what is
still classical.

## What it runs

The plugin is the skill on its own. It sets up nothing, fetches nothing, starts no server and runs no hooks. The
skill asks Claude to use the Xbomly command line, which you set up yourself from the Xbomly website. If Xbomly is
missing, Claude stops and asks you to set it up. Claude uses Xbomly to scan a folder, to compare two scans, and to
check the TLS servers you name.

## What it sends

Nothing. Xbomly runs on your computer and uploads no code, paths or findings. Its TLS check opens a normal TLS
connection only to the servers you name. The skill keeps scan evidence in a folder outside your repository.

## Licence

The skill and plugin files are MIT licensed. Xbomly itself is free to use under its own licence.
